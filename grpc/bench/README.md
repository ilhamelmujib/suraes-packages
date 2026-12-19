# gRPC benchmarks

suraes against [grpc-go](https://github.com/grpc/grpc-go) and [tonic](https://github.com/hyperium/tonic)
(Rust, the fastest one-CPU server in [grpc_bench](https://github.com/LesnyRumcajs/grpc_bench)),
with the same service in each: `helloworld.Greeter` of [proto/helloworld.proto](proto/helloworld.proto),
whose `SayHello` answers with the name it was given, and `SayHellos`, a server stream.

| Workload | What is measured |
|---|---|
| `server-1cpu` | Each server on one CPU (`SURAES_WORKERS=1`, tonic's `current_thread` runtime, `GOMAXPROCS=1`) under [ghz](https://ghz.sh) as grpc_bench runs it: 50 connections, 1,000 calls at once, a name of 100 bytes, 15 s. Calls per second, latency, the server's CPU time per call and its memory at the end. |
| `server-all` | The same with every core for the server (ghz takes cores too). |
| `client-unary` | Each client: 300,000 calls from 100 tasks over one connection to the grpc-go server. Calls per second and latency. |
| `client-stream` | Each client receives a stream of 2,000,000 replies of 100 bytes from the grpc-go server. |
| `client-stream-1k` | The same with 500,000 replies of 1 KB. |
| `server-stream` | The grpc-go client receives 2,000,000 replies of 100 bytes from each server. |

Each number is the median of three runs (`RUNS`), on one machine over loopback; the
servers and clients are separate processes, and ghz shares the machine with the server.

```sh
go install github.com/bojand/ghz/cmd/ghz@latest
./build.sh                    # SURAES=path/to/suraes to use another compiler
python3 run.py                # or: python3 run.py server-1cpu client-unary
```

`run.py` writes `results.json` after each workload; [RESULTS.md](RESULTS.md) has the tables
of the last run.

The programs: [suraes/src/main.sur](suraes/src/main.sur), [go/main.go](go/main.go),
[rust/src/main.rs](rust/src/main.rs). Each serves (`server ADDR`), calls
(`client ADDR CONC N SIZE`) and receives a stream (`stream ADDR COUNT SIZE`).
