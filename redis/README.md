<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-redis-dark.svg?v=6">
  <img alt="Suraes + Redis" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-redis-light.svg?v=6" width="100%">
</picture>
</p>

<p align="center">
  <a href="CHANGELOG.md"><img alt="version 0.4.1" src="https://img.shields.io/badge/redis-v0.4.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="TLS" src="https://img.shields.io/badge/TLS-1.3%20%C2%B7%201.2-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

<h3 align="center">The fastest Redis client we have measured.</h3>

<p align="center">
  On Linux, 1.3–1.8× faster than the fastest client of C, Rust, Go, JavaScript and Python<br>
  in every one of seven workloads; ahead in all seven on macOS too. No C library, no OpenSSL.
</p>

<p align="center">
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#what-it-does">Features</a> ·
  <a href="#guides">Guides</a> ·
  <a href="bench/">Run the benchmarks</a>
</p>

## Benchmarks

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/bench-redis-dark.svg?v=5">
  <img alt="pkg.redis against the fastest other client in each workload, Linux" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/bench-redis-light.svg?v=5" width="100%">
</picture>
</p>

Seven workloads, the same in Suraes and in the fastest common client of C (hiredis),
Rust (redis-rs), Go (go-redis), JavaScript (ioredis) and Python (redis-py), each with one
connection and RESP2, each turning replies into the values a program uses (text, a
list, a map). Best of 5 runs, milliseconds, lower is better. [bench/](bench/) has the programs and how to run them.

Linux (Docker on an M-series Mac, 4 CPUs, Redis 7.0 in the same container):

| Workload | Suraes | C<br><sub>hiredis</sub> | Rust<br><sub>redis-rs</sub> | Go<br><sub>go-redis</sub> | JavaScript<br><sub>ioredis</sub> | Python<br><sub>redis-py</sub> |
|---|---:|---:|---:|---:|---:|---:|
| set: 20,000 `SET` of a 16-byte value, one round trip each | **269** | 459 | 457 | 638 | 605 | 750 |
| get: 20,000 `GET`, one round trip each | **271** | 454 | 458 | 630 | 602 | 723 |
| mget: 200 × `MGET` of 1,000 keys (32-byte values) | **22.7** | 29.1 | 42.1 | 32.1 | 38.1 | 76.2 |
| pipeline: 10 × 10,000 `INCR` in one round trip | **17.9** | 35.5 | 32.0 | 25.4 | 100.1 | 201.6 |
| big: 200 × `GET` of a 1 MB value, as bytes | **16.9** | 29.1 | 34.9 | 37.4 | 44.0 | 32.7 |
| hgetall: 2,000 × `HGETALL` of a 100-field hash, into a map | **43.4** | 79.7 | 120.4 | 84.1 | 124.1 | 108.9 |
| lrange: 1,000 × `LRANGE 0 -1` of a 1,000-value list | **51.8** | 85.9 | 153.3 | 76.0 | 107.0 | 74.6 |

<details>
<summary><b>macOS, and the versions</b></summary>

macOS (M-series, Redis 8.12 on the same machine):

| Workload | Suraes | C<br><sub>hiredis</sub> | Rust<br><sub>redis-rs</sub> | Go<br><sub>go-redis</sub> | JavaScript<br><sub>ioredis</sub> | Python<br><sub>redis-py</sub> |
|---|---:|---:|---:|---:|---:|---:|
| set: 20,000 `SET` of a 16-byte value, one round trip each | **869** | 1068 | 1076 | 1114 | 1141 | 1455 |
| get: 20,000 `GET`, one round trip each | **869** | 1077 | 1071 | 1112 | 1134 | 1416 |
| mget: 200 × `MGET` of 1,000 keys (32-byte values) | **40.7** | 42.6 | 47.7 | 42.6 | 51.2 | 102.1 |
| pipeline: 10 × 10,000 `INCR` in one round trip | **27.6** | 60.2 | 39.3 | 31.8 | 76.3 | 226.5 |
| big: 200 × `GET` of a 1 MB value, as bytes | **28.7** | 32.1 | 39.4 | 31.2 | 53.4 | 40.7 |
| hgetall: 2,000 × `HGETALL` of a 100-field hash, into a map | **127.0** | 129.6 | 150.6 | 131.2 | 176.5 | 189.9 |
| lrange: 1,000 × `LRANGE 0 -1` of a 1,000-value list | **91.8** | 108.2 | 137.6 | 99.3 | 135.6 | 115.5 |

