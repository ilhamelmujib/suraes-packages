# Benchmarks

The same three tools in a server written with each official SDK and with this package,
driven by one program that speaks raw JSON-RPC, so no server gets a faster or slower client
than another.

| Server | SDK |
|---|---|
| `suraes/` | this package |
| `rust/` | `rmcp` 3.16.0 (tokio, axum) |
| `go/` | `github.com/modelcontextprotocol/go-sdk` v1.9.1 (HTTP stateless: with its default, stateful, options it refuses the modern revision) |
| `ts/` | `@modelcontextprotocol/server` 2.6.0 on node 24 |
| `python/` | `mcp` 2.3.0 (`MCPServer`, uvicorn) on Python 3.15 |

Each has the tools `echo` (the text back), `add` (a sum) and `big` (10,000 bytes of text),
no arguments for stdio and `--http PORT` for Streamable HTTP on `127.0.0.1`, and answers both
the modern revision (2026-07-28) and the legacy one (2025-11-25, with `initialize`).

`driver/` starts the server (so that it can read the server's peak memory when it ends) and prints one
line of JSON per run: calls a second, the time from starting the program to the answer of its
first call, and the peak resident memory.

| Scenario | What it does |
|---|---|
| stdio sequential | a request, then its answer, 5,000 times |
| stdio pipelined | 32 requests in flight on the one pipe, 20,000 calls |
| stdio pipelined, 10 KB | 16 in flight, 5,000 calls of `big` |
| http sequential | one connection, 2,000 calls |
| http 16 connections | 16 connections with a call at a time each, 10,000 calls |
| http 16 connections, 10 KB | the same with `big`, 3,000 calls |

(The Python and TypeScript servers get 0.2 and 0.5 times as many calls, to finish in reasonable time.)
`run.py` runs every cell 6 times, drops the first, takes the median, and writes `RESULTS.md`.

## Running

```sh
sh tests/interop/setup.sh                                  # the Python and node SDKs
(cd bench/driver && go build -o ../../build/bench/driver .)
(cd bench/go && go build -o ../../build/bench/go-server .)
(cd bench/rust && cargo build --release && cp target/release/bench-server ../../build/bench/rust-server)
(cd bench/ts && npm install)
(cd bench/suraes && suraes build && cp build/mcpbench ../../build/bench/suraes-server)
python3 bench/run.py --runs 5
```

Peak memory is the `ru_maxrss` of the server process, in bytes on macOS. The numbers in
`RESULTS.md` are from macOS on Apple silicon; Linux was not measured.
