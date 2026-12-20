// A fast mock of the Claude API for the benchmarks: canned answers, so that what is
// measured is the client. The `model` of a /v1/messages request says what to answer:
//
//	bench        a message (~700 bytes of JSON), or a stream of 20 text events
//	stream-N     a stream of N text_delta events (" ttt" each)
//	tool-N       a stream of one tool_use block whose input comes in N input_json_delta
//	             fragments ("tttt" each, inside {"text": "…"})
//
// GET /v1/messages/batches/msgbatch_N gives an ended batch whose results (N lines of
// JSON, one message each) are at /v1/messages/batches/msgbatch_N/results.
//
// It prints its address on the first line of its output.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"io"
	"net"
	"net/http"
	"strconv"
	"strings"
	"sync"
)

type req struct {
	Model  string `json:"model"`
	Stream bool   `json:"stream"`
}

const message = `{"id":"msg_01BenchMockMessage000000001","type":"message","role":"assistant","model":"claude-opus-5-5","content":[{"type":"text","text":"Hello! I am a benchmark mock, so my answer is always the same: a short sentence that looks like what a model would say, long enough to be a realistic body for a message."}],"stop_reason":"end_turn","stop_sequence":null,"stop_details":null,"usage":{"input_tokens":12,"cache_creation_input_tokens":0,"cache_read_input_tokens":0,"cache_creation":{"ephemeral_5m_input_tokens":0,"ephemeral_1h_input_tokens":0},"output_tokens":30,"server_tool_use":null,"service_tier":"standard","inference_geo":"global"}}`

const start = "event: message_start\ndata: {\"type\":\"message_start\",\"message\":{\"id\":\"msg_01BenchMockMessage000000001\",\"type\":\"message\",\"role\":\"assistant\",\"model\":\"claude-opus-5-5\",\"content\":[],\"stop_reason\":null,\"stop_sequence\":null,\"usage\":{\"input_tokens\":12,\"cache_creation_input_tokens\":0,\"cache_read_input_tokens\":0,\"output_tokens\":1,\"service_tier\":\"standard\"}}}\n\nevent: ping\ndata: {\"type\": \"ping\"}\n\n"

var cache sync.Map

func resultsBody(n int) []byte {
	if b, ok := cache.Load(n); ok {
		return b.([]byte)
	}
	var sb strings.Builder
	for i := 0; i < n; i++ {
		fmt.Fprintf(&sb, `{"custom_id":"req-%d","result":{"type":"succeeded","message":{"id":"msg_batch%08d","type":"message","role":"assistant","model":"claude-haiku-5-5","content":[{"type":"text","text":"Answer number %d: a short reply of a batch, as a model would write it."}],"stop_reason":"end_turn","stop_sequence":null,"usage":{"input_tokens":20,"cache_creation_input_tokens":0,"cache_read_input_tokens":0,"output_tokens":18,"service_tier":"batch"}}}}`+"\n", i, i, i)
	}
	b := []byte(sb.String())
	cache.Store(n, b)
	return b
}

func handler(w http.ResponseWriter, r *http.Request) {
	body, _ := io.ReadAll(r.Body)
	h := w.Header()
	h.Set("request-id", "req_bench")
	p := r.URL.Path
	switch {
	case p == "/v1/messages":
		var q req
		_ = json.Unmarshal(body, &q)
		if !q.Stream {
			h.Set("Content-Type", "application/json")
			io.WriteString(w, message)
			return
		}
		stream(w, q.Model)
	case strings.HasPrefix(p, "/v1/messages/batches/msgbatch_"):
		rest := strings.TrimPrefix(p, "/v1/messages/batches/msgbatch_")
		if strings.HasSuffix(rest, "/results") {
			n, _ := strconv.Atoi(strings.TrimSuffix(rest, "/results"))
			h.Set("Content-Type", "application/binary")
			w.Write(resultsBody(n))
			return
		}
		h.Set("Content-Type", "application/json")
		fmt.Fprintf(w, `{"id":"msgbatch_%s","type":"message_batch","processing_status":"ended","request_counts":{"processing":0,"succeeded":%s,"errored":0,"canceled":0,"expired":0},"created_at":"2026-12-20T10:00:00Z","ended_at":"2026-12-20T10:05:00Z","expires_at":"2026-12-21T10:00:00Z","archived_at":null,"cancel_initiated_at":null,"results_url":"http://%s/v1/messages/batches/msgbatch_%s/results"}`, rest, rest, r.Host, rest)
	default:
		http.NotFound(w, r)
	}
}

func stream(w http.ResponseWriter, model string) {
	n := 20
	tool := false
	if parts := strings.Split(model, "-"); len(parts) == 2 {
		n, _ = strconv.Atoi(parts[1])
		tool = parts[0] == "tool"
	}
	h := w.Header()
	h.Set("Content-Type", "text/event-stream")
	h.Set("Cache-Control", "no-cache")
	f := w.(http.Flusher)
	bw := bufio.NewWriterSize(w, 32768)
	io.WriteString(bw, start)
	var ev string
	if tool {
		io.WriteString(bw, "event: content_block_start\ndata: {\"type\":\"content_block_start\",\"index\":0,\"content_block\":{\"type\":\"tool_use\",\"id\":\"toolu_01Bench\",\"name\":\"save_text\",\"input\":{}}}\n\n")
		io.WriteString(bw, "event: content_block_delta\ndata: {\"type\":\"content_block_delta\",\"index\":0,\"delta\":{\"type\":\"input_json_delta\",\"partial_json\":\"{\\\"text\\\": \\\"\"}}\n\n")
		ev = "event: content_block_delta\ndata: {\"type\":\"content_block_delta\",\"index\":0,\"delta\":{\"type\":\"input_json_delta\",\"partial_json\":\"tttt\"}}\n\n"
	} else {
		io.WriteString(bw, "event: content_block_start\ndata: {\"type\":\"content_block_start\",\"index\":0,\"content_block\":{\"type\":\"text\",\"text\":\"\"}}\n\n")
		ev = "event: content_block_delta\ndata: {\"type\":\"content_block_delta\",\"index\":0,\"delta\":{\"type\":\"text_delta\",\"text\":\" ttt\"}}\n\n"
	}
	bw.Flush()
	f.Flush()
	for i := 0; i < n; i++ {
		io.WriteString(bw, ev)
	}
	if tool {
		io.WriteString(bw, "event: content_block_delta\ndata: {\"type\":\"content_block_delta\",\"index\":0,\"delta\":{\"type\":\"input_json_delta\",\"partial_json\":\"\\\"}\"}}\n\n")
	}
	stop := "end_turn"
	if tool {
		stop = "tool_use"
	}
	io.WriteString(bw, "event: content_block_stop\ndata: {\"type\":\"content_block_stop\",\"index\":0}\n\n")
	io.WriteString(bw, "event: message_delta\ndata: {\"type\":\"message_delta\",\"delta\":{\"stop_reason\":\""+stop+"\",\"stop_sequence\":null},\"usage\":{\"output_tokens\":"+strconv.Itoa(n)+"}}\n\n")
	io.WriteString(bw, "event: message_stop\ndata: {\"type\":\"message_stop\"}\n\n")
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
