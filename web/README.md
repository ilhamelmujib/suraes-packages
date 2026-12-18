<h1 align="center">web</h1>

<h3 align="center">A web framework in pure suraes.</h3>

<p align="center">
  Routes with parameters, middleware, JSON into your structs, forms and uploads, cookies,
  static files and server-sent events, on its own HTTP/1.1 server. No C libraries.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#guide">Guide</a> ·
  <a href="#what-it-does">Features</a> ·
  <a href="bench/">Benchmarks</a>
</p>

## Install

```sh
suraes add web --git https://github.com/ilhamelmujib/suraes-packages --tag web-v0.1.0
```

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
| `req.header("content-type")` | any case, or `nil` |
| `req.cookie("session")` | or `nil` |
| `req.text()` | the body as text |
| `req.json()` | the body decoded into the type asked for (`let n: Note = req.json()?`) |
| `req.form()` | the fields of an `application/x-www-form-urlencoded` body |
| `req.multipart()` | the parts of a `multipart/form-data` body: fields and files (`name`, `filename`, `contentType`, `data`) |
| `req.set(k, v)`, `req.get(k)` | values that middleware passes on to handlers |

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
app.use { req, next ->
    let some(token) = req.header("authorization") else {
        return ok(web.text("sign in first", status=401))
    }
    req.set("user", userOf(token))
    next.run(req)
}
```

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
gone away.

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

A unix socket path (`/run/app.sock`) is an address too, for a proxy in front. Settings:
`app.maxBody` (10 MB; `413` above it), `app.maxHead` (64 KB; `431`), `app.idleTimeout`
(60 s a connection may wait for its next request).

Each connection is served by a lightweight task (a pool of 256, and more when they are
busy), so a handler may block on a database or a file without holding up the others.
Requests that arrive together on a connection (pipelining) are answered together.

## What it does

- HTTP/1.1 and 1.0: keep-alive, pipelining, bodies with a length or in chunks,
  `Expect: 100-continue`, `HEAD`, `Date`; a request with both `Content-Length` and
  `Transfer-Encoding` is refused (no request smuggling); header values with line breaks
  are not sent (no response splitting).
- Routing with `:params` and `*rest`, `405` with `Allow`, automatic `OPTIONS`, mounted apps.
- Middleware; `logger` and `cors` built in.
- Bodies: text, JSON into any `Json` type, forms, multipart uploads.
- Cookies (read, and set with every attribute), redirects, files with entity tags and
  ranges, server-sent events.
- Tests without a socket: `app.handle(web.request("GET", "/notes?page=2"))` returns the
  response, through the middleware and the router.

Not in 0.1.0: TLS (put the app behind a proxy such as Caddy or nginx, or a load
balancer), HTTP/2, WebSocket (a `websocket` package is planned), compression.

## Requirements

suraes 0.3 or later; macOS, Linux.
