<h1 align="center">web</h1>

<h3 align="center">A web framework in pure Suraes.</h3>

<p align="center">
  Routes with parameters, middleware, JSON into your structs, forms and uploads, cookies,
  static files and server-sent events, on its own HTTP/1.1 server. No C libraries.
</p>

<p align="center">
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#guide">Guide</a> ·
  <a href="#what-it-does">Features</a> ·
  <a href="bench/">Run the benchmarks</a>
</p>

## Benchmarks

`pkg.web` against actix-web and axum (Rust) and Fiber (Go), each with its default number of
worker threads, all answering the same four routes with the same bytes (checked before
anything is timed). `wrk -t4` on the same machine, keep-alive, loopback; every server gets a
10 s warm-up, then 3 rounds of 10 s taken in turns. macOS 26 on an Apple M5 (4 performance
and 6 efficiency cores); Suraes `main` after 0.3.0 (its scheduler fix is in the next release).

<!-- bench:start -->
Requests per second (median of 3 rounds of 10 s; higher is better):

| Workload | Suraes<br><sub>pkg.web</sub> | Rust<br><sub>actix-web</sub> | Rust<br><sub>axum</sub> | Go<br><sub>Fiber</sub> |
|---|---|---|---|---|
| plaintext: `GET /plaintext` | 184k | **185k** | 183k | 181k |
| json: a struct as JSON | **173k** | 172k | 170k | 165k |
| param: `GET /users/:id` | **165k** | 165k | 164k | 160k |
| post-echo: JSON in, JSON out | 160k | **160k** | 160k | 157k |
| pipelined: 16 requests per write | 2.33M | **2.38M** | 1.34M | 1.08M |
| conn512: 512 connections | 165k | 165k | **167k** | 164k |

Latency, 99th percentile (ms; lower is better):

| Workload | Suraes<br><sub>pkg.web</sub> | Rust<br><sub>actix-web</sub> | Rust<br><sub>axum</sub> | Go<br><sub>Fiber</sub> |
|---|---|---|---|---|
| plaintext: `GET /plaintext` | 0.84 | 0.80 | **0.77** | 0.93 |
| json: a struct as JSON | 0.95 | 0.88 | **0.84** | 1.05 |
| param: `GET /users/:id` | 1.01 | 0.88 | **0.85** | 1.09 |
| post-echo: JSON in, JSON out | 1.26 | **0.92** | 0.99 | 1.17 |
| pipelined: 16 requests per write | 14.01 | 11.31 | **3.34** | 5.88 |
| conn512: 512 connections | 3.64 | 3.31 | **3.20** | 3.21 |

Server CPU per request (µs, user and system time of all its threads; lower is better):

| Workload | Suraes<br><sub>pkg.web</sub> | Rust<br><sub>actix-web</sub> | Rust<br><sub>axum</sub> | Go<br><sub>Fiber</sub> |
|---|---|---|---|---|
| plaintext: `GET /plaintext` | 25.7 | **22.0** | 24.9 | 27.3 |
| json: a struct as JSON | 27.8 | **22.6** | 26.0 | 29.1 |
| param: `GET /users/:id` | 29.5 | **23.8** | 27.1 | 30.5 |
| post-echo: JSON in, JSON out | 32.2 | **25.3** | 28.3 | 31.4 |
| pipelined: 16 requests per write | 2.6 | **2.6** | 5.2 | 3.9 |
| conn512: 512 connections | 28.4 | **24.0** | 27.2 | 29.3 |

| | Suraes<br><sub>pkg.web</sub> | Rust<br><sub>actix-web</sub> | Rust<br><sub>axum</sub> | Go<br><sub>Fiber</sub> |
|---|---|---|---|---|
| binary (MB) | 0.47 | 3.34 | 0.96 | 10.76 |
| start to first answer (ms) | 12.8 | 11.7 | 11.8 | 13.1 |
| memory idle / 512 connections (MB) | 7.5 / 22.5 | 4.7 / 15.0 | 2.3 / 15.7 | 12.2 / 23.0 |
<!-- bench:end -->

What these say, plainly:

