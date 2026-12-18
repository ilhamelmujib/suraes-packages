// The official openai-go SDK on the workloads of bench/README.md: `gobench <workload>`.
package main

import (
	"context"
	"encoding/base64"
	"encoding/binary"
	"encoding/json"
	"fmt"
	"math"
	"net/http"
	"os"
	"sort"
	"sync"
	"time"

	"github.com/openai/openai-go/v3"
	"github.com/openai/openai-go/v3/option"
)

func emit(name string, ops int, secs float64, lat []float64, check int64) {
	sort.Float64s(lat)
	var p50, p99 float64
	if len(lat) > 0 {
		p50 = lat[len(lat)/2]
		p99 = lat[min(len(lat)-1, len(lat)*99/100)]
	}
	fmt.Printf("%s\t%d\t%.6f\t%.0f\t%.0f\t%d\n", name, ops, secs, p50*1e6, p99*1e6, check)
}

func newClient() openai.Client {
	base := os.Getenv("BENCH_URL")
	if base == "" {
		base = "http://127.0.0.1:8080/v1"
	}
	tr := &http.Transport{MaxIdleConns: 128, MaxIdleConnsPerHost: 128, IdleConnTimeout: 90 * time.Second}
	return openai.NewClient(option.WithBaseURL(base), option.WithAPIKey("sk-bench"), option.WithMaxRetries(0), option.WithHTTPClient(&http.Client{Transport: tr}))
}

func params(model string) openai.ChatCompletionNewParams {
	return openai.ChatCompletionNewParams{
		Model:       model,
		Messages:    []openai.ChatCompletionMessageParamUnion{openai.SystemMessage("You are a benchmark."), openai.UserMessage("Say hello.")},
		Temperature: openai.Float(0.7),
		MaxTokens:   openai.Int(64),
	}
}

func chat(c openai.Client, tasks, each int) {
	ctx := context.Background()
	var mu sync.Mutex
	var lats []float64
	var wg sync.WaitGroup
	t0 := time.Now()
	for t := 0; t < tasks; t++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			mine := make([]float64, 0, each)
			for i := 0; i < each; i++ {
				a := time.Now()
				r, err := c.Chat.Completions.New(ctx, params("bench"))
				if err != nil || len(r.Choices) == 0 || r.Choices[0].Message.Content == "" {
					fmt.Fprintln(os.Stderr, "failed", err)
					os.Exit(1)
				}
				mine = append(mine, time.Since(a).Seconds())
			}
			mu.Lock()
			lats = append(lats, mine...)
			mu.Unlock()
		}()
	}
	wg.Wait()
	emit(fmt.Sprintf("chat%d", tasks), tasks*each, time.Since(t0).Seconds(), lats, 0)
}

func main() {
	what := "startup"
	if len(os.Args) > 1 {
		what = os.Args[1]
	}
	c := newClient()
	ctx := context.Background()
	switch what {
	case "startup":
		t0 := time.Now()
		r, err := c.Chat.Completions.New(ctx, params("bench"))
		if err != nil {
			panic(err)
		}
		emit("startup", 1, time.Since(t0).Seconds(), nil, int64(len(r.Choices[0].Message.Content)))
	case "chat1":
		chat(c, 1, 2000)
	case "chat64":
		chat(c, 64, 125)
	case "stream":
		t0 := time.Now()
		s := c.Chat.Completions.NewStreaming(ctx, params("stream-100000"))
		events, size := 0, int64(0)
		for s.Next() {
			ch := s.Current()
			for _, choice := range ch.Choices {
				if choice.Delta.Content != "" {
					size += int64(len(choice.Delta.Content))
					events++
				}
			}
		}
		if err := s.Err(); err != nil {
			panic(err)
		}
		emit("stream", events, time.Since(t0).Seconds(), nil, size)
	case "ttft":
		var lat []float64
		size := int64(0)
		t0 := time.Now()
		for i := 0; i < 300; i++ {
			a := time.Now()
			s := c.Chat.Completions.NewStreaming(ctx, params("stream-20"))
			first := true
			for s.Next() {
				for _, choice := range s.Current().Choices {
					if choice.Delta.Content != "" {
						if first {
							lat = append(lat, time.Since(a).Seconds())
							first = false
						}
						size += int64(len(choice.Delta.Content))
					}
				}
			}
			if err := s.Err(); err != nil {
				panic(err)
			}
		}
		emit("ttft", 300, time.Since(t0).Seconds(), lat, size)
	case "embedf":
		t0 := time.Now()
		sum := 0.0
		for i := 0; i < 3; i++ {
			r, err := c.Embeddings.New(ctx, openai.EmbeddingNewParams{Model: "embed-2048-1536", Input: openai.EmbeddingNewParamsInputUnion{OfArrayOfStrings: []string{"hello"}}, EncodingFormat: openai.EmbeddingNewParamsEncodingFormatFloat})
			if err != nil {
				panic(err)
			}
			for _, e := range r.Data {
				sum += e.Embedding[0] + e.Embedding[len(e.Embedding)-1]
			}
		}
		emit("embedf", 3, time.Since(t0).Seconds(), nil, int64(sum*1e6))
	case "embedb":
		// the Go SDK does not decode base64 vectors: the answer's text is taken and
		// decoded here, as a Go program would
		t0 := time.Now()
		sum := 0.0
		for i := 0; i < 3; i++ {
			var res *http.Response
			err := c.Post(ctx, "embeddings", openai.EmbeddingNewParams{Model: "embed-2048-1536", Input: openai.EmbeddingNewParamsInputUnion{OfArrayOfStrings: []string{"hello"}}, EncodingFormat: openai.EmbeddingNewParamsEncodingFormatBase64}, &res)
			if err != nil {
				panic(err)
			}
			var body struct {
				Data []struct {
					Embedding string `json:"embedding"`
				} `json:"data"`
			}
			if err := json.NewDecoder(res.Body).Decode(&body); err != nil {
				panic(err)
			}
			res.Body.Close()
			for _, e := range body.Data {
				raw, err := base64.StdEncoding.DecodeString(e.Embedding)
				if err != nil {
					panic(err)
				}
				v := make([]float32, len(raw)/4)
				for j := range v {
					v[j] = math.Float32frombits(binary.LittleEndian.Uint32(raw[4*j:]))
				}
				sum += float64(v[0]) + float64(v[len(v)-1])
			}
		}
		emit("embedb", 3, time.Since(t0).Seconds(), nil, int64(sum*1e6))
	default:
		panic("unknown workload " + what)
	}
}
