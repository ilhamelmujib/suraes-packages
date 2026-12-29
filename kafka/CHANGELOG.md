# Changelog

## Unreleased

- **Fixed:** after an idempotent producer dropped a batch (one the broker found too large, for
  example), the next records of that partition could fail with `OUT_OF_ORDER_SEQUENCE_NUMBER`
  until their delivery timeout. The producer now takes a new producer id, as the Java client does.
- Reading small records takes less than half the time: the list of records gets its room once,
  and a record without headers costs no list.
- The checksums use the CRC instructions of the processor (with a compiler that has them: 0.7
  after 2026-12-29), which makes reading and writing 1 KiB records about twice as fast.
- A batch of 16 KiB or more is sent from where its records are, without copying them into the
  request first.
- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.

## 0.3.1

- Uses zstd 0.2.0. `zstdLevel` goes up to 12 (it was 4): smaller batches for more
  processor time.

## 0.3.0

Needs Suraes 0.7.

- **zstd.** `ProducerConfig(compression="zstd")` writes batches in Zstandard, at
  `zstdLevel` (1 to 4, 3 by default as in the Java client), and a consumer reads them,
  whoever wrote them. It uses the [zstd](../zstd/) package, which this package now depends
  on. Checked against Kafka 3.9: the broker takes the batches, and batches that the Java
  client wrote in zstd are read. A producer keeps four compressors and a consumer one
  reader, so no batch builds its tables again.
- `wire.putBatch` takes `packed=`, the records already compressed; `wire.decodeBatches`
  takes `unpacker=`.

## 0.2.0

Cleans up what the 0.1.0 package did to work around the 0.5 compiler. Needs Suraes 0.6.

### Breaking

- **`KafkaError` is an enum again.** It was a struct with `kind` and `code` because an enum
  behind a `typealias` could not be matched. With 0.6 it can, and an enum is the better API:
  the cases that carry a code or a text say so in their type, a `when` is checked for the
  cases you left out, and `.broker(code, what)` gives the code without a field that is 0 for
  every other kind. The cases are `.connect(text)`, `.io(text)`, `.protocol(text)`,
  `.broker(code, what)`, `.timeout(text)`, `.closed(text)`, `.unsupported(text)`, `.auth(text)`
  and `.config(text)`. `message()`, `isRetriable()`, `isTimeout()` and `isBroker(code)` stay.

  Migrating:

  | 0.1.0 | 0.2.0 |
  |---|---|
  | `e.kind == kafka.KIND_AUTH` | `when e { .auth(_) -> … else -> … }` |
  | `e.kind == kafka.KIND_TIMEOUT` | `e.isTimeout()` or `.timeout(_)` |
  | `e.kind == kafka.KIND_BROKER`, `e.code` | `when e { .broker(code, what) -> … }` |
  | `kafka.KIND_…` constants | removed (match the case) |
  | `kafka.KafkaError(kind=…, text=…)` | `kafka.KafkaError.config("…")` and so on |

- **`kafka.header(key, bytes)` is gone**: build the struct, `kafka.Header(key="trace", value=id)`
  (the alias constructs and matches now). `kafka.headerText(key, "text")` stays, it saves the
  `.bytes()`.
- Needs Suraes 0.6 (`suraes = ">=0.6, <0.7"`).

### Changed

- **No timer task in the client.** The task that woke every 2 ms to time out requests, polls and
  waits is gone; every deadline is now where the wait is, with `Channel.receive(timeout=)`:
  `call` (one request and its response), the producer's completion loop (the deadline counts
  from the send, not from the wait), the consumer's fetch, `poll` and `flush`. A request that
  runs out of time is forgotten by its connection (a late answer is dropped). The client costs
  one task less per process, and no wake-up when idle.
- The producer's timer task (the linger and the metadata refresh) stays, since a batch has to
  be sent when its linger ends with nobody waiting for it; but it waits on a channel that
  `close()` closes instead of sleeping, so closing a producer no longer waits for the
  next tick, and its refreshes are by the clock (0.4 s for partitions without a leader, 60 s
  for every topic) and not by counting ticks.
- A consumer's pauses (retry back-off, waiting for a rebalance) end at once on `close()`.
- `kafka.errName(code)` is public.
- The imports in `lib.sur` no longer rename the error type (`import errors.{KafkaError as KErr}`
  was a work-around for a type written as `m.T` when only `import m.*` existed).

## 0.1.0

The first release: a Kafka client in pure Suraes, on `std.net` and `std.tls`, with no C
library. Needs Suraes 0.5.

- **Protocol**: written from scratch at fixed API versions (Kafka 2.1 and later, checked on
  3.9): ApiVersions, Metadata, Produce, Fetch, ListOffsets, FindCoordinator, JoinGroup,
  SyncGroup, Heartbeat, LeaveGroup, OffsetCommit, OffsetFetch, InitProducerId, CreateTopics,
  DeleteTopics, SaslHandshake, SaslAuthenticate. Record batches v2 with headers, CRC-32C.
- **Cluster**: several bootstrap addresses, metadata cache, one connection per broker for
  requests and dedicated ones for each producer and consumer; leader moves, `NOT_LEADER`,
  lost connections and coordinator moves are retried after a metadata refresh.
- **Producer**: batches per partition, linger, a sender task per broker with up to 5
  requests on the way (large requests are built, checksum included, by several tasks at
  once and sent in order), acks 0, 1 and all, idempotence (producer id and sequence
  numbers, in-order retries), keyed partitioning with the Java client's murmur2, sticky
  or round-robin for records without a key, gzip, snappy and lz4, `send` (waits for the
  ack) and `produce` (returns at once), `flush`, backpressure on buffered bytes.
- **Consumer**: fetch with a task per broker, `assign` and `seek`, consumer groups with
  eager rebalances (`range` and `roundRobin` assignors, static membership), heartbeats,
  auto and manual commit, `committed`, `autoOffsetReset`, records that point into the
  response (no copy until `value()`).
- **Admin**: create, delete, list and describe topics, list brokers, offsets by time.
- **TLS and SASL**: TLS with the system's roots or a PEM file, SASL PLAIN, SCRAM-SHA-256
  and SCRAM-SHA-512.
- **Not done**: transactions and exactly-once, zstd, cooperative-sticky rebalancing,
  incremental fetch sessions, reading from follower replicas, read-committed isolation,
  re-authentication on a session lifetime, OAUTHBEARER and GSSAPI, ACLs and config APIs.
