# Changelog

## 0.1.0

The first release: a Kafka client in pure suraes, on `std.net` and `std.tls`, with no C
library. Needs suraes 0.5.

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
