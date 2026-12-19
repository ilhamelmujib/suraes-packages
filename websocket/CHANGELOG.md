# Changelog

## 0.2.2

- Works with suraes 0.6 too (`suraes = ">=0.4, <0.7"`). No change in the code.

## 0.2.1

- Works with suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.2.0

Needs suraes 0.4.

- `b64.encode` and `isKey` now run on `std.base64` (the hand-written codec is gone). Needs suraes 0.4. No behaviour difference.

## 0.1.0

- WebSocket (RFC 6455): a client, `websocket.connect("ws://…")` and `wss://` (TLS 1.3 and 1.2
  through `std.tls`), with subprotocols and extra request headers; the server side with
  `websocket.handshake` and `websocket.server` behind an HTTP server that hands over its
  connection (`web.upgrade`), or `websocket.accept` on a connection accepted by the program.
- `receive()` answers pings, joins fragments, checks text to be UTF-8 and does the close
  handshake; a peer that breaks the protocol gets the close code for it (1002, 1007, 1009).
- One task may receive while others send: frames go out whole, one at a time.
- Messages past `maxMessage` (16 MiB by default) close the connection with 1009.
