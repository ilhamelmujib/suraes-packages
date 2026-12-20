# Benchmarks

The same eight workloads in suraes and in the two reference SDKs: the **OpenTelemetry Go
SDK** (`go.opentelemetry.io/otel` 1.48.0) and the **OpenTelemetry Rust SDK**
(`opentelemetry_sdk` 0.33.1). Each program takes the workload as its argument and prints one line,
`RESULT workload=… n=… secs=…` (and `dropped=…` for the span workloads); `run.py` runs each
workload in a process of its own, `/usr/bin/time -l` gives the memory and the CPU time.
`BENCH_SCALE=0.01` runs a hundredth of every workload (to try a program).

| Workload | What it does |
|---|---|
| `span-off` | 5,000,000 spans with sampling off (`AlwaysOff`): start, three attributes (text, integer, text), end |
| `span-on` | 1,000,000 of the same spans with sampling on and the default batch processor (queue of 2048, batches of 512, every 5 s) and an exporter that throws the spans away; spans that find the queue full are dropped, and counted |
| `span-on-par` | the same from 8 threads (125,000 each) |
| `export-batch` | 200,000 spans with five attributes, an event, and an error status on every tenth, ended by one thread into a queue big enough for all of them (262,144) and exported as OTLP/protobuf over HTTP to a local receiver in batches of 512; the clock stops when `shutdown` returns, so it counts creating, encoding and sending |
| `counter-add` | 20,000,000 `add(1)` to a counter, no attributes |
| `counter-add-attrs` | 5,000,000 `add(1)` with three attributes (two texts and an integer), built in each call |
| `counter-par` | 8,000,000 of those from 8 threads, all to one series |
| `histogram-record` | 5,000,000 `record` into a histogram with the 15 default bounds, two attributes |

Every metric workload collects once at the end and checks that the sum (or the count) is `n`;
a program that finds another number exits with an error.

The span workloads use what each SDK offers for the same job: `tracer.Start`, `SetAttributes`,
`End` in Go; `tracer.start`, `set_attribute`, `end` in Rust; `tracer.start`, `setText` and
`setInt`, `end` in suraes. In all three the default sampler for `AlwaysOff` still makes a span
with ids that can be passed on, so the cost of a span that is not sampled is that of making the ids,
asking the sampler, and calling the methods of a span that does nothing.

`export-batch` sends to `run.py`'s receiver (a Python server that reads the body and answers
`200`), so it measures the SDK and not the receiver, but the receiver is a Python program:
the numbers are for comparing the three SDKs on the same receiver, not for a production
collector. No compression and no TLS, for all three.

## Running

```sh
(cd suraes && suraes build)                                   # build/otelbench
(cd go && mkdir -p bin && go build -o bin/otelbench .)        # the Go SDK
(cd rust && cargo build --release)                            # the Rust SDK
python3 run.py              # ROUNDS=3, ONLY=suraes,otel-go, WORKLOADS=span-off,counter-add
python3 report.py results.json
```

`run.py` takes `BENCH_LOCK` (a directory made with `mkdir`; it waits while it exists) so that
benchmarks on one machine do not disturb each other, and `SINK_PORT` (14318) for the receiver.
Memory is the peak resident size of the whole process; CPU is user plus system time of the whole
process, which includes starting the program.
