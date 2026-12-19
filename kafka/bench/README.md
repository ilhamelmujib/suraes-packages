# Benchmarks

The same workloads with each client, against one Apache Kafka 3.9 broker (KRaft, one node, in
docker; default `127.0.0.1:19092`, `KAFKA_ADDR`). Each program takes the workload as its
argument, makes a topic of its own, prints one line, `RESULT workload=… n=… secs=…`
(and `p50_us`, `p99_us` for latency), and deletes the topic; `run.py` runs each workload in
a process of its own, `/usr/bin/time -l` gives memory and CPU time.

| Workload | What it does |
|---|---|
| `startup` | connect, one metadata call, close |
| `prod-small-a1` | 2,000,000 records of 16 bytes, 3 partitions, `acks=1`, then flush |
| `prod-small-all` | the same with `acks=all` and idempotence |
| `prod-1k-a1`, `prod-1k-all` | 300,000 records of 1,024 bytes the same way |
| `consume-small`, `consume-1k` | the topic is filled first (not timed); then one consumer reads all 3 partitions from the start, no group |
| `latency` | one record of 100 bytes at a time, one partition: from `produce` until the consumer has it (5,000 after 500 to warm up), `acks=1`, no linger |

Settings that are the same everywhere: batch size 128 KiB, linger 5 ms (0 for latency), at most
64 MiB buffered, no compression, 5 requests in flight per broker (franz-go allows only 1 with
idempotence, so it keeps its own limit for `*-all`), fetch up to 50 MiB and 1 MiB a partition.
Not the same: suraes checks the CRC of each batch it reads (as the Java client does);
franz-go does too, and librdkafka does not by default (`check.crcs`).

**librdkafka** is used through confluent-kafka-go. Its consumer hands each message to Go through
cgo, one call each, which is what limits `consume-*`: those numbers say little about librdkafka itself.

## Running

```sh
(cd suraes && suraes build)                                           # build/kafkabench
(cd go && mkdir -p bin && go build -o bin/kafkabench .)               # franz-go
(cd librdkafka && mkdir -p bin && go build -o bin/kafkabenchrd .)     # librdkafka, needs cgo
python3 run.py                       # ROUNDS=3, ONLY=suraes,franz-go, WORKLOADS=latency,startup
python3 report.py results.json       # the tables of RESULTS.md
```

`run.py` takes `BENCH_LOCK` (a directory made with `mkdir`; it waits while it exists) so that
benchmarks on one machine do not disturb each other. In each round the clients take turns.
The CPU column is user + system time of the whole process, which includes starting it and, for
the consume workloads, filling the topic; the broker's CPU is not in it.
