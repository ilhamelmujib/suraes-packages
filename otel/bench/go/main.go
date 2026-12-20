// otelbench: OpenTelemetry Go SDK benchmark. Usage: otelbench <workload>
package main

import (
	"context"
	"fmt"
	"os"
	"strconv"
	"sync"
	"sync/atomic"
	"time"

	"go.opentelemetry.io/otel/attribute"
	"go.opentelemetry.io/otel/codes"
	"go.opentelemetry.io/otel/exporters/otlp/otlptrace/otlptracehttp"
	"go.opentelemetry.io/otel/metric"
	sdkmetric "go.opentelemetry.io/otel/sdk/metric"
	"go.opentelemetry.io/otel/sdk/metric/metricdata"
	"go.opentelemetry.io/otel/sdk/resource"
	sdktrace "go.opentelemetry.io/otel/sdk/trace"
	"go.opentelemetry.io/otel/trace"
)

var scale = 1.0

func scaled(n int) int {
	v := int(float64(n) * scale)
	if v < 8 {
		v = 8
	}
	return v - v%8 // keep divisible by 8 for the parallel workloads
}

func res() *resource.Resource {
	return resource.NewSchemaless(attribute.String("service.name", "bench"))
}

// countingExporter discards spans instantly and counts them.
type countingExporter struct {
	spans   atomic.Int64
	batches atomic.Int64
}

func (e *countingExporter) ExportSpans(_ context.Context, s []sdktrace.ReadOnlySpan) error {
	e.spans.Add(int64(len(s)))
	e.batches.Add(1)
	return nil
}
func (e *countingExporter) Shutdown(context.Context) error { return nil }

// batchCounter wraps a real exporter to count batches.
type batchCounter struct {
	sdktrace.SpanExporter
	batches atomic.Int64
}

func (b *batchCounter) ExportSpans(ctx context.Context, s []sdktrace.ReadOnlySpan) error {
	b.batches.Add(1)
	return b.SpanExporter.ExportSpans(ctx, s)
}

func emit(name string, n int, d time.Duration, extra string) {
	fmt.Printf("RESULT workload=%s n=%d secs=%.6f%s\n", name, n, d.Seconds(), extra)
}

func fail(format string, a ...any) {
	fmt.Fprintf(os.Stderr, format+"\n", a...)
	os.Exit(1)
}

func spanLoop(tracer trace.Tracer, n int) {
	ctx := context.Background()
	for i := 0; i < n; i++ {
		_, span := tracer.Start(ctx, "GET /orders")
		span.SetAttributes(
			attribute.String("http.request.method", "GET"),
			attribute.Int("http.response.status_code", 200),
			attribute.String("url.path", "/orders/42"),
		)
		span.End()
	}
}

func spanOff() {
	n := scaled(5_000_000)
	exp := &countingExporter{}
	tp := sdktrace.NewTracerProvider(
		sdktrace.WithSampler(sdktrace.NeverSample()),
		sdktrace.WithResource(res()),
		sdktrace.WithBatcher(exp),
	)
	tracer := tp.Tracer("bench")
	t0 := time.Now()
	spanLoop(tracer, n)
	d := time.Since(t0)
	_ = tp.Shutdown(context.Background())
	emit("span-off", n, d, "")
}

func spanOn(name string, par int) {
	n := scaled(1_000_000)
	exp := &countingExporter{}
	tp := sdktrace.NewTracerProvider(
		sdktrace.WithSampler(sdktrace.AlwaysSample()),
		sdktrace.WithResource(res()),
		sdktrace.WithBatcher(exp), // defaults: queue 2048, batch 512, 5s, non-blocking
	)
	tracer := tp.Tracer("bench")
	t0 := time.Now()
	if par <= 1 {
		spanLoop(tracer, n)
	} else {
		var wg sync.WaitGroup
		for g := 0; g < par; g++ {
			wg.Add(1)
			go func() { defer wg.Done(); spanLoop(tracer, n/par) }()
		}
		wg.Wait()
	}
	d := time.Since(t0)
	_ = tp.Shutdown(context.Background())
	emit(name, n, d, fmt.Sprintf(" dropped=%d", int64(n)-exp.spans.Load()))
}

func exportBatch() {
	n := scaled(200_000)
	ep := os.Getenv("OTLP_ENDPOINT")
	if ep == "" {
		ep = "http://127.0.0.1:14318"
	}
	ctx := context.Background()
	raw, err := otlptracehttp.New(ctx,
		otlptracehttp.WithEndpointURL(ep+"/v1/traces"),
		otlptracehttp.WithInsecure(),
		otlptracehttp.WithCompression(otlptracehttp.NoCompression),
	)
	if err != nil {
		fail("exporter: %v", err)
	}
	exp := &batchCounter{SpanExporter: raw}
	tp := sdktrace.NewTracerProvider(
		sdktrace.WithSampler(sdktrace.AlwaysSample()),
		sdktrace.WithResource(res()),
		sdktrace.WithBatcher(exp,
			sdktrace.WithMaxQueueSize(262144),
			sdktrace.WithMaxExportBatchSize(512),
			sdktrace.WithBatchTimeout(5*time.Second),
			sdktrace.WithBlocking(),
		),
	)
	tracer := tp.Tracer("bench")
	t0 := time.Now()
	for i := 0; i < n; i++ {
		_, span := tracer.Start(ctx, "GET /orders")
		span.SetAttributes(
			attribute.String("http.request.method", "GET"),
			attribute.Int("http.response.status_code", 200),
			attribute.String("url.path", "/orders/42"),
			attribute.Bool("cache.hit", true),
			attribute.Float64("latency.ms", 12.5),
		)
		span.AddEvent("cache.miss", trace.WithAttributes(attribute.String("key", "orders:42")))
		if i%10 == 0 {
			span.SetStatus(codes.Error, "boom")
		}
		span.End()
	}
	if err := tp.Shutdown(ctx); err != nil {
		fmt.Fprintf(os.Stderr, "shutdown: %v\n", err)
	}
	d := time.Since(t0)
	emit("export-batch", n, d, fmt.Sprintf(" batches=%d", exp.batches.Load()))
}

