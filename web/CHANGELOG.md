# Changelog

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