- **Requests per second** are a tie: all four are within 1–2% of each other on every workload
  but pipelining, closer than the spread between rounds. With 16 requests per write, Suraes and
  actix-web serve about 2.3–2.4M a second, against 1.3M for axum and 1.1M for Fiber.
- **Latency**: Suraes has the lowest average on four of six workloads. At the 99th percentile
  actix-web and axum are ahead by 0.05–0.3 ms, and pipelined by more (14 ms against 3–11 ms).
- **CPU**: Suraes uses 10–25% more CPU per request than actix-web, and about as much as axum and
  Fiber. Most of the difference is time in the kernel.
- **Size**: the smallest binary (0.45 MB). Memory sits between the Rust servers and Fiber.

The gaps in p99 and CPU are being worked on; these numbers will change with them.

## Install

```sh
suraes add web               # or web@0.7.0
```

web 0.5 needs Suraes 0.6. With Suraes 0.5, use web 0.3.0: `suraes add web@0.3.0`.

## Quick start

```suraes
import pkg.web

@derive(Json)
struct Note {
    title: String
    done: Bool = false
}

fun main() -> Result[(), Error] {
    var app = web.App()
    app.get("/") { req -> ok(web.text("hello")) }
    app.get("/hello/:name") { req -> ok(web.text("hello, {req.param("name")}")) }
    app.post("/notes") { req ->
        let note: Note = req.json()?
        ok(web.json(note, status=201))
    }
    app.listen("127.0.0.1:8080")
}
```

```sh
curl localhost:8080/hello/ana                         # hello, ana
curl -X POST localhost:8080/notes -d '{"title": "x"}'  # {"title":"x","done":false}
```

[`examples/notes.sur`](examples/notes.sur) is a whole JSON API (list, add, read, change,
delete) with shared state, a logger, CORS and static files;
[`examples/events.sur`](examples/events.sur) streams server-sent events to a page.

## Guide

### Routes

`app.get`, `post`, `put`, `patch`, `delete` and `any` take a pattern and a handler. A
part of a pattern that starts with `:` matches one part of the path, and `*name` at the
end matches the rest of it. `req.param("id")` gives the value, decoded (`%20` is a space).

```suraes
app.get("/users/:id") { req -> ok(web.text("user {req.param("id")}")) }
app.get("/files/*path") { req -> ok(web.text(req.param("path"))) }  // /files/a/b.txt → a/b.txt
```

A pattern without parameters is found at once; the others are tried in the order they
were added. `HEAD` is answered by the `GET` route (without the body). A path that some
route has, but not for the request's method, gets `405 Method Not Allowed` with an
`Allow` header, and `OPTIONS` gets `204` with the same header.

### Handlers and errors

A handler is a `(Request) -> Result[Response, Error]`, so `?` works in it. An error
becomes a response:

| The error | The response |
|---|---|
| `err(req.fail(404, "no note 7"))` | `404`, the message as text |
| a body that `req.json()` cannot decode | `400`, with where JSON went wrong |
| a body that is not UTF-8 (`req.text()`) | `400` |
| any other error (`db.query(…)?`) | `500 Internal Server Error`, without the message (`app.debug = true` sends it) |

`app.onError = some({ req, status, message -> web.json(["error": message], status=status) })`
makes all of them, and the 404 and 405 of the router, as you like.

### Requests

| | |
|---|---|
| `req.method`, `req.path`, `req.rawQuery`, `req.body` | as sent |
| `req.param("id")` | a route parameter |
| `req.query("page")` | a query parameter, decoded, or `nil`; `req.queries()` all of them in order |
| `req.header("content-type")` | any case, or `nil`; `req.headers()` all of them (lowercase names), read from the request when first asked |
| `req.cookie("session")` | or `nil` |
| `req.ip()` | the client's IP address; behind a proxy, see [Behind a proxy](#behind-a-proxy) |
| `req.remoteAddr()` | the other end of the connection, `host:port` |
| `req.text()` | the body as text |
| `req.json()` | the body decoded into the type asked for (`let n: Note = req.json()?`) |
| `req.form()` | the fields of an `application/x-www-form-urlencoded` body |
| `req.multipart()` | the parts of a `multipart/form-data` body: fields and files (`name`, `filename`, `contentType`, `data`) |
| `req.set(k, v)`, `req.get(k)` | values that middleware passes on to handlers |
| `req.route` | in a middleware, after `next.run(req)`: the route that answered (`/users/:id`) |

