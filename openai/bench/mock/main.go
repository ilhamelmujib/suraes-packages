// A fast OpenAI-compatible mock for the benchmarks: canned answers, so that what is
// measured is the client. The `model` of the request says what to answer:
//
//	bench              a chat completion (non-streaming, or a stream of 20 events)
//	stream-N[-R[-S]]   a stream of N content events of S bytes (default 4), R events a
//	                   second (default 0: as fast as the connection takes them)
//	embed-N-D          N embeddings of D numbers (floats, or base64 when the request asks)
//
// It prints its address on the first line of its output.
package main

import (
	"bufio"
	"encoding/base64"
	"encoding/binary"
	"encoding/json"
	"fmt"
	"io"
	"math"
	"net"
	"net/http"
	"strconv"
	"strings"
	"sync"
	"time"
)

type req struct {
	Model          string `json:"model"`
	Stream         bool   `json:"stream"`
	EncodingFormat string `json:"encoding_format"`
}

const completion = `{"id":"chatcmpl-bench","object":"chat.completion","created":1700000000,"model":"bench","choices":[{"index":0,"message":{"role":"assistant","content":"Hello! I am a benchmark mock, so my answer is always the same: a short sentence that looks like what a model would say, long enough to be a realistic body."},"logprobs":null,"finish_reason":"stop"}],"usage":{"prompt_tokens":12,"completion_tokens":30,"total_tokens":42,"prompt_tokens_details":{"cached_tokens":0},"completion_tokens_details":{"reasoning_tokens":0}},"system_fingerprint":"fp_bench"}`

const chunkHead = `data: {"id":"chatcmpl-bench","object":"chat.completion.chunk","created":1700000000,"model":"bench","system_fingerprint":"fp_bench","choices":[{"index":0,"delta":`

var embedCache sync.Map

func vector(i, d int) []float32 {
	v := make([]float32, d)
	x := uint32(i*2654435761 + 12345)
	for j := range v {
		x = x*1664525 + 1013904223
		v[j] = (float32(x>>8)/float32(1<<24) - 0.5) * 0.1
	}
	return v
}

func embedBody(n, d int, b64 bool) []byte {
	key := fmt.Sprintf("%d-%d-%v", n, d, b64)
	if b, ok := embedCache.Load(key); ok {
		return b.([]byte)
	}
	var sb strings.Builder
	sb.WriteString(`{"object":"list","data":[`)
	for i := 0; i < n; i++ {
		if i > 0 {
			sb.WriteByte(',')
		}
		fmt.Fprintf(&sb, `{"object":"embedding","index":%d,"embedding":`, i)
		v := vector(i, d)
		if b64 {
			raw := make([]byte, 4*d)
			for j, x := range v {
				binary.LittleEndian.PutUint32(raw[4*j:], math.Float32bits(x))
			}
			sb.WriteByte('"')
			sb.WriteString(base64.StdEncoding.EncodeToString(raw))
			sb.WriteByte('"')
		} else {
			sb.WriteByte('[')
			for j, x := range v {
				if j > 0 {
					sb.WriteByte(',')
				}
				sb.WriteString(strconv.FormatFloat(float64(x), 'g', 9, 32))
			}
			sb.WriteByte(']')
		}
		sb.WriteByte('}')
	}
	sb.WriteString(fmt.Sprintf(`],"model":"embed","usage":{"prompt_tokens":%d,"total_tokens":%d}}`, n*5, n*5))
	b := []byte(sb.String())
	embedCache.Store(key, b)
	return b
}

func handler(w http.ResponseWriter, r *http.Request) {
	body, _ := io.ReadAll(r.Body)
	var q req
	_ = json.Unmarshal(body, &q)
	h := w.Header()
	h.Set("x-request-id", "req_bench")
	switch {
	case strings.HasSuffix(r.URL.Path, "/chat/completions"):
		if !q.Stream {
			h.Set("Content-Type", "application/json")
			io.WriteString(w, completion)
			return
		}
		stream(w, q.Model)
	case strings.HasSuffix(r.URL.Path, "/embeddings"):
		parts := strings.Split(q.Model, "-")
		n, d := 1, 8
		if len(parts) == 3 && parts[0] == "embed" {
			n, _ = strconv.Atoi(parts[1])
			d, _ = strconv.Atoi(parts[2])
		}
		h.Set("Content-Type", "application/json")
		w.Write(embedBody(n, d, q.EncodingFormat == "base64"))
	default:
		http.NotFound(w, r)
	}
}

func stream(w http.ResponseWriter, model string) {
	n, rate, size := 20, 0, 4
	if parts := strings.Split(model, "-"); len(parts) >= 2 && parts[0] == "stream" {
		n, _ = strconv.Atoi(parts[1])
		if len(parts) >= 3 {
			rate, _ = strconv.Atoi(parts[2])
		}
		if len(parts) >= 4 {
			size, _ = strconv.Atoi(parts[3])
		}
	}
	h := w.Header()
	h.Set("Content-Type", "text/event-stream")
	h.Set("Cache-Control", "no-cache")
	f := w.(http.Flusher)
	bw := bufio.NewWriterSize(w, 32768)
	tok := strings.Repeat("t", size-1)
	tok = " " + tok
	if size <= 1 {
		tok = "t"
	}
	io.WriteString(bw, chunkHead+`{"role":"assistant","content":""},"logprobs":null,"finish_reason":null}]}`+"\n\n")
	bw.Flush()
	f.Flush()
	ev := chunkHead + `{"content":"` + tok + `"},"logprobs":null,"finish_reason":null}]}` + "\n\n"
	var tick *time.Ticker
	if rate > 0 {
		tick = time.NewTicker(time.Second / time.Duration(rate))
		defer tick.Stop()
	}
	for i := 0; i < n; i++ {
		if tick != nil {
			<-tick.C
			io.WriteString(bw, ev)
			bw.Flush()
			f.Flush()
			continue
		}
		io.WriteString(bw, ev)
	}
	io.WriteString(bw, chunkHead+`{},"logprobs":null,"finish_reason":"stop"}]}`+"\n\n")
	io.WriteString(bw, `data: {"id":"chatcmpl-bench","object":"chat.completion.chunk","created":1700000000,"model":"bench","choices":[],"usage":{"prompt_tokens":12,"completion_tokens":`+strconv.Itoa(n)+`,"total_tokens":`+strconv.Itoa(n+12)+`}}`+"\n\n")
	io.WriteString(bw, "data: [DONE]\n\n")
	bw.Flush()
	f.Flush()
}

func main() {
	l, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		panic(err)
	}
	fmt.Println(l.Addr().String())
	srv := &http.Server{Handler: http.HandlerFunc(handler)}
	if err := srv.Serve(l); err != nil {
		panic(err)
	}
}
