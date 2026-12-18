# Benchmarks

The same workloads with each client against one mock OpenAI server on the same machine.
`run.py` starts the mock (`mock/`, written in Go: canned answers, so that what is
measured is the client), runs every (client, workload) as a process of its own under
`/usr/bin/time -l`, takes the best of several runs, and writes `results.json` and
`RESULTS.md`.

| Workload | What it does |
|---|---|
| startup | process start to the first chat answer decoded |
| chat1 | 2,000 chat completions (non-streaming, ~700 bytes of JSON each), one after the other; requests/s, p50 and p99 of a request |
| chat64 | 64 tasks (threads for the sync Python client), 125 requests each (8,000 in all) |
| stream | one stream of 100,000 small events (`{"choices":[{"delta":{"content":" ttt"}}]}`, ~190 bytes each), every event decoded, the text counted; tokens/s |
| ttft | 300 streams of 20 events, one after the other; the time from the request to the first decoded token (p50): what the client adds to a stream's start |
| embedf | embeddings of 2,048 vectors of 1,536 numbers as JSON floats (43 MB), 3 answers; ms per answer |
| embedb | the same as base64 (17 MB), the way each SDK does it by default (the Python and Node SDKs ask for base64 themselves and decode it; the Go SDK has no decoder, so the program decodes the base64 text with the standard library) |

Every client checks what it decoded (the length of the text, the sum of some of the
numbers); `run.py` warns when two clients decoded different data.

## Running

```sh
(cd mock && go build -o mock .)                    # the mock server
(cd suraes && suraes build)                        # the openai package
(cd go && go build -o gobench .)                   # openai-go (the official SDK)
(cd rust && cargo build --release)                 # async-openai
(cd node && npm install)                           # openai-node
python3 -m venv venv && venv/bin/pip install openai   # openai-python
BENCH_PYTHON=venv/bin/python python3 run.py [--runs 5] [client] [workload]
```

The mock's `model` field says what to answer: `bench` (a chat completion), `stream-N[-R[-S]]`
(a stream of N events of S bytes, R a second; 0: as fast as the connection takes them),
`embed-N-D` (N vectors of D numbers). It is a program of its own, so other clients can be
pointed at it with `BENCH_URL=http://127.0.0.1:<port>/v1`; it prints its port.

Each client has the settings that suit it best: a pool for as many connections as there
are tasks (Go's `http.Transport`, httpx's `Limits`), no retries (so that a failure shows),
the same messages and parameters in the request. Versions are in `RESULTS.md`.
