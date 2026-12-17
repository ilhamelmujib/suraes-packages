# redis

```sh
suraes add redis --git https://github.com/ilhamelmujib/suraes-packages.git --tag redis-v0.2.0 --dir redis
```

```suraes
import pkg.redis

fun main() -> Result[(), Error] {
    let db = redis.connect("127.0.0.1:6379")?
    db.set("greeting", "hello", seconds=60)?
    print(db.get("greeting")?)          // some("hello")
    print(db.incr("visits")?)           // 1, then 2, …
    ok(())
}
```

A Redis client in suraes: RESP2 over TCP, TLS or a unix socket, with no C library (TLS
is `std.tls`, also in suraes). Works with Redis 2.6 and later, Valkey, KeyDB, Dragonfly,
and other servers that speak RESP2; the commands marked 6.2 need that version.

## What it does

| | |
|---|---|
| Connect | `redis.connect(addr, password=, username=, db=, timeout=, secure=, tlsRoots=, tlsInsecure=)`; `redis.connectUrl("redis://user:pw@host:6379/0")`, `rediss://…` (TLS), `unix:///run/redis.sock?db=1` |
| Pool | `redis.pool(addr, size=10, …)` / `redis.poolUrl(url, size=)`: `p.with { db -> … }` shares connections between tasks; `get set del incr command pipelined transaction publish stats close` |
| Strings | `get` `getBytes` `set(key, value, seconds=, onlyNew=, onlyExisting=)` `setBytes` `mget` `mset` `msetNew` `append` `getDel` `getEx` `incrFloat` `strLen` `getRange` `setRange` |
| Keys | `del` `unlink` `exists` `expire` `pExpire` `expireAt` `persist` `ttl` `pTtl` `keyType` `rename` `renameNew` `keys(pattern)` `scan` `scanAll` |
| Counters | `incr(key, by=)` `decr(key, by=)` `incrFloat` |
| Hashes | `hSet` `hSetAll` `hSetNew` `hGet` `hMGet` `hGetAll` `hDel` `hExists` `hKeys` `hVals` `hLen` `hIncr` `hIncrFloat` `hScan` |
| Lists | `lPush` `rPush` `lPop` `rPop` `lRange` `lLen` `lIndex` `lSet` `lRem` `lTrim` `lInsert` `lMove`; blocking `bLPop` `bRPop` `bLMove` |
| Sets | `sAdd` `sRem` `sMembers` `sIsMember` `sCard` `sInter` `sUnion` `sDiff` `sPop` `sRandMember` `sMove` `sScan` |
| Sorted sets | `zAdd` `zAddAll` `zRem` `zScore` `zIncr` `zCard` `zCount` `zRank` `zRange` `zRangeWithScores` `zRangeByScore` `zPopMin` `zPopMax` `zScan` |
| Transactions | `transaction { tx -> tx.incr("n"); tx.set("k", "v") }`: MULTI … EXEC in one round trip; `watch` `unwatch` (a changed key gives `nil`) |
| Publish/subscribe | `publish`; `subscribe` `pSubscribe` `unsubscribe` `pUnsubscribe`, then `nextMessage(seconds=)` → `Message` (`channel pattern payload text()`) |
| Lua scripts | `eval` `evalSha` `scriptLoad`; `redis.script(source)` + `db.run(script, keys=, args=)`: by digest, the source only when the server lacks it |
| Server | `ping` `dbSize` `flushDb` `info` `selectDb` `serverTime` |
| Anything else | `command(["XADD", "s", "*", "f", "v"])` → a `Reply` (`import pkg.redis.resp.{Reply}`) |
| Pipelines | `pipelined { p -> for … { p.incr("n") } }`, `pipeline([[…], …])`: many commands, one round trip |

```suraes
// a queue between tasks, and a cache shared by them
let cache = redis.poolUrl(env.var("REDIS_URL") ?? "redis://127.0.0.1:6379", size=8)?
scope {
    for i in 0..<8 {
        spawn {
            cache.with { db -> db.rPush("jobs", ["job {i}"]) }
        }
    }
}
let worker = redis.connect()?
while let some((_, job)) = worker.bLPop(["jobs"], seconds=1.0)? {
    print(job)
}
```

