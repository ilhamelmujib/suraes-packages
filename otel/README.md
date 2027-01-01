<h3 align="center">otel — OpenTelemetry in pure Suraes</h3>

<p align="center">
  Traces and metrics, W3C trace context, samplers, a batch processor that never blocks the program;<br>
  OTLP over HTTP in protobuf, Prometheus text, and trace ids in your logs. On <code>std</code>: no C library.
</p>

## Install

```sh
suraes add otel               # or otel@0.1.2
```

otel 0.1 needs Suraes 0.6.

## Quick start

```suraes
import pkg.otel

fun main() -> Result[(), Error] {
    // traces and metrics to an OpenTelemetry Collector: $OTEL_EXPORTER_OTLP_ENDPOINT, or http://localhost:4318
    let tel = otel.start(service="shop", version="1.4.0")
    let tracer = tel.tracer("shop")
    let orders = tel.meter("shop").counter("shop.orders", unit="1")

    let span = tracer.start("checkout", kind=otel.SpanKind.server)
    span.setText("customer.tier", "gold")
    span.setInt("cart.items", 3)

    let pay = tracer.start("charge card", parent=span.ctx, kind=otel.SpanKind.client)   // a child span
    pay.addEvent("3ds.challenge")
    pay.end()

    orders.add(1, [otel.text("status", "paid")])
    span.setStatus(otel.StatusCode.ok)
    span.end()

    let _ = tel.shutdown()      // exports what is still waiting, and ends the exporting tasks
    ok(())
}
```

More in [examples/](examples/): [tracing.sur](examples/tracing.sur) (spans printed to the console,
log lines with trace ids), [server.sur](examples/server.sur) (an HTTP server with a span per request
and `/metrics`), [metrics.sur](examples/metrics.sur) (metrics for Prometheus), and
[web/web_otel.sur](examples/web/web_otel.sur) (a middleware for the [`web`](../web/) package).

## Benchmarks

Eight workloads, the same in Suraes, the **OpenTelemetry Go SDK** 1.48.0 and the **OpenTelemetry
Rust SDK** 0.33.1 (macOS, Apple silicon, 10 cores; median of 5 runs, each workload in a process of its
own, default settings of each SDK). [bench/](bench/) has the programs and how to run them;
`run.py` holds a lock so that timed runs do not overlap. The machine was shared with other
work, which moves single runs by a factor of two: all three SDKs ran in the same quiet minutes,
workload by workload, and the runs of one SDK are within 10% of each other.

**Where Suraes is behind**: the Rust SDK is faster at everything that makes a recorded span or touches a counter
(by 5× at a span that is sampled, 2× at a counter with attributes, 2× at a histogram, 5× at a counter
with none), and the Go SDK is 3× faster when 8 threads add to one series.

#### Cost of one operation (nanoseconds, lower is better)

| Workload | Suraes | otel-go | otel-rust |
|---|---:|---:|---:|
| span, sampling off (start, 3 attributes, end) | **39.6** | 125.3 | 40.8 |
| span, sampling on (default batch queue) | 587.3 | 576.3 | **104.5** |
| span, on, 8 threads | 444.5 | 502.0 | **187.8** |
| counter add, no attributes | 17.4 | 32.0 | **3.3** |
| counter add, 3 attributes | 110.6 | 283.6 | **51.1** |
| counter add, 3 attributes, 8 threads, one series | 668.3 | **232.8** | 322.0 |
| histogram record, 2 attributes | 99.9 | 233.7 | **46.4** |

#### Exporting 200,000 spans (five attributes and an event each) as OTLP over HTTP, 512 per request

| | Suraes | otel-go | otel-rust |
|---|---:|---:|---:|
| spans per second, creating, encoding and sending (higher is better) | 916,607 | 574,460 | **1,164,911** |
| bytes sent per span | **240.3** | 247.9 | 247.9 |
| peak memory, MB (the whole queue is held) | **98** | 204 | 215 |
| CPU seconds, user + system | 0.29 | 0.75 | **0.19** |

