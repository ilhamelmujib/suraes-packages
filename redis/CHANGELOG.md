# Changelog

## Unreleased

- A login in a URL may have letters outside ASCII as they are: `ü` in the name or the password made the password wrong.
- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.

## 0.4.0

Needs Suraes 0.6.

- **`redis.listener(url, channels=, patterns=)`**: a subscription that is made again when the connection is
  lost, and says so (`missed`), as messages published meanwhile are gone.
- **Streams**: `xAdd`, `xLen`, `xRange`, `xRevRange`, `xRead`, `xDel`, `xTrim`, and for groups `xGroup`,
  `xReadGroup`, `xAck`, `xPending`, `xClaim`.
- **`redis.worker(url, stream=, group=)`**: works off a stream together with other processes. Entries
  of a worker that died go to another, a slow handler keeps its entry, failed ones are tried again and end
  in a stream of dead entries, and a lost connection is made again. Needs Redis 6.2.
  Tried with three processes, one killed and Redis restarted while they worked: no entry was lost.

## 0.3.3

- Runs on Suraes 0.7 too.
- The fields and methods of `Message` that programs use are marked
  `public`. Suraes now refuses the use of a private one from another package, so programs
  need this version with the next Suraes. No change in behaviour.

## 0.3.2

- Works with Suraes 0.6 too (`suraes = ">=0.4, <0.7"`). No change in the code.

## 0.3.1

- Works with Suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.3.0

Needs Suraes 0.4.

- The URL's `%xx` decoding is `std.url`'s now, not a copy. Needs Suraes 0.4. No behaviour change.

## 0.2.1

- **TLS 1.2 servers**: with Suraes 0.3.0, whose `std.tls` speaks TLS 1.2 as well as 1.3,
  `secure=true` and `rediss://` reach a Redis built with OpenSSL that offers only TLS
  1.2 (`tls-protocols "TLSv1.2"`). Tested against Redis 8.12 limited to TLS 1.2.
- The example of `watch` in the API documentation is corrected.
- The README: a banner, the benchmarks first, and the same languages as every other
  benchmark of Suraes (C, Rust, Go, JavaScript, Python).

## 0.2.0

- **Faster than every other client measured** (hiredis, go-redis, redis-rs, ioredis,
  redis-py with hiredis) on all seven workloads of `bench/`, on Linux and macOS: replies
  are parsed in place with values going straight into their list or map, a reply is
  awaited with a short spin before sleeping, a long pipeline is sent while it is still
  being written, and a large value is read straight into its own list.
- **TLS** (`secure=true`, `rediss://`; certificates checked against the system's roots or
  `tlsRoots`, `tlsInsecure` for test servers), with `std.tls`.
- **`connectUrl`**: `redis://[[user:]password@]host[:port][/db]`, `rediss://…`,
  `unix:///path?db=N`; `db`, `password`, `username`, `tls_roots`, `skip_verify` in the
  query.
- **`Pool`** (`pool`, `poolUrl`): connections shared by tasks with `p.with { db -> … }`,
  opened as needed, replaced when broken or old; a WATCH left in force is ended, and a
  connection left subscribed is closed.
- **Transactions**: `transaction { tx -> … }` (MULTI … EXEC in one round trip), `watch`,
  `unwatch`.
- **Publish/subscribe**: `publish`, `subscribe`, `pSubscribe`, `unsubscribe`,
  `pUnsubscribe`, `nextMessage(seconds=)` → `Message`. A subscribed client refuses other
  commands without sending them.
- **Lua scripts**: `eval`, `evalSha`, `scriptLoad`, and `script(source)` with `run`, which
  sends the digest and the source only when the server lacks it.
- **Sorted sets**: `zAdd zAddAll zRem zScore zIncr zCard zCount zRank zRange
  zRangeWithScores zRangeByScore zPopMin zPopMax`.
- **Scans**: `scan` (`pattern`, `count`, `ofType`), `scanAll`, `hScan`, `sScan`, `zScan`.
- **Blocking pops**: `bLPop`, `bRPop`, `bLMove` (they wait their own time on top of the
  client's timeout).
- **More commands**: `getDel getEx incrFloat strLen getRange setRange msetNew`, `unlink
  pExpire expireAt pTtl keyType rename renameNew`, `hSetAll hSetNew hMGet hExists hKeys
  hVals hLen hIncrFloat`, `lIndex lSet lRem lTrim lInsert lMove`, `sCard sInter sUnion
  sDiff sPop sRandMember sMove`, `dbSize flushDb info selectDb serverTime`; `Commands`
  (for `pipelined` and `transaction`) writes commands without making lists of words.
- `RedisError.pool`. `connect` closes the connection when the login fails.
- Needs a Suraes with `std.tls`, `net.textOr`, `String.byteCount` and
  `Map.reserveCapacity` (0.3).

## 0.1.0

- First version: `connect` (AUTH, ACL user, SELECT, timeout); strings, keys, counters,
  hashes, lists, and sets; any command with `command`; pipelines; `RedisError`.
- Needs Suraes 0.3 (`Conn.setTimeout` in `std.net`).