- **Errors are values:** every call returns `Result[_, RedisError]`: `.connect`, `.io`
  (the connection failed or timed out), `.server` (the server's own `ERR …` or
  `WRONGTYPE …`), `.protocol`, `.unexpected`, `.pool`. A command the server refuses
  leaves the client usable; a failed connection is closed, and later calls say so.
- **Timeouts:** each call waits at most `timeout` seconds (10 by default), so a server
  that stops answering never blocks a program forever. Blocking pops wait their own
  `seconds` on top (0: without limit).
- **Text and bytes:** `get` returns text (UTF-8); a value that is not text is an error
  that says to use `getBytes`. `setBytes`, `commandBytes`, and `pipelineBytes` send any
  bytes; a message's `payload` is bytes.
- **TLS:** `secure=true` (or `rediss://`) checks the server's certificate against the
  system's roots, or `tlsRoots` (a PEM file), and its name; `tlsInsecure=true` skips the
  check (a test server).
- **One client per task:** a `Client` is one connection; tasks share a `Pool`. A
  subscribed client runs no other command until it unsubscribes from all: give
  subscriptions a client of their own.

Not supported: Cluster (keys over several servers), Sentinel, RESP3, client-side
caching, and streams' own methods (use `command(["XADD", …])`).

## Speed

The same seven workloads in six clients, best of 5 runs, milliseconds (lower is better).
[bench/](bench/) has the programs and how to run them.

Linux (Docker on an M-series Mac, 4 CPUs, Redis 7.0 in the same container):

| | suraes | hiredis (C) | go-redis | redis-rs | ioredis (Node) | redis-py + hiredis |
|---|---:|---:|---:|---:|---:|---:|
| set (20,000) | **269** | 459 | 638 | 457 | 605 | 750 |
| get (20,000) | **271** | 454 | 630 | 458 | 602 | 723 |
| mget (200 × 1,000) | **22.7** | 29.1 | 32.1 | 42.1 | 38.1 | 76.2 |
| pipeline (10 × 10,000) | **17.9** | 35.5 | 25.4 | 32.0 | 100.1 | 201.6 |
| big (200 × 1 MB) | **16.9** | 29.1 | 37.4 | 34.9 | 44.0 | 32.7 |
| hgetall (2,000 × 100 fields) | **43.4** | 79.7 | 84.1 | 120.4 | 124.1 | 108.9 |
| lrange (1,000 × 1,000) | **51.8** | 85.9 | 76.0 | 153.3 | 107.0 | 74.6 |

macOS (M-series, Redis 8.12 on the same machine):

| | suraes | hiredis (C) | go-redis | redis-rs | ioredis (Node) | redis-py + hiredis |
|---|---:|---:|---:|---:|---:|---:|
| set | **869** | 1068 | 1114 | 1076 | 1141 | 1455 |
| get | **869** | 1077 | 1112 | 1071 | 1134 | 1416 |
| mget | **40.7** | 42.6 | 42.6 | 47.7 | 51.2 | 102.1 |
| pipeline | **27.6** | 60.2 | 31.8 | 39.3 | 76.3 | 226.5 |
| big | **28.7** | 32.1 | 31.2 | 39.4 | 53.4 | 40.7 |
| hgetall | **127.0** | 129.6 | 131.2 | 150.6 | 176.5 | 189.9 |
| lrange | **91.8** | 108.2 | 99.3 | 137.6 | 135.6 | 115.5 |

Where the time goes: one round trip each (set, get) is mostly the wait for the server,
which suraes spends spinning briefly instead of sleeping; a long pipeline is sent while
it is still being written; replies are parsed in place, values going straight into
their list or map; a large value is read straight into its own list.

## Tests

```sh
suraes test                                  # the protocol; the live tests do nothing
REDIS_ADDR=127.0.0.1:6379 suraes test        # and against a server (keys `suraesTest:*`)
# also a unix socket and a TLS port (redis-server --unixsocket … --tls-port …)
REDIS_UNIX=/tmp/redis.sock REDIS_TLS_ADDR=127.0.0.1:6380 REDIS_TLS_ROOTS=ca.pem REDIS_ADDR=… suraes test
```

License: Apache 2.0.
