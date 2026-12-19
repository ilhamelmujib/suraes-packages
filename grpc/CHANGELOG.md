# Changelog

## 0.1.0

The first release: gRPC in pure suraes, on `std.net` and `std.tls`, with no C library.
It needs suraes 0.4.

- **Code from `.proto` files**: `grpc.generate` reads proto3 and proto2 files and the files
  they import (the well-known types `empty`, `timestamp`, `duration`, `wrappers` and `any`
  come built in) and writes suraes: a struct for each message (a class when it holds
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
