# pretend

A pretend HTTP server for tests. It answers as your test says, also slowly, wrongly or not at all, and remembers what it
was asked. Like WireMock and MSW.

```sh
suraes add pretend              # writes pretend = "0.1" in suraes.toml
```

```suraes
import pkg.pretend

@test
fun aLostAnswerIsAskedForAgain() = pretend.server { s ->
    s.on("GET /orders/:id") { a -> pretend.json(Order(id: a.param("id"))) }
    s.next("GET /orders/7", pretend.hangUp())            // the first time, no answer

    let shop = Shop(url: s.url)                          // your program, with this address
    assertEq(shop.order("7").unwrap().id, "7")
    assertEq(s.asked("GET /orders/7").count, 2)
}
```

It is a real server on a free port of `127.0.0.1`, so your program runs as it is, whatever it uses to ask. It stops when
the closure returns, also when an answer is still on its way.

## What it answers

- `s.on(what) { a -> … }` answers every request for `what`: a method and a path, where `:id` is any part, `/files/*` is
  all below it, and `*` as the method is any. The last one told counts.
- `s.next(what, reply, times: 2)` comes first, for that many requests.
- In the closure, `a` is the request: `param`, `value` (of the query), `header`, `text()`, `json()`, `body`.

| Reply | |
|---|---|
| `pretend.json(value)`, `rawJson`, `text`, `bytes`, `status(404)` | each but `status` takes `status:` too |
| `pretend.events(["a", "b"], pause: 0.1)` | server-sent events |
| `pretend.hangUp()` | closes the connection without a word |
| `.header("Retry-After", "1")` | |
| `.after(2.0)` | slow to begin |
| `.inPieces(5, pause: 0.01)` | 5 bytes at a time |
| `.cutAfter(100)` | breaks off after 100 bytes of the body |

## What it was asked

`s.asked("POST /orders")` gives the requests in order, and `s.asked()` all of them. `s.unknown()` names those that
nothing was told about; they got a 404 that says so. `s.forget()` starts over.

## Answers of the real server

```suraes
pretend.tape("tests/weather.json", of: "https://api.example.com", hide: ["key"]) { s ->
    let w = Weather(url: s.url)
    assertEq(w.today("Bandung").unwrap().sky, "rain")
}
```

The first run asks the real server and writes the file; commit it. From then on the answers come from the file, without
a network. `PRETEND_RECORD=1` asks the real server again. In CI the file has to be there.

An answer is given once, to the same method, path, query and body; anything else gets a 501 that says what is missing.
**No header of a request is written down**, and no cookie, so a key in `Authorization` stays out of the file. `hide`
leaves out values of the query. Bodies are written as they are: look at the file before you commit it.

## What it does not do

- Only `http://` on this computer: no TLS, no HTTP/2, no WebSocket. The address has to be a setting of your program.
- A tape keeps what was answered, but not how fast or in what pieces.
- Suraes has no packages for tests only yet, so `pretend` stands under `[dependencies]`. It needs no other package.

[examples/shop.sur](examples/shop.sur) shows it in 30 lines. The tests of [uptime](../examples/uptime) use it.
