<h3 align="center">grpc — gRPC in pure Suraes</h3>

<p align="center">
  A server and a client: unary and streaming calls, code from <code>.proto</code> files,
  metadata, deadlines, status codes, gzip, HTTP/2 with flow control and HPACK.<br>
  On <code>std.net</code> and <code>std.tls</code>: no C library, no OpenSSL. Checked against grpc-go.
</p>

## Install

```sh
suraes add grpc               # or grpc@0.2.2
```

It needs Suraes 0.7 from version 0.3 on, which is not released yet; 0.2.2 needs Suraes 0.4.

## Quick start

Write the code of your `.proto` file once (and again when it changes), with
[examples/generate.sur](examples/generate.sur) or `grpc.generate` in a program of yours:

```sh
suraes run examples/generate.sur -- protos/helloworld.proto src/helloworld.sur
```

```proto
syntax = "proto3";
package helloworld;
service Greeter {
  rpc SayHello(HelloRequest) returns (HelloReply);
  rpc SayHellos(HelloRequest) returns (stream HelloReply);
}
message HelloRequest { string name = 1; }
message HelloReply { string message = 1; }
```

A server:

```suraes
import pkg.grpc
import helloworld.{HelloReply, GreeterHandlers, addGreeter}

fun main() -> Result[(), Error] {
    let server = grpc.Server()
    addGreeter(server, GreeterHandlers(
        sayHello={ req, _ -> ok(HelloReply(message="Hello {req.name}")) },
        sayHellos={ req, tx ->
            for i in 0..<3 {
                tx.send(HelloReply(message="Hello #{i}, {req.name}"))?
            }
            ok(())
        }))
    server.listen("127.0.0.1:50051")           // serves until server.stop()
}
```

A client:

```suraes
import pkg.grpc
import pkg.grpc.{CallOptions}
import helloworld.{HelloRequest, GreeterClient}

fun main() -> Result[(), Error] {
    let c = GreeterClient(conn=grpc.connect("http://127.0.0.1:50051")?)   // or https://
    let r = c.sayHello(HelloRequest(name="Suraes"), CallOptions(timeout=2.0))?
    print(r.message)                                                      // Hello Suraes
    let rx = c.sayHellos(HelloRequest(name="stream"))?
    while let some(m) = rx.next()? {
        print(m.message)
    }
    c.conn.close()
    ok(())
}
```

A call that fails gives a `grpc.Status`: `s.code` (`grpc.NOT_FOUND`, …), `s.msg`, and the
trailers. [examples/greeter.sur](examples/greeter.sur) runs both sides in one program.

## Benchmarks

