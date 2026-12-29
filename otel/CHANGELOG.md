# Changelog

## Unreleased

- Spans of many threads at once no longer hold each other up: an ended span waits in the queue of its
  thread group as it is, and the task of the processor makes the data to export. A sampled span
  takes about a third less processor time in a program that ends spans on eight threads.
- A change to a span after `end` does nothing, as the specification asks (events, links, the status and
  the name were still changed).
- A sampled span takes about a sixth less: its locks and counters are read directly, and a span
  without events or links keeps no lists for them.
- Faster instruments: a counter without attributes no longer builds an empty list on each call, series
  are kept per lane (one cell per thread group, added together at collection) so threads that add to
  one series do not fight over a cache line, and the attribute hash reads the values only.
- Faster spans: shared empty lists, one atomic step for the three ids of a root span, and a span queue
  with one list per lane (the bound on the queue is still on all spans together).
- `Counter.add`, `UpDownCounter.add`, `Gauge.set`, `Histogram.record` take `attrs: [Attr]? = nil`
  (a list still works as before).
- Needs Suraes 0.7 (`static let`).

## 0.1.1

- Runs on Suraes 0.7 too.
- `shutdown` returns when the background task has ended, not a moment before, so a program (or a
  test that counts its memory) finds nothing of it still running.

## 0.1.0

The first release. Needs Suraes 0.6 (`suraes = ">=0.6, <0.7"`).

- **Tracing.** `TracerProvider`, `Tracer`, `Span`: attributes, events, links, status, span kinds,
  updating the name, explicit start and end times; parent and child spans by context; limits of
  128 attributes, events and links per span, with the dropped ones counted. A span is a small value
  that tasks share; the first `end` counts.
- **Samplers.** Always on, always off, trace-id ratio (the rule of the specification and of the Go
  and Rust SDKs, so all of them keep the same traces), parent-based with a sampler for each of the
  four cases of a parent; `Sampler.fromEnv()` reads `OTEL_TRACES_SAMPLER`.
- **W3C Trace Context.** `traceparent` read strictly (lower case, lengths, all-zero ids, version `ff`,
  later versions) and written; `tracestate` checked, read and edited; `inject` and `extract`.
- **Processors.** A batch processor (bounded queue, size-triggered and timed export, `flush` and
  `shutdown` that wake its task at once and end within their time-out, drop counters) and a simple
  processor. A processor whose last reference goes away shuts down by itself.
- **Metrics.** Counters, up-down counters, gauges, histograms with explicit buckets, and observable
  gauges and counters; cumulative temporality; a limit of 2,000 series per instrument with an
  overflow series; a periodic reader.
- **Export.** OTLP/HTTP with protobuf for traces and metrics (`/v1/traces`, `/v1/metrics`), written
  by hand and checked byte for byte against the reference implementation; gzip; headers; time-out;
  retries with backoff and jitter on 429, 502, 503, 504 and network errors, following `Retry-After`;
  the `OTEL_EXPORTER_OTLP_*` variables. Prometheus text exposition for metrics. A console exporter and
  an in-memory exporter.
- **Logs.** `otel.logger(span)`: a `std.log` logger whose lines carry `trace_id`, `span_id` and
  `trace_flags`.
- **HTTP servers.** `ServerInstruments`: a server span per request from the incoming `traceparent`,
  `http.server.request.duration` and `http.server.active_requests`, `traced` for the handlers of
  `std.http`, `metricsResponse` for `/metrics`; a middleware for the `web` package in
  [examples/web/](examples/web/web_otel.sur).
- `otel.start(service=…)` sets up tracing and metrics with OTLP from the environment in one call.
- Benchmarks against the OpenTelemetry Go and Rust SDKs ([bench/](bench/)).