#### Peak memory, MB (lower is better)

| | Suraes | otel-go | otel-rust |
|---|---:|---:|---:|
| span, sampling off | **2.1** | 23.5 | 2.8 |
| span, sampling on | 9.3 | 23.4 | **3.6** |
| counter add, 3 attributes | **1.6** | 23.6 | 2.1 |
| histogram record, 2 attributes | **1.6** | 23.4 | 2.1 |

Notes on reading them. A span that is not sampled costs the same as in Rust and a third of Go:
three atomic adds for the ids, the sampler, and methods that return at once: no span record is made.
`span, on, 8 threads` drops most of its spans in every SDK that has the default queue of 2,048
(Suraes 914,000 of 1,000,000, Go 569,000, Rust 326): a producer that makes spans faster than
one exporter task takes them loses the rest, which is what that queue is for; the numbers are
the cost of making them. The bytes per span differ because Suraes writes no span flags and no
dropped counts that are zero.

## What it does

| | |
|---|---|
| `otel.start(service=, otlp=, sampler=, batch=, metricInterval=)` | tracing and metrics to OTLP, set up from the environment too; returns a `Telemetry` (`tracer(name)`, `meter(name)`, `prometheus()`, `flush()`, `shutdown()`) |
| `TracerProvider.make(resource, processors, sampler=)` | the pieces by hand; `provider.tracer(name, version)`, `forceFlush`, `shutdown` |
| `tracer.start(name, parent=, kind=, attrs=, links=, startNs=)` | a `Span`; `parent` is a `SpanContext` (`span.ctx`, or `otel.extract(headers)`); `nil` starts a trace |
| `span.setText`, `setInt`, `setDouble`, `setBool`, `setAttr`, `setAttrs` | no allocation on a span that is not recording; guard a costly list with `span.isRecording()` |
| `span.addEvent`, `recordError`, `setStatus`, `updateName`, `addLink`, `end`, `endAt` | `ok` is final; `error` carries a message; at most 128 attributes, events and links per span |
| `Sampler.alwaysOn`, `.alwaysOff`, `.ratio(0.1)`, `.following(root)`, `.parentBased(…)`, `Sampler.fromEnv()` | `ratio` decides by the trace id as the Go and Rust SDKs do; `following` is parent-based with the usual cases |
| `BatchProcessor.start(exporter, resource, BatchConfig(maxQueue=, maxBatch=, delay=, exportTimeout=))` | 2048 / 512 / 5 s / 30 s; `dropped()`, `exported()`, `failed()`, `flush`, `shutdown` |
| `otel.otlpTraces(OtlpConfig(…))`, `otel.otlpMetrics(…)` | `endpoint`, `headers`, `timeout`, `gzip`, `insecure`, `roots`, `retry=Retry(initial, max, maxElapsed)` |
| `otel.consoleExporter()`, `InMemoryExporter`, `SpanExporter(export=, close=)` | print spans, keep them for a test, or send them your way |
| `MeterProvider.make(resource)`, `provider.meter(name)`, `provider.addReader(exporter, interval)` | `collect()` gives the values of every instrument |
| `meter.counter`, `upDownCounter`, `gauge`, `histogram(bounds=)` | `add(n, attrs)`, `addDouble`, `set`, `record`; `double=true` for numbers; 2,000 series each, then an `otel.metric.overflow` series |
| `meter.observableGauge(name) { … }`, `observableCounter`, `observableUpDownCounter` | the callback returns `[Observation(value, attrs)]` at each collection |
| `otel.prometheus(provider)`, `otel.metricsResponse(provider)` | the text format 0.0.4: `_total`, unit suffixes, cumulative `_bucket{le=…}`, `target_info` |
| `otel.inject(ctx, &headers)`, `otel.extract(headers)`, `otel.parseTraceparent(s)` | `traceparent` and `tracestate`, with the names in any case |
| `otel.logger(span)`, `otel.loggerFor(ctx)` | a `std.log` logger whose lines carry `trace_id`, `span_id` and `trace_flags` |
| `ServerInstruments.make(tracer, meters)`, `inst.begin(method, route, headers)`, `call.finish(status)` | a server span and the request metrics, for any HTTP server; `otel.traced(inst, handler)` wraps a `std.http` handler |

