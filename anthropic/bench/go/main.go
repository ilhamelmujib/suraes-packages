// anthropic-sdk-go (the official Go SDK) on the workloads of bench/README.md:
// `gobench <workload>`. Prints the same line as the other clients.
package main

import (
	"context"
	"fmt"
	"math"
	"net/http"
	"os"
	"sort"
	"sync"
	"time"

	"github.com/anthropics/anthropic-sdk-go/v2"
	"github.com/anthropics/anthropic-sdk-go/v2/option"
)

func emit(name string, ops int, secs float64, lat []float64, check int) {
	sort.Float64s(lat)
	p50, p99 := 0.0, 0.0
	if len(lat) > 0 {
		p50 = lat[len(lat)/2]
		i := len(lat) * 99 / 100
		if i >= len(lat) {
			i = len(lat) - 1
		}
		p99 = lat[i]
	}
	fmt.Printf("%s\t%d\t%.6f\t%.0f\t%.0f\t%d\n", name, ops, secs, math.Round(p50*1e6), math.Round(p99*1e6), check)
}

func params(model string) anthropic.MessageNewParams {
	return anthropic.MessageNewParams{
		Model:     anthropic.Model(model),
		MaxTokens: 1024,
		System:    []anthropic.TextBlockParam{{Text: "You are a benchmark."}},
		Messages:  []anthropic.MessageParam{anthropic.NewUserMessage(anthropic.NewTextBlock("Say hello."))},
	}
}

func text(m *anthropic.Message) string {
	s := ""
	for _, b := range m.Content {
		if t, ok := b.AsAny().(anthropic.TextBlock); ok {
			s += t.Text
		}
	}
	return s
}

func messages(c anthropic.Client, tasks, each int) {
	ctx := context.Background()
	var mu sync.Mutex
	var lats []float64
	var wg sync.WaitGroup
	failed := 0
	p := params("bench")
	t0 := time.Now()
	for t := 0; t < tasks; t++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			mine := make([]float64, 0, each)
			bad := 0
			for i := 0; i < each; i++ {
				a := time.Now()
				m, err := c.Messages.New(ctx, p)
				if err != nil || text(m) == "" {
					bad++
				}
				mine = append(mine, time.Since(a).Seconds())
			}
			mu.Lock()
			lats = append(lats, mine...)
			failed += bad
			mu.Unlock()
		}()
	}
	wg.Wait()
	dt := time.Since(t0).Seconds()
	if failed > 0 {
		fmt.Fprintf(os.Stderr, "%d requests failed\n", failed)
		os.Exit(1)
	}
	emit(fmt.Sprintf("msg%d", tasks), tasks*each, dt, lats, 0)
}

func must(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func main() {
	what := "startup"
	if len(os.Args) > 1 {
		what = os.Args[1]
	}
	base := os.Getenv("BENCH_URL")
	hc := &http.Client{Transport: &http.Transport{MaxIdleConns: 256, MaxIdleConnsPerHost: 128}}
	c := anthropic.NewClient(option.WithAPIKey("sk-ant-bench"), option.WithBaseURL(base), option.WithMaxRetries(0), option.WithHTTPClient(hc))
	ctx := context.Background()
	switch what {
	case "startup":
		t0 := time.Now()
		m, err := c.Messages.New(ctx, params("bench"))
		must(err)
		emit("startup", 1, time.Since(t0).Seconds(), nil, len(text(m)))
	case "msg1":
		messages(c, 1, 2000)
	case "msg64":
		messages(c, 64, 125)
	case "stream":
		t0 := time.Now()
		s := c.Messages.NewStreaming(ctx, params("stream-100000"))
		events, size := 0, 0
		for s.Next() {
			ev := s.Current()
			if d, ok := ev.AsAny().(anthropic.ContentBlockDeltaEvent); ok {
				if t, ok := d.Delta.AsAny().(anthropic.TextDelta); ok {
					events++
					size += len(t.Text)
				}
			}
		}
		must(s.Err())
		emit("stream", events, time.Since(t0).Seconds(), nil, size)
	case "ttft":
		var lats []float64
		t0 := time.Now()
		for i := 0; i < 300; i++ {
			a := time.Now()
			s := c.Messages.NewStreaming(ctx, params("bench"))
			first := false
			for s.Next() {
				ev := s.Current()
				if d, ok := ev.AsAny().(anthropic.ContentBlockDeltaEvent); ok {
					if _, ok := d.Delta.AsAny().(anthropic.TextDelta); ok && !first {
						lats = append(lats, time.Since(a).Seconds())
						first = true
					}
				}
			}
			must(s.Err())
			s.Close()
		}
		emit("ttft", 300, time.Since(t0).Seconds(), lats, 0)
	case "tool":
		t0 := time.Now()
		s := c.Messages.NewStreaming(ctx, params("tool-100000"))
		msg := anthropic.Message{}
		for s.Next() {
			must(msg.Accumulate(s.Current()))
		}
		must(s.Err())
		size := 0
		for _, b := range msg.Content {
			if t, ok := b.AsAny().(anthropic.ToolUseBlock); ok {
				size = len(t.Input)
			}
		}
		emit("tool", 100002, time.Since(t0).Seconds(), nil, size)
	case "batch":
		t0 := time.Now()
		b, err := c.Messages.Batches.Get(ctx, "msgbatch_50000", anthropic.MessageBatchGetParams{})
		must(err)
		s := c.Messages.Batches.ResultsStreaming(ctx, b.ID, anthropic.MessageBatchResultsParams{})
		n, size := 0, 0
		for s.Next() {
			r := s.Current()
			if ok, isOk := r.Result.AsAny().(anthropic.MessageBatchSucceededResult); isOk {
				n++
				size += len(text(&ok.Message))
			}
		}
		must(s.Err())
		emit("batch", n, time.Since(t0).Seconds(), nil, size)
	}
}