<!-- bench:start -->
Median of three runs of every workload in [bench/](bench/), Apple M5, macOS, loopback; full tables in [bench/RESULTS.md](bench/RESULTS.md). The machine was shared with other jobs during these runs, so the numbers are noisier than a quiet run. `helloworld.Greeter.SayHello` under [ghz](https://ghz.sh): 50 connections, 1,000 calls at once, a name of 100 bytes.

| Server | calls/s | p50 | p99 | memory |
|---|---:|---:|---:|---:|
| Suraes, one CPU | 75,320 | 6.4 ms | 22.7 ms | 7.1 MB |
| tonic, one CPU | 75,874 | 7.6 ms | 21.3 ms | 19.9 MB |
| grpc-go, one CPU | 63,950 | 12.4 ms | 36.2 ms | 31.9 MB |
| Suraes, every core | 75,732 | 5.7 ms | 21.8 ms | 9.4 MB |
| tonic, every core | 69,924 | 6.4 ms | 28.6 ms | 16.7 MB |
| grpc-go, every core | 70,313 | 6.7 ms | 25.1 ms | 39.7 MB |

Client, 300,000 unary calls from 100 tasks over one connection to a grpc-go server: Suraes 134,891 calls/s (18 MB), grpc-go 126,976 (35 MB), tonic 42,417. Receiving 2,000,000 streamed replies: Suraes 2,176,446 msgs/s in 6 MB, grpc-go 1,318,697 in 24 MB (tonic's client is turned away by grpc-go there). In these runs tonic was ahead in server streaming. Since then messages that wait share a frame: on a busy machine (2026-12-29, least of 4 alternating runs) the same 2,000,000 messages take 0.51 s from Suraes and 0.55 s from tonic, with 0.28 and 0.32 s of the server's CPU time.
<!-- bench:end -->

## What it does

**Code from `.proto` files.** By [`protobuf`](../protobuf): proto3, proto2 and edition 2023,
with imports (the files of `google/protobuf` come built in). Each message becomes a
struct (a class when it holds itself), with `encode()`, `decode(bytes)` and a field for each
field: `oneof` as an enum, `map<K, V>` as a map, `optional` as `T?`, repeated fields as lists
(packed or not, read either way). Each enum becomes an enum with `value()` and
`unrecognized(Int)` for numbers this code does not know. Each service gets a client
(`GreeterClient`, one method per call), a struct of handlers and `addGreeter(server, h)`.

**Calls.** The four kinds, as grpc-go names them:

| Kind | Client | Server handler |
|---|---|---|
| unary | `c.sayHello(req, opts) -> Result[Reply, Status]` | `(Req, Context) -> Result[Reply, Status]` |
| server streaming | `c.list(req)` gives a `Receiver`: `next()` | `(Req, Sender) -> Result[(), Status]` |
| client streaming | `c.upload()` gives a `ClientStream`: `send`, `finish()` | `(Receiver) -> Result[Reply, Status]` |
| both ways | `c.chat()` gives a `BidiStream`: `send`, `closeSend`, `next` | `(Receiver, Sender) -> Result[(), Status]` |

`CallOptions` sets a deadline (`timeout` in seconds, sent as `grpc-timeout`; the client
gives up on time and resets the stream), metadata (`[("x-key", "value")]`) and gzip. On the
server, `Context` has the path, the metadata (`ctx.header(name)`) and the deadline
(`ctx.expired()`). Errors are the sixteen status codes with a message (percent-encoded on the
wire, as the protocol says); an error before any reply goes as Trailers-Only.

**HTTP/2.** HPACK with the dynamic table and Huffman coding, flow control on the connection
and on each stream (a sender waits for window), SETTINGS, PING, GOAWAY, RST_STREAM,
CONTINUATION, padding. The server tells the client how many calls it takes at once
(`maxStreams`, 1,000) and refuses more; messages are limited to `maxMessage` (4 MiB).

**The server** speaks HTTP/2 without TLS, as gRPC servers behind a TLS proxy or inside a
cluster do (`std.tls` has no server side yet). A task reads each connection; unary calls
run on a pool of tasks (`pool`, 256), the calls of one read together; a task per connection
writes the answers, many in one write. With `Server(inline=true)` unary calls run on the
connection's task: the fastest for quick handlers, but a slow one holds back the other calls
of its connection. Streaming calls run on tasks of their own.

**The client** connects with `http://` or `https://` (TLS 1.3 or 1.2, ALPN "h2"; trusted
roots and checks through `tlsConfig`). Any number of tasks may call over one connection.

**Not in this version:** TLS on the server; metadata that a server handler sends back
(headers or trailers of its own); cancelling a call from the client before its deadline;
keep-alive pings, retries, load balancing and name resolution (`dns:///`); the reflection
and health services; compression other than gzip. What code from `.proto` files leaves out
is in the README of [`protobuf`](../protobuf).

## Interop

[interop/run.sh](interop/run.sh) runs a Suraes client against a grpc-go server (HTTP/2
without TLS, then with TLS) and a grpc-go client against the Suraes server, each through
every kind of call: metadata, a 200 KB message, gzip, error statuses, an unknown method,
a deadline, 20,000 streamed messages, all four kinds, and 1,600 calls from 8 tasks at once.

## Trademarks

This is an independent client for [gRPC](https://grpc.io/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the gRPC project. gRPC® is a registered trademark of LF Projects, LLC.