On macOS a round trip on the loopback costs more, and the server's own time is most of
`hgetall`: there the clients are close. The versions: hiredis 1.5 (macOS) and 0.14
(Debian's, on Linux), redis-rs 0.27 (a sync connection), go-redis 9.24, ioredis 5.11 (no
auto-pipelining), redis-py 8.2 with hiredis 3.5.

</details>

### Why it is fast

- A command is written straight into one buffer, with no list of words, and sent with
  one write. A long pipeline goes out in pieces while it is still being written, so the
  server starts on it early.
- A reply is read in place: `get`, `lRange`, `hGetAll` and `mget` find each value in the
  buffer and put its text straight into the list or map they return, with no `Reply`
  and no extra copy. A large value (64 KB or more) is read straight into its own list.
- Waiting for a reply, the client first looks for it for a few microseconds before it
  sleeps: on a fast network the reply is often there before a sleep would end. A `Pool`
  does not spin, since its tasks share the processors.

## Install

```sh
suraes add redis               # or redis@0.4.1
```

redis 0.4 needs Suraes 0.6. With Suraes 0.4 or 0.5, use redis 0.3.3 (`suraes add redis@0.3.3`).

## Quick start

```suraes
import pkg.redis

fun main() -> Result[(), Error] {
    let db = redis.connectUrl("redis://127.0.0.1:6379/0")?
    db.set("greeting", "hello", seconds=60)?
    print(db.get("greeting")?)          // some("hello")
    print(db.incr("visits")?)           // 1, then 2, …
    let _ = db.zAdd("board", "ana", 42.0)?
    print(db.zRangeWithScores("board", reverse=true)?)   // [("ana", 42.0)]
    ok(())
}
```

A Redis client in Suraes. It speaks RESP2 over TCP, TLS (`std.tls`, TLS 1.3 and 1.2 written in
Suraes) or a unix socket, and needs no C library (no hiredis, no OpenSSL). It works with
Redis 2.6 and later, Valkey, KeyDB, Dragonfly, and other servers that speak RESP2;
`getDel`, `getEx`, `lMove`, `bLMove` and workers need Redis 6.2, streams Redis 5, and ACL users and `scan(ofType=)`
Redis 6. It is tested against Redis 7.0 and 8.

<table>
  <tr>
    <td width="33%" valign="top"><b>No C, no OpenSSL</b><br>RESP2 over TCP, unix sockets, and TLS 1.3 or 1.2 written in Suraes. One static binary.</td>
    <td width="33%" valign="top"><b>Pools for tasks</b><br><code>redis.pool</code> shares connections between tasks, with no lock.</td>
    <td width="33%" valign="top"><b>Pipelines and transactions</b><br>10,000 commands in one round trip; MULTI/EXEC with <code>watch</code>.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><b>Subscriptions that come back</b><br><code>redis.listener</code> subscribes again after a lost connection and tells you that messages may be missing.</td>
    <td width="33%" valign="top"><b>Workers over streams</b><br><code>redis.worker</code> shares a stream between processes; when one dies, another takes over its entries.</td>
    <td width="33%" valign="top"><b>Every command</b><br>Typed methods for strings, hashes, lists, sets and sorted sets; <code>command</code> for the rest.</td>
  </tr>
</table>

## What it does