### Responses

`web.text(s)`, `web.html(s)`, `web.json(value)` (anything `Json`: a struct with
`@derive(Json)`, a list, a map), `web.bytes(b, contentType=…)`, `web.redirect(url)`,
`web.status(204)`, `web.file(req, path)` and `web.events { … }`, each with `status=`.
A response is a value: `.header(name, value)`, `.withStatus(code)` and
`.cookie(web.Cookie(name=…, value=…, maxAge=3600))` give a changed copy.

### Middleware

A middleware gets the request and `next`, the rest of the chain; it answers by itself,
or calls `next.run(req)` and may change the response. They run in the order of
`app.use`, before the router, so they see the requests no route takes too.

```suraes
app.use(web.logger { line ->                       // GET /notes 200 41µs
    print(line)
    io.flush()                                      // (import std.io) at once, not at exit
})
app.use(web.cors(origins=["https://app.example"]))  // and its preflight requests
app.use(web.requestId())    // X-Request-Id: the client's, or a new UUID v7
app.use(web.accessLog())    // a std.log event for each request, with the id
app.use { req, next ->
    let some(token) = req.header("authorization") else {
        return ok(web.text("sign in first", status=401))
    }
    req.set("user", userOf(token))
    next.run(req)
}
```

### Compression

```suraes
app.use(web.compressed())
```

Text, JSON, scripts, styles and SVG of 1 KB or more go out with gzip to clients that read it;
images, event streams, `Range` answers and what has a `Content-Encoding` already stay as they
are. `Vary`, `ETag` and `Content-Length` are kept right. A JSON answer of 9.2 KB becomes 2.0 KB
in about 60 µs (Apple silicon, one core, `level=2`, the default); 6 makes it 1.7 KB in 210 µs.

With [zstd](../zstd/), browsers that read it (Chrome, Firefox) get 1.8 KB in about 70 µs, and the
others gzip:

```suraes
app.use(web.compressed(also=[("zstd", { b -> zstd.compress(b) })]))
```

Each response is compressed when it is sent, files too, and nothing is kept: behind a proxy or
CDN that compresses, leave this out. Leave it out too for pages that show a secret next to text
from somebody else, whose length can tell the secret (BREACH).

### More than one app

`app.mount("/api", api)` adds the routes of `api` under `/api`; `api`'s middleware runs
for them only, after the app's.

### Static files

`app.files("/assets", "public", maxAge=3600)` serves the files under `public/`: their
media type from the extension, an entity tag (`If-None-Match` gets `304`), byte ranges
(`Range` gets `206`), and a folder's `index.html`. A path that would leave the folder
(`..`, also encoded) is not found. `web.file(req, "public/index.html")` sends one file,
for a single-page application.

### Server-sent events

```suraes
app.get("/ticks") { req -> ok(web.events { s ->
    while s.connected() {
        if !s.send("tick", event="time", id="1") { break }
        time.sleep(1.0)
    }
}) }
```

The stream stays open while the function runs; `send` returns false once the client has
gone away or the server is stopping.

### Large bodies and uploads

A body is read when the handler asks for it (one of up to 64 KB comes with the request), so a
middleware that refuses a request does so before a large file is sent. `req.maxBody` is
the limit for this request; it starts as `app.maxBody`, and a handler sets another before
it reads:

```suraes
app.post("/videos") { req ->
    req.maxBody = 210 * 1048576
    let parts = req.parts()?                    // multipart/form-data, one part after the other
    while let some(part) = parts.next()? {
        when part.name {
            "title" -> title = part.text()?
            "video" -> size = part.save("incoming/{id}.mp4")?      // to the disk, piece by piece
            else -> {}                          // skipped
        }
    }
    ok(web.status(201))
}
```

