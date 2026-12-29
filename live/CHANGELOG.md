# Changelog

## Unreleased

- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.

## 0.1.1

- The bus over Redis listens with `redis.listener` (redis 0.4.0) in place of a loop of its own: it is back a tenth
  of a second after a lost connection, not after a second. `redisBus` returns an error
  when it cannot subscribe.

## 0.1.0

The first version.

- `hub()`: the sockets of a server by topic. `tell` sends to a topic, `end` closes its sockets
  after what waits for them, `join` and `leave` change what a socket hears, `counts` says how
  it goes, `stop` closes all before the server stops.
- What waits for one socket is bounded: one that does not keep up is closed and holds up nobody.
  Quiet sockets are pinged, and given up when they do not answer.
- `pkg.live.http`: `open` answers a request of `web` by opening its socket, and refuses pages of
  other sites.
- `pkg.live.shared`: the bus in Redis, so that `tell` reaches the sockets of every server. After
  a time without Redis the sockets are closed, spread over some seconds, so that apps read again.
- `Bus`: the protocol for a bus of your own.