| | |
|---|---|
| Connect | `redis.connect(addr, password=, username=, db=, timeout=, secure=, tlsRoots=, tlsInsecure=)`, or `redis.connectUrl("redis://user:pw@host:6379/0")`, `rediss://…` (TLS), `unix:///run/redis.sock?db=1`. `addr` may be a unix socket's path |
| Pool | `redis.pool(…, size=10)` or `redis.poolUrl(url, size=)`: connections shared by tasks; `p.with { db -> … }`, `get` `set` `del` `incr` `command` `pipelined` `transaction` `publish` `stats()` `close()` |
| Strings | `get` `getBytes` `set(key, value, seconds=, onlyNew=, onlyExisting=)` `setBytes` `mget` `mset` `msetNew` `append` `getDel` `getEx` `strLen` `getRange` `setRange` |
| Counters | `incr(key, by=)` `decr(key, by=)` `incrFloat` |
| Keys | `del` `unlink` `exists` `expire` `pExpire` `expireAt` `persist` `ttl` `pTtl` `keyType` `rename` `renameNew` `keys(pattern)` |
| Hashes | `hSet` `hSetAll` `hSetNew` `hGet` `hMGet` `hGetAll` `hDel` `hExists` `hKeys` `hVals` `hLen` `hIncr` `hIncrFloat` |
| Lists | `lPush` `rPush` `lPop` `rPop` `lRange` `lLen` `lIndex` `lSet` `lRem` `lTrim` `lInsert` `lMove` |
| Sets | `sAdd` `sRem` `sMembers` `sIsMember` `sCard` `sInter` `sUnion` `sDiff` `sPop` `sRandMember` `sMove` |
| Sorted sets | `zAdd` `zAddAll` `zRem` `zScore` `zIncr` `zCard` `zCount` `zRank` `zRange` `zRangeWithScores` `zRangeByScore` `zPopMin` `zPopMax` |
| Scans | `scan(cursor, pattern=, count=, ofType=)` `scanAll` `hScan` `sScan` `zScan` |
| Blocking pops | `bLPop(keys, seconds=)` `bRPop` `bLMove` |
| Pipelines | `pipelined { p -> p.incr("n") }`, `pipeline([["SET", "a", "1"], ["INCR", "n"]])`: many commands, one round trip |
| Transactions | `transaction { tx -> … }`: MULTI … EXEC in one round trip; `watch` `unwatch` |
| Publish/subscribe | `publish`; `subscribe` `pSubscribe` `unsubscribe` `pUnsubscribe`, `nextMessage(seconds=)` → `Message`; `redis.listener(url, channels=, patterns=)`: stays subscribed |
| Streams | `xAdd` `xLen` `xRange` `xRevRange` `xRead` `xDel` `xTrim`; groups: `xGroup` `xReadGroup` `xAck` `xPending` `xClaim`; `redis.worker(url, stream=, group=)` does the whole of it |
| Lua scripts | `eval` `evalSha` `scriptLoad`; `redis.script(source)` and `db.run(script, keys=, args=)` |
| Server | `ping` `dbSize` `flushDb` `info` `selectDb` `serverTime` |
| Anything else | `command(["PFADD", "visitors", "ana"])` → a `Reply` (`import pkg.redis.resp.{Reply}`); `commandBytes` for bytes |

## Guides

### Connecting

```suraes
let local = redis.connect()                                       // 127.0.0.1:6379
let app = redis.connectUrl(env.var("REDIS_URL") ?? "")            // redis://:secret@cache:6379/2
let cloud = redis.connectUrl("rediss://default:secret@example.cloud:6380")
let sock = redis.connect("/var/run/redis/redis.sock", db=1)
```

- A URL is `redis://[[user:]password@]host[:port][/db]` (a lone `password@` is the
  password, as in redis-cli), `rediss://…` for TLS, or `unix:///path?db=N`. `%xx`
  escapes are decoded. The query may give `db`, `password`, `username`, `tls_roots=ca.pem`
  and `skip_verify=true`; another parameter is an error, not ignored.
- TLS checks the server's certificate against the system's roots (or `tlsRoots`, a PEM
  file) and that it is for the host. `tlsInsecure=true` (`skip_verify=true`) skips both,
  for a test server: the traffic is still encrypted.
- `timeout` (10 s by default) bounds the connection and each reply, so a server that
  stops answering never blocks a program forever.

### Pool

A `Client` is one connection for one task at a time. Tasks that share connections use a
`Pool`:

```suraes
let cache = redis.poolUrl(env.var("REDIS_URL") ?? "redis://127.0.0.1:6379", size=8)?
scope {
    for id in ids {
        spawn {
            cache.incr("seen:{id}")
        }
    }
}
let top = cache.with { db -> db.zRange("scores", start=0, stop=9, reverse=true) }?
```