`req.save(path)` does the same with a body that is the file itself, and `req.read()` gives
the next piece of it. `req.length()` is the size the client declared. `req.body`, `text`,
`json`, `form` and `multipart` read all of it into memory. Too much is answered with `413`
(through `app.onError`), a body that breaks off with `400`, and no half-written file is left.

### Serving

`app.listen("0.0.0.0:8080")` serves until the process ends. To stop it, bind first:

```suraes
let server = app.bind("127.0.0.1:0")?   // port 0: a free one
print(server.address)
scope {
    spawn app.serve(server)
    …
    server.stop()
}
```

`stop` cuts off what is being answered. A server that is replaced by a new version stops
gracefully instead: `stop(grace=20.0)` refuses new connections, closes those that wait for
a request, and gives the requests being answered up to 20 seconds. With `std.signal`
(Suraes 0.7), at Ctrl-C and when a service manager says so:

```suraes
let server = app.bind("0.0.0.0:8080")?
scope {
    spawn {
        let _ = signal.wait()
        server.stop(grace=20.0)
    }
    app.serve(server)
}
// every request has its answer: close the database here
```

A unix socket path (`/run/app.sock`) is an address too, for a proxy in front. Settings:
`app.maxBody` (10 MB; `413` when more is read), `app.maxHead` (64 KB; `431`), `app.idleTimeout`
(60 s a connection may wait for its next request).

### HTTPS

```suraes
import pkg.web.secure
import std.tls

app.over = secure.tls(tls.identity(fs.readText("server.pem")?)?)
app.listen("0.0.0.0:443")
```

`server.pem` holds the certificates, the server's own first, and its P-256 key. On a local network, where
no authority vouches for a device, `tls.selfSigned("printer")` makes both, and clients compare
`identity.fingerprint()`. It speaks TLS 1.3 and needs suraes 0.7.

### Behind a proxy

`req.ip()` is the address of the connection, which a client cannot fake. Behind a
reverse proxy (Caddy, nginx, a load balancer) that is the proxy, so tell the app which
proxies to believe:

```suraes
app.trustedProxies = ["10.0.0.0/8"]          // or "loopback", "private", "::1", "fd00::/8"
app.get("/") { req -> ok(web.text("hello {req.ip()}")) }
```

For a request from a trusted proxy, `req.ip()` reads `X-Forwarded-For` from the right,
skipping your proxies, and returns the first address that is not one of them. Whatever a
client puts in the header itself sits to the left of what your proxies added, so it
cannot pass for the client's address. Requests that do not come from a trusted proxy keep
the connection's address, header or not. `web.request(…, remoteAddr="203.0.113.7:5000")`
sets the address in tests.

Each connection is served by a lightweight task (a pool of 256, and more when they are
busy), so a handler may block on a database or a file without holding up the others.
Requests that arrive together on a connection (pipelining) are answered together.

## What it does

- HTTP/1.1 and 1.0: keep-alive, pipelining, bodies with a length or in chunks,
  `Expect: 100-continue`, `HEAD`, `Date`; a request with both `Content-Length` and
  `Transfer-Encoding`, or with two `Content-Length` headers, is refused (no request
  smuggling); response headers with CR, LF or NUL are not sent (no response splitting).
- Routing with `:params` and `*rest`, `405` with `Allow`, automatic `OPTIONS`, mounted apps.
- Middleware; `logger`, `accessLog` (`std.log` events), `requestId`, `cors` and
  `compressed` (gzip, or your own encodings) built in.
- Bodies: text, JSON into any `Json` type, forms, multipart uploads; read on demand, in
  pieces or to a file, with a limit for each route.
- Cookies (read, and set with every attribute), redirects, files with entity tags and
  ranges, server-sent events.
- Tests without a socket: `app.handle(web.request("GET", "/notes?page=2"))` returns the
  response, through the middleware and the router.

Not in yet: HTTP/2, and TLS 1.2 and WebSockets over TLS (put the app behind a proxy such as Caddy or
nginx, or a load balancer). WebSocket is in
[websocket](../websocket/).

## Requirements

Suraes 0.6 or later on macOS and Linux; Suraes 0.7 on Windows.
