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
