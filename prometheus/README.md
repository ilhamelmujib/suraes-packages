# prometheus

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/prometheus-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**The labels of a metric are a struct, so a wrong one does not compile:** metrics for Prometheus, queries whose answers are structs too, and metrics of jobs that are over in a moment.

```sh
suraes add prometheus           # or prometheus@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.prometheus as prom

@derive(Json, Eq)
struct Call {
    route: String
    status: Int
}

static let calls: prom.Counters[Call] = prom.counters("http_requests_total", "Requests that were answered.")
static let took: prom.Histogram = prom.histogram("http_request_duration_seconds", "How long they took.")

fun answer(route: String) {
    took.time {
        // …
        calls.add(Call(route: route, status: 200))
    }
}

fun main() fails {
    answer("/orders")
    prom.serve("0.0.0.0:9100")?          // http://…:9100/metrics
}
```

A metric stands next to the code that it measures, and nobody has to hand it around. In a server of your own, `/metrics` answers with `prom.text()` and the type `prom.CONTENT_TYPE`.

## Metrics

| | |
|---|---|
| `counter(name, help)` | grows: `add()`, `add(2.5)` |
| `gauge(name, help)` | goes up and down: `set`, `add`, `subtract`, `setToNow()`, `during { … }` counts what is running |
| `watch(name, help) { queue.count }` | asked for whenever Prometheus asks |
| `histogram(name, help, bounds:)` | how often, by size: `record(v)`, `time { … }` |
| `counters`, `gauges`, `histograms` | the same with labels: `calls.add(Call(…))`, `calls.at(Call(…))`, `calls.remove(Call(…))` |

The fields of the struct are texts, whole numbers, `Bool`s and enums. An empty text is a label that is not there. A name that Prometheus would not take ends the program when the metric is made, not later when somebody misses the numbers.

**A label with a million values does no harm.** Somebody puts the id of a user into a label, and Prometheus runs out of memory. Here a metric has at most 2,000 series (`most:`). What comes after them is counted together, with the labels `other`, so that sums stay right; the log says so once, and `prometheus_client_over_limit_total` says how much it is.

`prom.Registry()` holds metrics of its own, for a test or a part of a program.

## Queries

```suraes
@derive(Json)
struct Load {
    route: String
    status: Int
    value: Double
}

let p = prom.connect("http://localhost:9090")?          // or PROMETHEUS_URL
let busy: [Load] = p.rows("sum by (route, status) (rate(http_requests_total[5m]))")?
let all = p.value("sum(up)")?                           // Double?
let day = p.lines("up", from: time.now() - 86400.0, step: 5.0)?
```

A field gets the label of its name, `value` the value and `at` the time. `query` gives labels and values as they are.

`lines` gives as many points as you ask for: Prometheus itself stops at 11,000 for a series, so more are asked for in parts. What Prometheus warns about, such as an answer of which a part is missing, goes to the log or to `connect(onWarning:)`.

Texts from outside go into a query with `prom.quoted(text)`, and into a pattern with `prom.quoted(prom.plain(text) + ".*")`; nothing in them can leave the quotes.

`names()`, `values(label, of:)`, `targets()` and `alerts()` tell what there is.

## Jobs that are over in a moment

```suraes
p.push(job: "nightly")?
```

sends the metrics of the program right to Prometheus, without a Pushgateway. It has to run with `--web.enable-remote-write-receiver`. `send([prom.Point(…)])` sends points of your own.

When an answer gets lost, the metrics are sent again, and count once. For points of your own, of which a series has several, Prometheus cannot always tell whether they were there; then the error is `.unsure`, and not a guess.

## Errors

`PromError`: `.refused(status, kind, message)` with the words of Prometheus (`e.isQuery()` for a query with a mistake; the message says where), `.connect`, `.unsure`, `.shape` (a series does not fit the struct), `.invalid`, `.answer`. What can go well the next time is tried up to five times, with pauses.

## Speed

Nanoseconds for one, lower is better; the best of several rounds, one library after the other, on a Mac with Apple silicon that had other work to do. client_golang is the official library for Go.

| | Suraes | client_golang 1.25 |
|---|---:|---:|
| a counter | 8.5 | **2.6** |
| a counter with 3 labels | 63 | 62 |
| a histogram with 3 labels | 75 | 75 |
| a counter with 3 labels, 8 tasks at once | 228 | **147** |
| `/metrics`, for each of 10,000 series | **185** | 1,234 |

Where a counter is added to very often, keep it: `let c = calls.at(Call(…))`.

## What was tried

The tests run against Prometheus 3.17 on macOS (arm64 and x86-64): it asks a program for its metrics, takes the ones that are sent, answers queries and fires an alert. Its own `promtool` checks the text. Among the tests: names and labels with quotes, backslashes and new lines, 30,001 points of a series, a line that throws answers away, and one that knows only the first form of the protocol (a server of our own). On Linux the tests that need no server run.

Not tried: Mimir, Thanos and VictoriaMetrics, which speak as Prometheus does, and one behind TLS. That a password goes along was tried by hand.

Not there: native histograms (they are said to be there, and not read), summaries, exemplars, the text of OpenMetrics, the Pushgateway, and writing rules. What is told of the process (memory, time, open files) is told only on Linux, but for its start. For traces, and metrics that go to an OpenTelemetry Collector, there is the package [otel](../otel).

## Trademarks

This is an independent client for [Prometheus](https://prometheus.io/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the Prometheus project. Prometheus is a trademark of The Linux Foundation.
