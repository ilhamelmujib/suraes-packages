# Benchmarks

The same workloads with each client against one mock Claude API server on the same machine.
`run.py` starts the mock (`mock/`, written in Go: canned answers, so that what is measured is
the client), runs every (client, workload) as a process of its own under `/usr/bin/time -l`,
takes the best of several runs, and writes `results.json` and `RESULTS.md`.

| Workload | What it does |
|---|---|
| startup | process start to the first message decoded |
| msg1 | 2,000 messages (non-streaming, ~700 bytes of JSON each), one after the other; requests/s, p50 and p99 of a request |
| msg64 | 64 tasks (threads for the sync Python client), 125 requests each (8,000 in all) |
| stream | one stream of 100,000 `text_delta` events (~110 bytes each), every event decoded, the text counted; events/s |
| ttft | 300 streams of 20 events, one after the other; the time from the request to the first decoded text delta (p50): what the client adds to a stream's start |
| tool | one stream of a tool call whose input arrives in 100,000 `input_json_delta` fragments, put back together into the final message with each SDK's accumulator (Go: `Message.Accumulate`, Rust: `accumulate()`, Python/Node: `messages.stream()` and the final message) |
| batch | retrieving a batch and reading its 50,000 JSONL result lines, every message decoded |

Every client checks what it decoded (the length of the text or of the tool input);
`run.py` warns when two clients decoded different data.

## Running

```sh
(cd mock && go build -o mock .)                        # the mock server
(cd suraes && suraes build)                            # the anthropic package
(cd go && go build -o gobench .)                       # anthropic-sdk-go (official)
(cd rust && cargo build --release)                     # anthropic (official Rust SDK)
(cd node && npm install)                               # @anthropic-ai/sdk (official)
python3 -m venv venv && venv/bin/pip install anthropic # anthropic (official Python SDK)
BENCH_PYTHON=venv/bin/python python3 run.py [--runs 5] [client] [workload]
```

The mock's `model` field says what to answer: `bench` (a message, or a 20-event stream),
`stream-N` (N text deltas), `tool-N` (a tool call whose input comes in N fragments); a GET of
`msgbatch_N` gives an ended batch whose results are N lines. It is a program of its own, so
other clients can be pointed at it with `BENCH_URL=http://127.0.0.1:<port>`; it prints its
address.

Each client has the settings that suit it best: a pool for as many connections as there
are tasks (Go's `http.Transport`, httpx's `Limits`), no retries (so that a failure shows),
the same system prompt, message and `max_tokens`. Versions are in `RESULTS.md`.
