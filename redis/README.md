# redis

```sh
suraes add redis --git https://github.com/ilhamelmujib/suraes-packages.git --tag redis-v0.1.0 --dir redis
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

A Redis client in suraes: RESP2 over `std.net`, no C library. Works with Redis 2.6 and
later, Valkey, KeyDB, Dragonfly, and other servers that speak RESP2.

## What it does

| | |
|---|---|
| Connect | `redis.connect(addr, password=, username=, db=, timeout=)` (AUTH, ACL users, SELECT) |
| Strings | `get` `getBytes` `set(key, value, seconds=, onlyNew=, onlyExisting=)` `setBytes` `mget` `mset` `append` |
| Keys | `del` `exists` `expire` `persist` `ttl` `keys(pattern)` |
| Counters | `incr(key, by=)` `decr(key, by=)` |
| Hashes | `hSet` `hGet` `hGetAll` `hDel` `hIncr` |
| Lists | `lPush` `rPush` `lPop` `rPop` `lRange` `lLen` |
| Sets | `sAdd` `sRem` `sMembers` `sIsMember` |
| Anything else | `command(["ZADD", "board", "10", "ana"])` → a `Reply` (`import pkg.redis.resp.{Reply}`) |
| Pipelines | `pipeline([["SET", "a", "1"], ["INCR", "n"]])`: many commands, one round trip |

- **Errors are values:** every call returns `Result[_, RedisError]`: `.connect`, `.io`
  (the connection failed or timed out), `.server` (the server's own `ERR …` or
  `WRONGTYPE …`), `.protocol`, `.unexpected`. A command the server refuses leaves the
  client usable; a failed connection is closed, and later calls say so.
- **Timeouts:** each call waits at most `timeout` seconds (10 by default), so a server
  that stops answering never blocks a program forever.
- **Text and bytes:** `get` returns text (UTF-8); a value that is not text is an error
  that says to use `getBytes`. `setBytes`, `commandBytes`, and `pipelineBytes` send any
  bytes.
- **One client per task:** a `Client` is one connection. Give each task its own
  (connections are cheap); a pool comes in a later version.

Not yet: pub/sub, a connection pool, RESP3, TLS, Cluster, and Sentinel.

## Tests

```sh
suraes test                                  # the protocol; the live tests do nothing
REDIS_ADDR=127.0.0.1:6379 suraes test        # and against a server (keys `suraesTest:*`)
```

License: Apache 2.0.
