# Changelog

## Unreleased

- `Request.bytes` gives the whole body or an error, and `Request.failure` the status that an error will have: for middleware.
- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.

## 0.7.0

- **HTTPS without a proxy** (needs suraes 0.7): `app.over = secure.tls(identity)` with `import pkg.web.secure`. TLS 1.3, with a
  certificate from a PEM file or one made on the spot for a local network. A server that does not import it stays as small
  as it was.

## 0.6.1

- **Memory no longer grows on a connection that stays open.** Values that were overwritten while a
  request was answered (the read buffers of `redis` and `postgres`, for example) were freed only
  when the client closed the connection. A server under load behind a proxy, or with clients that
  keep connections open, could reach its memory limit within seconds. Update from any version.

## 0.6.0

- **`web.compressed()`**: a middleware that compresses responses for clients that read it, with gzip
  and, through `also=`, with other encodings such as those of `pkg.zstd`.

## 0.5.0

Needs Suraes 0.6.

- Runs on Suraes 0.7 too.
- **`req.route`**: the route that answered, as it was written (`/users/:id`), for a middleware
  that counts requests by route.
- **Bodies are read on demand.** A body over 64 KB is read when the handler asks for it, after
  the middleware: a request that is refused is answered before its file is sent.
  - `req.maxBody`: the limit of this request, for a route that takes more (or less) than `app.maxBody`.
  - `req.read()`, `req.save(path)`: the body in pieces, or into a file; `req.length()`: the size
    the client declared.
  - `req.parts()`: the parts of a multipart form one after the other, each with `read`, `bytes`,
    `text` and `save(path)`. A server that took a 100 MB upload used 3 MB of memory.
  - `413` now comes when a handler reads a body that is too large, through `app.onError`, and no
    longer for a body that nobody reads. `100 Continue` is sent when the body is read.
- **`server.stop(grace=20.0)`** stops gracefully: no new connections, idle ones closed, and the
  requests being answered get their responses. `stop()` cuts them off, as before, and the port is
  now free at once.
- Faster responses: each connection keeps the bytes of its response head (the status line,
  `Date`, `Content-Length` and repeated headers) and reuses them instead of rebuilding them
  for each response, and the query string is parsed in one pass, with no decoding for a
  pair that has no `%` or `+`.

## 0.4.0

Needs Suraes 0.6 (`Conn.peerAddress()`).

- `req.ip()`: the client's IP address. It is the connection's, unless the request comes
  from one of `app.trustedProxies` (addresses, ranges such as `10.0.0.0/8`, `loopback`,
  `private`); then it is read from `X-Forwarded-For` from the right, skipping trusted
  proxies, so a client cannot forge it.
- `req.remoteAddr()`: the other end of the connection, `host:port`.
- `web.request(…, remoteAddr=)` for tests.

## 0.3.0

Needs Suraes 0.5.

- `web.accessLog()`: a middleware that logs each request with `std.log` (`method`, `path`,
  `status`, `ms`, and `requestId`; `warn` for a status of 500 or more).
- `web.requestId()`: a middleware that keeps the client's `X-Request-Id` (1 to 128 visible
  characters) or makes a new UUID v7, sets `req.get("requestId")`, and sends it back.

## 0.2.0

Needs Suraes 0.4.

- `codec.percentEncode` and `codec.percentDecode` now call `std.url` (`lenient=true`, so a `%` without two hex digits is still kept as is); about 1.6x faster on typical path and query values. Needs Suraes 0.4. One difference: an escape at the very end of the text (`a%41`) is now decoded; before, it was left as `%41`.

## 0.1.0

- The first version: an `App` with routes (`:params`, `*rest`), middleware (`logger`,
  `cors`), mounted apps, request bodies as text, JSON, forms and multipart uploads,
  cookies, redirects, static files (entity tags, byte ranges), server-sent events, and
  errors made into responses (`req.fail(status, message)`).
- Its own HTTP/1.1 server on `std.net`: a lightweight task for each connection,
  keep-alive, pipelining, chunked bodies, `Expect: 100-continue`, limits on the head and
  the body.
- `app.handle(web.request(…))` runs a request without a socket, for tests.
- `req.header(name)` and `req.headers()` read the request's headers the first time a
  handler asks for them; the server itself reads only `Content-Length`,
  `Transfer-Encoding`, `Expect` and `Connection` (a second `Content-Length` is refused).
- `web.upgrade(name, headers) { up -> … }`: a `101 Switching Protocols` response, after which
  the handler gets the connection and the bytes already received (`up.conn`, `up.rest`), as the
  websocket package uses it.
- A response header whose name or value holds CR, LF or NUL is left out (RFC 9110 §5.5).
- The server's tasks are made as connections come (at most 256 kept, as before), and a
  connection reads into a buffer that starts at 1 KB and grows only when a read fills it:
  an idle server takes 2.3 MB of memory instead of 7.0, and 512 open connections 15.0 MB
  instead of 22.1.
