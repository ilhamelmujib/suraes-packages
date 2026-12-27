# live

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.1" src="https://img.shields.io/badge/live-v0.1.1-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-nothing-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Live events for apps that keep a WebSocket open.** The server tells a topic, and every socket
that hears it gets the message, also those at your other servers when they share a
[Redis](../redis/).

```sh
suraes add live            # or live@0.1.1
```

Needs Suraes 0.7. The Redis part was checked with Redis 8.

## Quick start

```suraes
import pkg.live
import pkg.live.http
import pkg.web

let hub = live.hub()

app.get("/live") { req ->
    let some(who) = account(req) else { return ok(web.text("sign in", status: 401)) }
    ok(http.open(hub, req, topics: ["user:{who}"]))
}

// anywhere in the program
hub.tell("user:42", json.encode(event))
```

For several servers, only the hub changes:

```suraes
import pkg.live.shared

let hub = live.hub(bus: some(shared.redisBus("redis://10.0.0.5:6379", name: "shop")?))
```

A page needs nothing but the browser's `WebSocket`; an app written in Suraes has
[`websocket.live`](../websocket/), which connects again by itself.
[examples/server.sur](examples/server.sur) is a chat with its page.

## What it does

| | |
|---|---|
| `live.hub(bus: , how: )` | the sockets of this server, by topic |
| `hub.tell(topic, text)` | sends to every socket of the topic, at every server |
| `hub.end(topic, code: , reason: )` | closes them after what waits: for an account that signed out |
| `hub.join(member, topic)`, `hub.leave(member, topic)` | changes what one socket hears |
| `hub.hasLocal(topic)`, `hub.counts()` | who is here, and how it goes, at this server |
| `hub.stop(grace: )` | closes all sockets (code 1001); call it before the web server's `stop` |
| `http.open(hub, req, topics: , …)` | the answer that opens the socket (`import pkg.live.http`) |
| `member.send(message)` | to one socket alone, in the same order as what is told |
| `shared.redisBus(url, name: )` | the bus in Redis (`import pkg.live.shared`) |

`http.open` also takes `opened` (called once the socket is in its topics), `heard` (each message
the app sends), `mayStay` (asked at least at every `ping`: is the session still good?),
`protocols`, `origins`, and `most`, the largest message an app may send (64 KiB).

`Settings` for `how=`: `waiting` (256 messages for one socket), `ping` (after 30 quiet seconds),
`gone` (given up after 75), `spread` (5 seconds, see below).

### An app that was away reads again

Nothing is kept for an app that is not connected. The rule for the app is short: **whenever its
socket opens, it reads what it shows from the server, and from then on follows what it is
told.** The socket is in its topics before it opens, so nothing falls between the two.

The hub keeps its side by closing a socket whenever its app may have missed something:

- **One that does not keep up.** When more than `waiting` messages wait for it, it is dropped.
  Nobody else waits for it.
- **After Redis was away.** What the other servers told in that time is lost, so all sockets of
  this server are closed with 1001, spread over `spread` seconds so that the apps do not all
  come back at once.

### Who may listen

- **Check who asks before `http.open`.** Whoever gets that answer hears the topics.
- **Pages of other sites are refused** (403). A browser sends your cookies with a WebSocket that
  any site opens, so the `Origin` has to be the request's own host, or be in `origins`. A proxy
  that changes the `Host` field makes your own page look like another site: let it pass `Host`
  on, or name your origin.
- A session that ends elsewhere: `hub.end("user:42", code: 4001)` closes its sockets at every
  server, and `mayStay` catches what nobody told.

### With Redis

All servers with the same `name` listen to one channel, and each gets everything that is told
and passes on what its own sockets hear. That is simple and enough for a handful of servers; the
traffic of each grows with that of all.

While Redis is away, `tell` still reaches the sockets of its own server, logs a warning, and
returns `false`. When Redis hangs instead of refusing, each `tell` waits 2 seconds for it first,
and such a message can reach a socket twice. A hanging Redis is noticed after about 25 seconds.

## Checked

With real servers and sockets: topics, joining and leaving, the order of 200 messages at 20
sockets, a socket that reads nothing beside one that does, one that answers no ping, sessions
that end, the origin check, two servers over Redis, connections to Redis that are cut, and by
hand a Redis that freezes for half a minute.

```sh
suraes test                              # without a server
REDIS_ADDR=127.0.0.1:6379 suraes test    # with Redis
```

**Not done:** its speed and memory with many thousand sockets have not been measured; no
compression of messages; no server-sent events for clients without WebSocket; no list of who is
online across servers.