- `p.with { db -> … }` takes a connection that is not in use, runs the closure with it,
  and gives it back, also when the closure panics. When all `size` are in use it waits:
  without limit by default, or up to `waitTimeout` seconds, then `.pool`.
- The first connection is opened by `pool`/`poolUrl`, so a wrong address or password
  shows at once; the others when they are needed.
- A connection comes back as it was taken: a `watch` still in force is ended, and a
  connection left subscribed to channels is closed. `selectDb` stays with the
  connection: give the pool its `db` instead.
- A connection that broke, that the server closed while it was not in use, or that is
  older than `maxLifetime` (an hour by default) is replaced by a new one.
- `p.stats()`: connections open, in use, opened in all, and how often a caller waited.
  `p.close()` closes them; the pool also closes them when it is no longer used.

### Pipelines and transactions

```suraes
// 10,000 commands, one round trip: the replies in order
let replies = db.pipelined { p ->
    for i in 0..<10000 {
        p.incr("hits:{i % 10}")
    }
}?

// all or nothing, and no other client's command in between
let done = db.transaction { tx ->
    tx.incr("orders")
    tx.rPush("recent", "order:17")
}?
```

- `Commands`, the `p` and `tx` above, has `get` `set` `incr` `del` `expire` `hSet`
  `rPush`, and `command(words)` (or `begin` + `word`/`wordBytes`/`wordInt`) for any
  other. A long pipeline goes to the server while it is still being written.
- A command the server refuses gives a `Reply.error` in its place; the others still run.
- `transaction` returns `nil` when a key under `watch` changed before it ran, and then
  nothing ran: read again and retry.

```suraes
loop {
    db.watch(["stock"])?
    let left = ((db.get("stock")? ?? "0").parseInt()).unwrapOr(0)
    if left == 0 {
        db.unwatch()?
        break
    }
    let done = db.transaction { tx -> tx.set("stock", "{left - 1}") }?
    if done != nil {
        break
    }
}
```

### Publish/subscribe

```suraes
let sub = redis.connect()?
sub.subscribe(["news"])?
sub.pSubscribe(["alerts.*"])?
while let some(m) = sub.nextMessage(seconds=30.0)? {
    print("{m.channel}: {m.text() ?? "(bytes)"}")    // m.pattern: the pattern it matched
}
```

- `nextMessage(seconds=)` waits up to `seconds` (negative: without limit) and returns
  `nil` when nothing came. The payload is bytes; `text()` reads it as UTF-8.