### Tracing

```suraes
let res = otel.Resource.service("shop", version="1.4.0", namespace="prod")
let batch = otel.BatchProcessor.start(otel.otlpTraces(otel.OtlpConfig(endpoint="https://collector.example.com:4318",
    headers=["authorization": "Bearer {token}"], gzip=true)), res)
let provider = otel.TracerProvider.make(res, [batch.asProcessor()], sampler=otel.Sampler.following(otel.Sampler.ratio(0.1)))
let tracer = provider.tracer("shop", "1.4.0")
```

There is no "current span": a span's context is passed on, to a child (`parent=span.ctx`), to
another task (a `Span` is a small value that tasks share) or to another service (`inject`).
`span.end()` hands the span to the processors; the first `end` counts. A span that was not sampled
still has valid ids, so a trace that is not kept still continues into the services it calls.

**The batch processor** keeps a queue of at most `maxQueue` spans and exports when `maxBatch` are waiting or
every `delay` seconds, from a task of its own. A span that ends when the queue is full is dropped and counted,
never waited for. `flush(timeout)` and `shutdown(timeout)` wake the task at once; `shutdown` hands the last batch
an export deadline of `timeout`, so a collector that is down delays the end of the program by that much and no
more. A processor, or a `Telemetry`, whose last reference goes away shuts down by itself: forgetting
`shutdown` loses nothing, and does not leave tasks behind (Suraes reports those as leaks).

### Propagation

```suraes
// serving: the context of the caller
let parent = otel.extract(req.headers)                      // SpanContext?
let span = tracer.start("GET /orders", parent=parent, kind=otel.SpanKind.server)

// calling: the context of this span
var headers: [String: String] = ["accept": "application/json"]
otel.inject(span.ctx, &headers)                             // traceparent, and tracestate when there is one
```

`traceparent` is read strictly: lower case only, exact lengths and separators, no all-zero ids, not version
`ff`, a later version may be longer; anything else gives `nil` (a new trace) and never a half-read context.
`tracestate` is kept when it is valid (32 members, key and value syntax, no repeated key) and dropped when
it is not; `traceStateSet` and `traceStateRemove` edit it.

### Metrics

```suraes
let m = provider.meter("shop")
let latency = m.histogram("shop.checkout.duration", unit="s", bounds=[0.01, 0.05, 0.1, 0.5, 1.0, 5.0])
latency.record(0.042, [otel.text("route", "/checkout")])
m.observableGauge("shop.queue.length", unit="1") { [otel.Observation(Double(queue.count))] }
```

Cumulative temporality only. The default histogram bounds (0 to 10,000) are those of the other SDKs;
pick your own when the unit is seconds. Series are found by their attributes, whatever the order they are given in.

### Prometheus and `/metrics`

```suraes
http.serve("0.0.0.0:9464", { req ->
    if req.path == "/metrics" { return otel.metricsResponse(provider) }
    …
})
```

`otel.prometheus(provider)` is the text; names get `_total` (counters) and `_seconds`, `_bytes`, `_milliseconds` from
the unit, dots become underscores, label values are escaped, and the resource is a `target_info` line.

### Logs

`std.log` has no hook for fields from outside, so correlation is a logger that carries them:

```suraes
let log = otel.logger(span)
log.info().str("order", "o-17").msg("placed")
// {"level":"info","time":"…","trace_id":"4bf92f3577b34da6a3ce929d0e4736ff","span_id":"00f067aa0ba902b7","trace_flags":"01","order":"o-17","msg":"placed"}
```

### With the `web` package

