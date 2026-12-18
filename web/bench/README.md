# pkg.web benchmark

`pkg.web` against the fastest frameworks of other languages. Every server
exposes the same four routes with the same response bytes (checked with an exact
body comparison before anything is timed):

| route | response |
|---|---|
| `GET /plaintext` | `Hello, World!` (`text/plain; charset=utf-8`) |
| `GET /json` | `{"message":"Hello, World!"}` (`application/json`) |
| `GET /users/:id` | `{"id":N,"name":"user"}` (the id is parsed, then serialised) |
| `POST /echo` | decodes `{"id":N,"name":"..."}` into a struct, encodes it back |

| dir | server |
|---|---|
| `suraes/` | pkg.web (suraes, `suraes.toml` depends on `../..`) |
| `rust/` | actix-web 4 (`actix`), axum 0.8 (`axum`) — release, `lto = "fat"`, `codegen-units = 1`, `panic = "abort"` |
| `go/` | `net/http` (stdlib ServeMux), Fiber v2 |
| `node/` | Fastify 5 on Node, one process (the default; no cluster) |
| `python/` | FastAPI + uvicorn, 1 worker, uvloop + httptools |

Bun/Hono is picked up automatically when `bun` is on PATH and `node/hono-bun.js`
exists (not part of the published results: bun was not installed).

Worker counts are each framework's default (suraes: `SURAES_WORKERS` = cores;
actix: cores; tokio: cores; Go: `GOMAXPROCS` = cores), the load generator takes
4 threads of the same machine.

## Workloads

All with `wrk -t4 --latency`, keep-alive, on loopback.

| name | what | connections |
|---|---|---|
| `plaintext` | `GET /plaintext` | 128 |
| `json` | `GET /json` | 128 |
| `param` | `GET /users/12345` | 128 |
| `post-echo` | `POST /echo`, 64 byte body (`wrk-post.lua`) | 128 |
| `pipelined` | 16 pipelined `GET /plaintext` per write (`wrk-pipeline.lua`, like TechEmpower) | 128 |
| `conn512` | `GET /plaintext`, many connections | 512 |

Per workload: every server gets one 10 s warm-up (discarded), then 3 rounds of
10 s, the servers taking turns inside each round; the median round by req/s is
reported. Also measured: start-up to the first correct answer (median of 3 cold
starts), idle RSS (3 s after start), peak RSS (sampled every 250 ms during a
10 s `conn512` run, includes child processes), binary size.

## Run

```sh
./run-macos.sh                       # build everything, run everything
SKIP_BUILD=1 ./run-macos.sh
ONLY=suraes,actix WORKLOADS=plaintext,json ROUNDS=1 DURATION=5 WARMUP=2 ./run-macos.sh
```

Needs `suraes` (set `SURAES_BUILD=<dir with the suraes binary>` if it is not on
PATH), `cargo`, `go`, `node`/`npm`, `python3`, `wrk` (`brew install wrk`).
Build steps by hand:

```sh
(cd suraes && suraes build)                       # build/webbench
(cd rust && cargo build --release)                # target/release/{actix,axum}
(cd go && mkdir -p bin && go build -o bin/nethttp ./nethttp && go build -o bin/fiber ./fiber)
(cd node && npm install)                          # node fastify.js
(cd python && python3 -m venv venv && venv/bin/pip install -r requirements.txt)
```

The servers read the listen address from `ADDR` (default `127.0.0.1:8080`).

The timed parts take a lock directory (`BENCH_LOCK`, default
`$TMPDIR/webbench.lock`, `mkdir`/`rmdir`) so several benchmarks on one machine
do not overlap. `run.py` writes `results.json`; `report.py` turns it into the
markdown tables of `RESULTS.md`.