func newMeter() (*sdkmetric.ManualReader, metric.Meter) {
	r := sdkmetric.NewManualReader()
	mp := sdkmetric.NewMeterProvider(sdkmetric.WithReader(r), sdkmetric.WithResource(res()))
	return r, mp.Meter("bench")
}

func counterSum(r *sdkmetric.ManualReader) int64 {
	var rm metricdata.ResourceMetrics
	if err := r.Collect(context.Background(), &rm); err != nil {
		fail("collect: %v", err)
	}
	var total int64
	for _, sm := range rm.ScopeMetrics {
		for _, m := range sm.Metrics {
			if s, ok := m.Data.(metricdata.Sum[int64]); ok {
				for _, dp := range s.DataPoints {
					total += dp.Value
				}
			}
		}
	}
	return total
}

func counterAttrsLoop(c metric.Int64Counter, n int) {
	ctx := context.Background()
	for i := 0; i < n; i++ {
		c.Add(ctx, 1, metric.WithAttributes(
			attribute.String("http.request.method", "GET"),
			attribute.String("http.route", "/orders/:id"),
			attribute.Int("http.response.status_code", 200),
		))
	}
}

func counterAdd() {
	n := scaled(20_000_000)
	r, m := newMeter()
	c, _ := m.Int64Counter("requests")
	ctx := context.Background()
	t0 := time.Now()
	for i := 0; i < n; i++ {
		c.Add(ctx, 1)
	}
	d := time.Since(t0)
	if got := counterSum(r); got != int64(n) {
		fail("verify failed: sum=%d want=%d", got, n)
	}
	emit("counter-add", n, d, "")
}

func counterAddAttrs() {
	n := scaled(5_000_000)
	r, m := newMeter()
	c, _ := m.Int64Counter("requests")
	t0 := time.Now()
	counterAttrsLoop(c, n)
	d := time.Since(t0)
	if got := counterSum(r); got != int64(n) {
		fail("verify failed: sum=%d want=%d", got, n)
	}
	emit("counter-add-attrs", n, d, "")
}

func counterPar() {
	n := scaled(8_000_000)
	r, m := newMeter()
	c, _ := m.Int64Counter("requests")
	var wg sync.WaitGroup
	t0 := time.Now()
	for g := 0; g < 8; g++ {
		wg.Add(1)
		go func() { defer wg.Done(); counterAttrsLoop(c, n/8) }()
	}
	wg.Wait()
	d := time.Since(t0)
	if got := counterSum(r); got != int64(n) {
		fail("verify failed: sum=%d want=%d", got, n)
	}
	emit("counter-par", n, d, "")
}

func histogramRecord() {
	n := scaled(5_000_000)
	r := sdkmetric.NewManualReader()
	mp := sdkmetric.NewMeterProvider(sdkmetric.WithReader(r), sdkmetric.WithResource(res()))
	h, _ := mp.Meter("bench").Float64Histogram("latency")
	ctx := context.Background()
	t0 := time.Now()
	for i := 0; i < n; i++ {
		h.Record(ctx, float64(i%1000)/10.0, metric.WithAttributes(
			attribute.String("http.route", "/orders/:id"),
			attribute.Int("http.response.status_code", 200),
		))
	}
	d := time.Since(t0)
	var rm metricdata.ResourceMetrics
	if err := r.Collect(ctx, &rm); err != nil {
		fail("collect: %v", err)
	}
	var cnt uint64
	for _, sm := range rm.ScopeMetrics {
		for _, m := range sm.Metrics {
			if hd, ok := m.Data.(metricdata.Histogram[float64]); ok {
				for _, dp := range hd.DataPoints {
					cnt += dp.Count
				}
			}
		}
	}
	if cnt != uint64(n) {
		fail("verify failed: count=%d want=%d", cnt, n)
	}
	emit("histogram-record", n, d, "")
}

func main() {
	if len(os.Args) < 2 {
		fail("usage: otelbench <workload>")
	}
	if s := os.Getenv("BENCH_SCALE"); s != "" {
		v, err := strconv.ParseFloat(s, 64)
		if err != nil || v <= 0 {
			fail("bad BENCH_SCALE %q", s)
		}
		scale = v
	}
	switch os.Args[1] {
	case "span-off":
		spanOff()
	case "span-on":
		spanOn("span-on", 1)
	case "span-on-par":
		spanOn("span-on-par", 8)
	case "export-batch":
		exportBatch()
	case "counter-add":
		counterAdd()
	case "counter-add-attrs":
		counterAddAttrs()
	case "counter-par":
		counterPar()
	case "histogram-record":
		histogramRecord()
	default:
		fail("unknown workload %q", os.Args[1])
	}
}