- A subscribed client runs no other command (Redis's rule for RESP2): such a call
  returns `.unexpected` without being sent. It is a client again once it has
  unsubscribed from every channel and pattern. Publish with another client.

#### A subscription that comes back

A plain client's subscription ends with its connection. A listener makes both again:

```suraes
let news = redis.listener(url, channels=["prices"], patterns=["alerts.*"])?
let t = task.spawnDetached {
    news.run(missed={ reloadPrices() }) { m -> print(m.text() ?? "") }
}
// … at the end:
news.close()
t.join()
```

- The first subscription is made by `listener`, so a wrong address is an error there. Later ones
  are tried again after a tenth of a second at first, and up to five.
- **Redis keeps nothing for a subscriber that is away.** `missed` runs each time the subscription
  stands again, before the next message: read there what the messages would have told. If no message may be
  lost, use a stream.
- A connection that is quiet for 15 s is asked whether it is still there.
- What happens to the connection is told through `std.log`.

### Streams and workers

A stream keeps its entries until they are removed, and a group of workers shares them:

```suraes
let _ = db.xAdd("mails", ["to": "ana@example.com"], maxLen=100000)?

let mails = redis.worker(url, stream="mails", group="senders")?
let t = task.spawnDetached {
    mails.run { e ->
        if send(e.get("to") ?? "") { .done } else { .again(30.0) }
    }
}
// … at the end: finishes the entry at hand, gives back what was fetched ahead
mails.close()
t.join()
```

- **At least once.** Each entry goes to one worker of the group, in this program or another. If
  that worker dies, another takes its entry after `claimAfter` seconds (60). An entry can then be handled
  twice: make the handler such that this does no harm (`e.id` stays the same).
- A handler may take longer than `claimAfter`: the worker tells Redis meanwhile that it is at it.
- `.again(seconds)` tries the entry again later (at most `claimAfter` later), `.drop` refuses it.
  After `attempts` tries (5), also when each brought its worker down, it goes to the stream
  `mails:dead` (`dead=`) with its fields and `dead.id`, `dead.group`, `dead.attempts`.
- When Redis goes away, the worker connects again, and then tells it what was done meanwhile.
- Start `run` in several tasks to handle several entries at the same time.
- `remove=true` deletes an entry when it is done: for a stream with a single group. Without it, give `xAdd`
  a `maxLen`, but one that is larger than any backlog: Redis drops the oldest, done or not.
- An entry whose worker returned is safe only as far as Redis keeps its data: see `appendonly` in its
  configuration.

[examples/worker.sur](examples/worker.sur) is a worker to try this with. For jobs that belong to a
transaction in PostgreSQL there is [jobs](../jobs).

### Lua scripts

```suraes
let takeToken = redis.script("""
    local n = redis.call('GET', KEYS[1])
    redis.call('DEL', KEYS[1])
    return n
    """)
let token = db.run(takeToken, keys=["token:ana"])?
```

`run` sends only the script's SHA-1 (worked out once, in Suraes), and the whole script
only when the server does not have it yet (after a restart). `eval`, `evalSha` and
`scriptLoad` are there too.

### Scans and blocking pops

```suraes
// every session key, without holding the server up as KEYS does
let sessions = db.scanAll(pattern="session:*")?

// a worker that waits for jobs
while let some((_, job)) = db.bLPop(["jobs:high", "jobs:low"], seconds=5.0)? {
    print(job)
}
```

- `scan` gives one step (a cursor and some keys); `scanAll` walks to the end and gives
  each key once. `hScan`, `sScan` and `zScan` walk a hash, a set, and a sorted set.
- A blocking pop waits its own `seconds` (0: without limit) on top of the client's
  `timeout`, and returns `nil` when nothing came.

### Errors

Every call returns `Result[_, RedisError]`:

- `.connect`: the connection, the TLS handshake, the login, or `SELECT` failed.
- `.io`: the connection failed or timed out during a command.
- `.server(message)`: the server refused the command (`ERR …`, `WRONGTYPE …`, `NOSCRIPT …`).
- `.unexpected`: the reply has another shape than the command gives (a value that is
  not UTF-8: read it with `getBytes`), or the client is subscribed and cannot run it.
- `.pool`: the pool is closed, or no connection was free within `waitTimeout`.
- `.protocol`: the server sent bytes that are not RESP.

After a `.server` or `.unexpected` error the client is still usable. After an `.io` or
`.protocol` error the connection is closed, and later calls return `.io` saying so.

## Limits

Not yet:

- No Redis Cluster (keys spread over several servers) and no Sentinel: a client talks
  to one server, or to a proxy in front of a cluster.
- RESP2 only (no RESP3, so no client-side caching or push replies on the same
  connection as commands).
- No client certificates (`tls-auth-clients yes`). TLS 1.2 servers work with Suraes
  0.3.0 or later (TLS 1.3 is used when the server has it).
- Geo, HyperLogLog, bitmaps and JSON have no methods of their own: use
  `command(["GEOADD", …])`.

## Tests

```sh
suraes test                                  # the protocol; the live tests do nothing
REDIS_ADDR=127.0.0.1:6379 suraes test        # and against a server (keys `suraesTest:*`)
```

`REDIS_PASSWORD` if the server asks for one. `REDIS_UNIX`, the path of the server's unix
socket, tests `unix://` URLs; `REDIS_TLS_ADDR` (the server's `tls-port`) and
`REDIS_TLS_ROOTS` (the root that signed its certificate, made for `127.0.0.1`) test TLS.
The live tests use keys that start with `suraesTest:` and remove their own.

## Trademarks

This is an independent client for [Redis](https://redis.io/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Redis Ltd.. Redis is a registered trademark of Redis Ltd. Any rights therein are reserved to Redis Ltd.

## License

Apache 2.0.

<sub>Redis is a trademark of its owner (Redis Ltd.). This package is not made, endorsed or supported by them; the logo is shown only to say what the package talks to. The Suraes logo belongs to the Suraes project.</sub>
