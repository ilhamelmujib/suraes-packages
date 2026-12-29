# Changelog

## Unreleased

- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.

## 0.5.0

Needs Suraes 0.7 (`suraes = ">=0.7, <0.8"`); with Suraes 0.6, stay on 0.4.0.

- `connect(tlsIdentity:)`: the client's certificate and key, for a server that asks for one. `tls.identity(pem)` reads them.
- Fixed: when sending failed because the peer had gone, what it had sent before was lost, its last message and the reason for
  closing among it. `receive` now gives that first, and then the end. Windows itself throws it away when the
  peer resets the connection, so there it can still be lost.

## 0.4.0

0.3.0 was never tagged: this release brings what is written there too. Needs Suraes 0.6 (`suraes = ">=0.6, <0.8"`).

- `WebSocket.sendClose(code, reason)`: sends the close frame and returns, for a task that sends
  while another one receives.
- Fixed: `receive(timeout: t)` gives up after `t` seconds in all. Every ping, pong and piece of a long
  message started the wait again, so with a peer that pings often it never timed out.
- **In a browser** (a `wasm32-wasi` program run by a page, such as a `ui` app on the web): `connect` opens
  the page's own `WebSocket`; `send`, `sendBytes`, `receive` (also `receive(timeout=0.0)` to look without
  waiting), `close`, `isOpen`, `closeCode`, `closeReason` and `subprotocol` work with the API they have.
  What a browser cannot do fails with a clear error: handshake `headers` (and so `Live.setHeaders`),
  `tlsInsecure` and `tlsRoots`, `ping`, and close codes other than 1000 and 3000 to 4999. `close` does not
  wait for the server's close frame (`wait` is ignored): the answer comes through `receive`.
  `maxMessage` is not enforced. `receive` with a time limit waits on the socket and gives way to the
  program's other tasks meanwhile, and `live()` keeps its connection in a task of its own, as elsewhere
  (a compiler with tasks in WebAssembly, Suraes main from 9d9f2588); in a page it sends no heartbeat
  pings and does not take silence for a lost connection. See the README.
- `WebSocket.conn` is optional inside the package (a socket of the page has none); the native code is as
  it was.

## 0.3.0

Works with Suraes 0.4 to 0.7 (`suraes = ">=0.4, <0.8"`).

- `websocket.live(url, …)`: a connection that stays open, for apps. It connects again after a
  failure or a lost connection, waiting longer after each failure (from `minDelay`, doubling up
  to `maxDelay`, half of each wait random); `retryNow()` cuts the wait short. Messages sent while
  it is down wait in a queue (`maxQueued`) and go out once it is open again, before `.opened`.
  A heartbeat pings after `heartbeat` seconds of silence and drops the connection after twice
  that. Events (`.connecting`, `.opened`, `.message`, `.waiting`, `.closed`) come on
  `live.events`; `setHeaders` changes the headers of the next attempt.
- `ws.lastHeard()` (when the last frame came) and `ws.abort()` (drop the connection at once).
- Checked: the package tests (reconnect with queue, backoff and `retryNow`, a server that stops
  answering), `wss://` against two public echo servers on macOS and on the iOS simulator
  (with the roots Suraes bundles there), and `Live` over `wss://` on both.
- Not checked: Android (emulator or phone), an iPhone, and a network that changes under a
  running connection (Wi-Fi to cellular).
- With Suraes before 0.7, a server close that arrives together with the last message may be
  noticed only at the next heartbeat (a runtime fix in Suraes 0.7).

## 0.2.2

- Works with Suraes 0.6 too (`suraes = ">=0.4, <0.7"`). No change in the code.

## 0.2.1

- Works with Suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.2.0

Needs Suraes 0.4.

- `b64.encode` and `isKey` now run on `std.base64` (the hand-written codec is gone). Needs Suraes 0.4. No behaviour difference.

## 0.1.0

- WebSocket (RFC 6455): a client, `websocket.connect("ws://…")` and `wss://` (TLS 1.3 and 1.2
  through `std.tls`), with subprotocols and extra request headers; the server side with
  `websocket.handshake` and `websocket.server` behind an HTTP server that hands over its
  connection (`web.upgrade`), or `websocket.accept` on a connection accepted by the program.
- `receive()` answers pings, joins fragments, checks text to be UTF-8 and does the close
  handshake; a peer that breaks the protocol gets the close code for it (1002, 1007, 1009).
- One task may receive while others send: frames go out whole, one at a time.
- Messages past `maxMessage` (16 MiB by default) close the connection with 1009.
