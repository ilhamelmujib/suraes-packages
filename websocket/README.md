# websocket

WebSocket (RFC 6455) for Suraes, written in Suraes: a client (`ws://` and `wss://`) and the
server side of a connection, on its own or behind the [web](../web) package.

- Pings answered, fragmented messages joined, text checked to be UTF-8, the close handshake.
- A peer that breaks the protocol gets the close code RFC 6455 names (1002, 1007, 1009).
- One task receives while others send: frames go out whole.
- `wss://` through `std.tls` (TLS 1.3 and 1.2): no OpenSSL.
- `websocket.live`: a connection that stays open for apps, with reconnects, a heartbeat and
  a queue for what is sent while it is down.

## Install

```sh
suraes add websocket            # or websocket@0.5.1
```

websocket 0.5 needs Suraes 0.7. With Suraes 0.6, use `websocket@0.4.0`; with Suraes 0.4 or 0.5, use `websocket@0.2.2`; with Suraes 0.3,
websocket 0.1.0:
`suraes add websocket --git https://github.com/ilhamelmujib/suraes-packages.git --tag websocket-v0.1.0 --dir websocket`.

## Client

```suraes
import pkg.websocket

fun main() -> Result[(), Error] {
    let ws = websocket.connect("wss://echo.example.com/", protocols=["chat"])?
    ws.send("hello")?
    while let some(m) = ws.receive()? {
        when m {
            .text(t) -> print(t)
            .binary(b) -> print("{b.count} bytes")
        }
    }
    print("closed: {ws.closeCode()} {ws.closeReason()}")
    ok(())
}
```

`receive()` returns `nil` once the peer has closed the connection. `receive(timeout=5.0)` gives
`err(.timeout)` when nothing came in time, and the connection stays open.

## Staying connected

An app wants one connection that is there whenever the network is. `websocket.live` connects,
and connects again after the connection fails or is lost: it waits `minDelay` after a failure,
twice that after the next, up to `maxDelay`, half of each wait random, so that many clients
do not come back together. What is sent while it is down waits in a queue (up to `maxQueued`
messages) and goes out once it is open again. After `heartbeat` seconds of silence it sends a
ping, and after twice that it drops the connection and connects again.

```suraes
import pkg.websocket

fun main() {
    let live = websocket.live("wss://chat.example.com/socket", headers=[("Authorization", "Bearer …")])
    let _ = live.send("hello")              // queued until it is open
    while let some(e) = live.events.receive() {
        when e {
            .connecting(n) -> print("connecting, attempt {n}")
            .opened -> {
                let _ = live.send("join #general")   // what each new connection needs
            }
            .message(.text(t)) -> print(t)
            .message(.binary(b)) -> print("{b.count} bytes")
            .waiting(n, s, why) -> print("attempt {n} in {s} s: {why}")
            .closed -> break
        }
    }
}
```

`live.status()` says where it is (`.connecting`, `.open`, `.waiting`, `.closed`). Call
`live.retryNow()` when the app comes to the front or the network comes back,
`live.setHeaders(…)` when a token changes (the next attempt uses it), and `live.close()` to stop
for good: the events end with `.closed`. `send` returns false once it is closed or when the
queue is full.

## Server, with web

```suraes
import pkg.web
import pkg.websocket

app.get("/chat") { req ->
    when websocket.handshake(req.method, { n -> req.header(n) }, protocols=["chat"]) {
        ok(h) -> ok(web.upgrade("websocket", h.headers) { up ->
            let ws = websocket.server(up.conn, rest=up.rest, subprotocol=h.subprotocol)
            while let ok(some(m)) = ws.receive() {
                let _ = ws.sendMessage(m)
            }
        })
        err(r) -> ok(web.text(r.message).status(r.status))
    }
}
```

`handshake` refuses a request that is not GET (405), has no `Upgrade: websocket` or
`Connection: Upgrade`, or a bad `Sec-WebSocket-Key` (400), or another version (426, with
`Sec-WebSocket-Version: 13`).

## Server, on its own

```suraes
let l = net.listen("127.0.0.1:9001")?
loop {
    let c = l.accept()?
    task.spawnDetached {
        if let ok(ws) = websocket.accept(c) {
            while let ok(some(m)) = ws.receive() {
                let _ = ws.sendMessage(m)
            }
        }
    }
}
```

