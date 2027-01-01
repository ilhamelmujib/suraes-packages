<h3 align="center">kafka — a Kafka client in pure Suraes</h3>

<p align="center">
  Produce with batching, compression and idempotence; consume alone or in a group; create and list topics.<br>
  On <code>std.net</code> and <code>std.tls</code>: no C library, no librdkafka.
</p>

## Install

```sh
suraes add kafka               # or kafka@0.3.2
```

Needs Suraes 0.7 and a broker of Kafka 2.1 or later (checked on 3.9).

## Quick start

```suraes
import pkg.kafka

fun main() -> Result[(), Error] {
    let c = kafka.connect("127.0.0.1:9092").mapErr({ e -> Error.msg(e.message()) })?
    let p = c.producer().mapErr({ e -> Error.msg(e.message()) })?
    let ack = p.sendText("greetings", "hello", key: "ana").mapErr({ e -> Error.msg(e.message()) })?
    print("partition {ack.partition}, offset {ack.offset}")
    p.close().mapErr({ e -> Error.msg(e.message()) })?

    let cfg = kafka.ConsumerConfig(group: "demo", topics: ["greetings"], autoOffsetReset: "earliest")
    let cons = c.consumer(cfg).mapErr({ e -> Error.msg(e.message()) })?
    for r in cons.poll(5.0).mapErr({ e -> Error.msg(e.message()) })? {
        print(r.keyText(), r.text())
    }
    cons.close()
    c.close()
    ok(())
}
```

More in [examples/](examples/): [produce.sur](examples/produce.sur), [group.sur](examples/group.sur),
[admin.sur](examples/admin.sur).

## What it does

| | |
|---|---|
| Cluster | several bootstrap addresses; metadata cache; leader moves, `NOT_LEADER`, lost connections and coordinator moves are retried after a refresh |
| Producer | batches per partition, `linger`, a sender task per broker with 5 requests in flight, `acks` 0/1/all, idempotence (producer id, sequences, in-order retries), keys hashed with the Java client's murmur2 (same partitions), sticky or round-robin without a key, headers, gzip / snappy / lz4 / zstd (through the [zstd](../zstd/) package; `zstdLevel` 1 to 12), `send` (waits) and `produce` (returns), `flush`, backpressure |
| Consumer | fetch task per broker, `assign`, `seek`, `position`, `pause`; groups with `range` or `roundRobin` assignor, heartbeats, static membership, auto and manual commit, `autoOffsetReset`; records point into the response until `value()` is called |
| Admin | create / delete / list / describe topics, brokers, offset at a time |
| Security | TLS (system roots or a PEM file), SASL PLAIN, SCRAM-SHA-256, SCRAM-SHA-512 |

**Not done** (they are errors or absent, never faked): transactions and exactly-once; cooperative-sticky
rebalancing (rebalances are eager); incremental fetch sessions; reading from follower
replicas; `read_committed` isolation (aborted records are returned; control records are
skipped); re-authentication when a broker sets a session lifetime (the connection is made
again); OAUTHBEARER and GSSAPI; ACL and config APIs; message formats older than v2 (Kafka
0.11). Without idempotence (`acks` 0 or 1), a retry with several requests in flight can
put records of one partition out of order, as in the Java client; set `maxInFlight=1` to keep the order.

Logging is `std.log` (`SURAES_LOG=debug`).

## Errors

Every call that can fail returns `Result[_, kafka.KafkaError]`, an enum you can match:

```
when e {
    .broker(code, what) -> print("the broker said", kafka.errName(code), what)   // kafka.ERR_… are the codes
    .timeout(_) -> print("too slow")
    .connect(_) -> print("cannot reach the cluster")
    else -> print(e.message())
}
```

The cases are `.connect`, `.io`, `.protocol`, `.broker(code, what)`, `.timeout`, `.closed`,
`.unsupported`, `.auth` and `.config` (all but `.broker` carry a text). Without a `when`:
`e.message()`, `e.isRetriable()`, `e.isTimeout()` and `e.isBroker(kafka.ERR_TOPIC_ALREADY_EXISTS)`.
A record header is a plain struct, `kafka.Header(key: "trace", value: id)`; `kafka.headerText(key, "text")`
is the shortcut for text values.

## Benchmarks

Eight workloads, the same in Suraes, **franz-go** 1.22 and **librdkafka** (confluent-kafka-go
2.16, so cgo), against one Kafka 3.9 broker in docker on the same machine (macOS, Apple silicon,
10 cores). Median of 5 runs, each in a process of its own; [bench/](bench/) has the programs and
settings.

| workload | Suraes | franz-go | librdkafka |
|---|---:|---:|---:|
| produce 2M × 16 B, acks=1 (records/s) | **7.07 M** | 6.79 M | 3.48 M |
| produce 2M × 16 B, acks=all, idempotent | **6.93 M** | 6.79 M | 3.45 M |
| produce 300k × 1 KiB, acks=1 | 597 k | **608 k** | 604 k |
| produce 300k × 1 KiB, acks=all, idempotent | 645 k | **679 k** | 562 k |
| consume 2M × 16 B | 11.2 M | **18.9 M** | 0.13 M ¹ |
| consume 300k × 1 KiB | 1.23 M | **1.47 M** | 0.41 M ¹ |
| end-to-end latency p50 / p99 (µs) | **183 / 246** | 208 / 281 | 193 / 400 |
| start-up: connect, metadata, close (ms) | 5 | **3** | 75 |

¹ confluent-kafka-go calls into C once per message; the number is the binding's, not librdkafka's.

Suraes is ahead on small produce (by 4 to 2 %, within the run-to-run spread of franz-go's
best rounds), on latency, and on memory (6 MB against 43 to 158 MB for produce). It ties on
1 KiB produce, where the broker and CRC-32C are the limit; **franz-go is faster at reading** (1.2 to
1.7 times), at CPU per record at 1 KiB (Suraes uses about 1.7 times as much), and at
start-up. The checksum is in Suraes code (about 1.3 GB/s; the others use the processor's
instruction). Details in [bench/RESULTS.md](bench/RESULTS.md).

## Tests

`suraes test` needs a broker (`KAFKA_ADDR`, default `127.0.0.1:19092`; without one the live tests pass
by doing nothing). TLS, SASL and a 3-broker cluster (leader moves while producing and consuming)
are tested when `KAFKA_TLS_ADDR`, `KAFKA_SASL_ADDR`, `KAFKA_SASL_TLS_ADDR` or `KAFKA_CLUSTER_ADDR` are
set; see the header of each file in [tests/](tests/).

## Trademarks

This is an independent client for [Apache Kafka](https://kafka.apache.org/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the Apache Software Foundation. Apache Kafka is either a registered trademark or a trademark of the Apache Software Foundation in the United States and/or other countries.
