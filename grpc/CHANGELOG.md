# Changelog

## 0.3.0

Not released yet. It needs Suraes 0.7 and `protobuf`, which it brings along.

- The code from `.proto` files is made by [`protobuf`](../protobuf): fields that the code does not know are kept and go
  out again, a message that comes in two parts is put together, and proto2 groups and edition 2023 are read. Code made
  by an older version goes on working. The module `pkg.grpc.proto` is gone: use `protobuf.read`.
- A field that is written in another way than its type is no longer an error: it is kept as one that is not known.
- `GenOptions(jsonImport: "pkg.protobuf")` for messages that also go to JSON.
- Messages of a stream that wait to be sent share a DATA frame, up to its largest size, in place of
  one frame each. The peer has much less to do: a stream of 2,000,000 small messages reaches a
  grpc-go client in about 0.4 of the time.
- A message is encoded straight behind the head of its frame: one buffer and one copy less.
- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.

## 0.2.2

- `connect(tlsConfig:)` keeps all of what it is given: the client's certificate (`identity`) and the `fingerprint` were
  left out, so a server that asks for a certificate refused the connection.
- The name in the certificate is checked right for an IPv6 address.

## 0.2.1

- `connect(maxMessage:)` and `clientOn(maxMessage:)`: the largest message that a client accepts, for servers that answer
  with more than 4 MB.

## 0.2.0

- Runs on Suraes 0.7 too.
- `h2.Out.keepPlain(names)`: headers whose values change with every request are kept out of
  the compression's table (used by the [push](../push/) package).

## 0.1.2

- Works with Suraes 0.6 too (`suraes = ">=0.4, <0.7"`). No change in the code.

## 0.1.1

- Works with Suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.1.0

The first release: gRPC in pure Suraes, on `std.net` and `std.tls`, with no C library.
It needs Suraes 0.4.

Before the release the client was measured again (see [bench/RESULTS.md](bench/RESULTS.md)).

- **Client streams push back.** The client gave a stream's window back as the bytes
  arrived, so a stream that the application reads slowly (or a fast server) piled up in an
  unbounded queue: 2,000,000 replies of 100 bytes took 341 MB. Now the window of a stream
  goes back when the application takes the bytes out of the queue (half a window at a
  time, as grpc-go's `inFlow` and h2's `release_capacity` do), so a stream holds at most
  its window (4 MB); the connection's window still goes back at once, as in grpc-go. The
  reader also hands over the DATA of one read as one chunk and the receiver takes the
  messages apart, instead of one queue entry per message: 2,000,000 replies now take
  about 6 MB, and arrive at 1.6 to 2 times the rate of grpc-go's client (measured on a shared machine).
- **Unary calls use less memory and fewer locks.** Objects that the reading task made and
  the task of the call freed (the answer's headers, a queue entry for each message) stay on
  the reader worker's free lists with Suraes 0.4's allocator, so a client that made many
  calls grew without end (91 MB after 300,000 calls; now 18 to 25 MB, flat from 300,000 to 3,000,000 calls apart from the latency list). A unary call now keeps its answer in
  a call object that the reader fills and the next call reuses, the reader checks the
  status itself, and the call is woken through a channel of numbers: nothing is allocated
  by one task and freed by another. The request's headers, message and the stream's window
  go out under one lock, and the reader keeps the call of the frames just before (a
  stream's HEADERS, DATA and trailers come together), which takes the locks of a unary call
  from about fifteen to nine.
- A server that finds the deadline past resets the stream with CANCEL; the client now reports
  DEADLINE_EXCEEDED for that when its own deadline has passed (it said CANCELLED when the
  server was first).
- `bench/run.py` records a client that the server turns away (tonic's against grpc-go,
  with GOAWAY ENHANCE_YOUR_CALM) as a failed cell and goes on.

What it has:

- **Code from `.proto` files**: `grpc.generate` reads proto3 and proto2 files and the files
  they import (the well-known types `empty`, `timestamp`, `duration`, `wrappers` and `any`
  come built in) and writes Suraes: a struct for each message (a class when it holds
  itself), an enum for each enum (with `unrecognized(Int)` for numbers it does not know),
  `oneof`, `map<K, V>`, `optional` (presence), packed and unpacked repeated fields, nested
  messages and enums. For each service: a client struct with one method per call, a struct
  of handlers, and `addService(server, handlers)`. `examples/generate.sur` is the command
  line for it.
- **Protocol Buffers**: every scalar type, zigzag and fixed encodings, unknown fields
  skipped, wrong wire types and malformed input refused, strings checked as UTF-8.
- **Calls**: unary, server streaming, client streaming and both ways, as grpc-go names
  them. Metadata in both directions (request headers in `Context`, trailers in `Status`),
  deadlines (`grpc-timeout`, and the client gives up on time and resets the stream), the
  sixteen status codes with percent-encoded messages, Trailers-Only answers, gzip both ways.
- **HTTP/2**: HPACK with the dynamic table and Huffman coding (RFC 7541 test vectors), flow
  control on the connection and on each stream, SETTINGS, PING, GOAWAY, RST_STREAM,
  CONTINUATION, padding and priority, and the server's limit on calls at once (more are
  refused with REFUSED_STREAM).
- **Server** (HTTP/2 without TLS: behind a TLS proxy, or inside a cluster): a task reads
  each connection; unary calls run on a pool of tasks that grows as calls come, and the
  calls of one read go to it together; a task per connection writes what the calls answer
  in large pieces (as grpc-go's writer and hyper do). `inline=true` runs unary calls on
  the connection's task instead. `stop()` ends it.
- **Client**: `http://` and `https://` (TLS with ALPN "h2", the system's roots or your
  own), any number of tasks calling over one connection.
- **Checked against grpc-go** both ways and over TLS (`interop/run.sh`), and measured
  against grpc-go and tonic (`bench/`).
- Known: the unary-client memory problem comes from the runtime freeing blocks on another thread's free list; the package avoids it for unary calls, but streams read on one task and consumed on another can still show it until the runtime is fixed.