A browser (or Node's `WebSocket`) that asks for subprotocols drops the connection when the
server chooses none of them: pass the ones you speak in `protocols=`.

## API

| | |
|---|---|
| `connect(url, headers, protocols, timeout, maxMessage, tlsInsecure, tlsRoots, tlsIdentity)` | a client connection |
| `handshake(method, header, protocols)` | the `101` headers for an upgrade request, or why it is refused |
| `server(conn, rest, subprotocol, maxMessage)` | the server side, after the `101` |
| `accept(conn, protocols, maxMessage, timeout)` | the handshake and the server side on a raw connection |
| `ws.receive(timeout)` | the next `Message` (`.text(String)` or `.binary([UInt8])`), `nil` once closed |
| `ws.send(text)`, `ws.sendBytes(data)`, `ws.sendMessage(m)` | send a message |
| `ws.ping(data)` | send a ping |
| `ws.close(code, reason, wait)` | the close handshake |
| `ws.sendClose(code, reason)` | only its first half, for a task that sends while another one receives |
| `ws.isOpen()`, `ws.closeCode()`, `ws.closeReason()`, `ws.subprotocol` | |
| `ws.lastHeard()`, `ws.abort()` | when the last frame came (`time.now()` seconds); drop the connection without a close frame |
| `live(url, headers, protocols, timeout, minDelay, maxDelay, heartbeat, maxQueued, tlsRoots, capacity)` | a connection that stays open (`Live`) |
| `live.events` | a `Channel[Event]`: `.connecting(attempt)`, `.opened`, `.message(m)`, `.waiting(attempt, seconds, reason)`, `.closed` |
| `live.send(text)`, `live.sendBytes(data)`, `live.sendMessage(m)`, `live.queued()` | send now or queue |
| `live.status()`, `live.retryNow()`, `live.setHeaders(h)`, `live.close()` | |

## In a browser

In a `wasm32-wasi` program run by a page (a `ui` app on the web, see `ui/web/README.md`) a connection is
the page's own `WebSocket`: the browser does the framing, the TLS and the pings. The calls are the same,
and what a browser cannot do fails with a message that says so, never silently differently:

| | in a browser |
|---|---|
| `connect(url, protocols, timeout)` | waits for the handshake (a refused handshake, no server, `ws://` from an `https://` page: an error with the browser's reason) |
| `connect(headers: ...)` | error: a browser cannot set headers on a handshake (put what they carry in the URL, a subprotocol or the first message) |
| `tlsInsecure`, `tlsRoots`, `tlsIdentity` | error: the browser checks certificates itself |
| `send`, `sendBytes`, `sendMessage` | go out at once (messages of a megabyte too); there is no back-pressure: `bufferedAmount` is not read |
| `ping` | error: a browser cannot send ping frames (it answers the server's pings itself) |
| `receive(timeout)` | text and binary messages; `receive(timeout=0.0)` looks without waiting |
| `close(code, reason)` | the codes a browser sends: 1000 and 3000 to 4999 (else an error); it does not wait for the server's close frame: `isOpen()` is false at once and the end comes through `receive` (`nil`, with `closeCode()` and `closeReason()`) |
| a connection lost (code 1006) | `receive` gives `err(.io)`; a close the server made gives `nil` and its code and reason |
| `maxMessage`, `lastHeard()`, `abort()` | `maxMessage` is not enforced; `lastHeard()` works; `abort()` closes with 1000 |
| `server`, `accept`, `handshake` | not available (they need a socket) |
| `live(...)` | works: it keeps the connection in a task of its own and connects again when it is lost. It sends no heartbeat pings (a page cannot) and does not take silence for a lost connection: the browser tells when it is lost |

A task that calls `receive` waits on the socket and gives way meanwhile, so the screen and the other tasks go
on (it needs a compiler with tasks in WebAssembly, Suraes main from 9d9f2588). A `ui` app can also read
from a timer, between frames (`ui.every(0.05) { … ws.receive(timeout=0.0) … }`), and connects with
`ui.Background { websocket.connect(url) }`. An HTTP request can be made while a socket is open.

## Limits

- No extensions yet (permessage-deflate is planned); a server that picks one is refused.
- A fragmented text message is checked for UTF-8 once it is whole, not frame by frame.
- `Live` notices a connection the server closed as soon as the close arrives with Suraes
  0.7 and later; with older compilers a close that comes together with the last message may
  be noticed only at the next heartbeat.
- `close()` waits for the peer's close frame itself: call it from the task that receives, or
  once that task has stopped.
