<h3 align="center">grpc — gRPC in pure suraes</h3>

<p align="center">
  A server and a client: unary and streaming calls, code from <code>.proto</code> files,
  metadata, deadlines, status codes, gzip, HTTP/2 with flow control and HPACK.<br>
  On <code>std.net</code> and <code>std.tls</code>: no C library, no OpenSSL. Checked against grpc-go.
</p>

## Install

```sh
suraes add grpc               # or grpc@0.1.0
```

It needs suraes 0.4.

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
    let r = c.sayHello(HelloRequest(name="suraes"), CallOptions(timeout=2.0))?
    print(r.message)                                                      // Hello suraes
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
First measurements (single runs of 10 to 16 s, Apple M5, macOS, loopback; the median of
three runs of every workload in [bench/](bench/) follows in [bench/RESULTS.md](bench/RESULTS.md)).
`helloworld.Greeter.SayHello` under [ghz](https://ghz.sh) as grpc_bench runs it: 50
connections, 1,000 calls at once, a name of 100 bytes.

| Server | calls/s | p50 | p99 | memory |
|---|---:|---:|---:|---:|
| suraes, one CPU | **113,097** | **3.9 ms** | **13.7 ms** | **7.2 MB** |
| tonic (Rust), one thread | 101,271 | 5.2 ms | 16.3 ms | 20.3 MB |
| grpc-go, `GOMAXPROCS=1` | 89,330 | 8.9 ms | 23.3 ms | not measured |
| suraes, every core | **106,326** | **4.0 ms** | **15.0 ms** | **10.1 MB** |
| tonic, every core | 82,729 | 5.1 ms | 31.0 ms | 15.8 MB |
| grpc-go, every core | 80,242 | 5.7 ms | 26.5 ms | 42.6 MB |

With every core, ghz itself takes much of the machine, so those rows measure less than
the servers can do. The client and streaming workloads are not measured yet.
<!-- bench:end -->

## What it does

**Code from `.proto` files.** proto3 and proto2, with imports (the well-known types
`empty`, `timestamp`, `duration`, `wrappers` and `any` come built in). Each message becomes a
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
and health services; compression other than gzip; proto2 default values (fields start at
zero), extensions and groups; the JSON mapping of messages.

## Interop

[interop/run.sh](interop/run.sh) runs a suraes client against a grpc-go server (HTTP/2
without TLS, then with TLS) and a grpc-go client against the suraes server, each through
every kind of call: metadata, a 200 KB message, gzip, error statuses, an unknown method,
a deadline, 20,000 streamed messages, all four kinds, and 1,600 calls from 8 tasks at once.