[examples/web/web_otel.sur](examples/web/web_otel.sur) is a middleware of about ten lines: it starts a server span from the
incoming `traceparent`, runs the rest of the chain, and finishes the span with the response's status and the route (known
only after routing, so it is rebuilt from `req.params`), and a route that answers `/metrics`. The `web` package is not
changed, and `otel` does not depend on it: `inst.begin(method, route, headers)` takes plain values, so the same lines serve
any other server. For `std.http` there is `otel.traced(inst, handler, route=)`.

### The environment

`OTEL_SERVICE_NAME`, `OTEL_RESOURCE_ATTRIBUTES`, `OTEL_TRACES_SAMPLER`, `OTEL_TRACES_SAMPLER_ARG`,
`OTEL_EXPORTER_OTLP_ENDPOINT` (and `…_TRACES_ENDPOINT`, `…_METRICS_ENDPOINT`, used as they are), `OTEL_EXPORTER_OTLP_HEADERS`,
`OTEL_EXPORTER_OTLP_TIMEOUT` (milliseconds), `OTEL_SDK_DISABLED`, `OTEL_TRACES_EXPORTER=none`, `OTEL_METRICS_EXPORTER=none`.
`otel.start` reads all of them; the lower-level calls read the ones that name what they build.

### Retries

An export that fails with 429, 502, 503, 504 or a network error is tried again after `initial` seconds (1), doubled up to `max` (30),
with a random spread of half to one and a half, or after the server's `Retry-After`; it gives up after `maxElapsed` (60) seconds or
at the deadline of the export. Any other status (400, 401, 404, and 500 too, as the OTLP specification says) is not retried.
Closing the exporter ends a wait at once.

### Not supported

- Logs export (OTLP logs): log correlation only. Exemplars, exponential histograms, delta temporality, views
  (renaming and dropping instruments, other bounds per instrument).
- OTLP over gRPC and the JSON encoding; only HTTP with protobuf. No persistent connections: each export is one request,
  so exporting to an `https` endpoint pays a TLS handshake each time (batches of 512 make it small).
- Baggage, other propagators than W3C Trace Context (B3, Jaeger), the `tracestate` consistent-probability sampling
  (`th` and `rv`), span flags in OTLP (the remote bit), and an implicit current span.
- Reading the partial-success part of an export response: a `200` is a success.
- Time has the resolution of `time.now()` (a `Double` of seconds since 1970): about 240 ns.

## Tests

```sh
suraes test        # 86 tests; the live ones pass without doing anything when no collector is set
OTEL_COLLECTOR_ADDR=127.0.0.1:4318 OTEL_COLLECTOR_OUT=/path/to/out suraes test
```

The unit tests check the protobuf encoding byte for byte against the reference implementation
([tests/data/golden.py](tests/data/golden.py) makes the expected bytes with `opentelemetry-proto`), the
`traceparent` and `tracestate` rules, the samplers, the batch processor (size-triggered and timed export, queue
bound, drops, `flush` and `shutdown` time, a stuck exporter), the instruments, the Prometheus text, the retries
against a scripted server, and the server helpers. `tests/live_test.sur` sends spans and metrics to a real
OpenTelemetry Collector and reads what its `file` exporter wrote (`traces.json` and `metrics.json` in
`OTEL_COLLECTOR_OUT`): attributes of every type, events, links, status, kinds, scope, resource, histogram buckets,
cumulative sums.

```yaml
# collector.yaml for otel/opentelemetry-collector-contrib
receivers: { otlp: { protocols: { http: { endpoint: 0.0.0.0:4318 } } } }
exporters: { file/traces: { path: /out/traces.json }, file/metrics: { path: /out/metrics.json } }
service: { pipelines: { traces: { receivers: [otlp], exporters: [file/traces] }, metrics: { receivers: [otlp], exporters: [file/metrics] } } }
```

## Trademarks

This is an independent client for [OpenTelemetry](https://opentelemetry.io/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the OpenTelemetry project. OpenTelemetry is a trademark of The Linux Foundation.

## License

Apache 2.0.
