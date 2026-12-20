# Benchmarks

The same workloads in suraes and in two other native-protocol clients: **ch-go** 0.76.0
(`github.com/ClickHouse/ch-go`, the columnar Go client that clickhouse-go v2 is built on) and
**klickhouse** 0.17.0 (Rust, async on tokio). All three talk to the same ClickHouse server
(`CH_ADDR`, default `127.0.0.1:19000`; `CH_PASSWORD`). Each program takes the workload as its
argument and prints one line, `RESULT workload=… n=… secs=… check=…`; `run.py` runs each
workload in a process of its own and checks that the clients agree on `check`.
`/usr/bin/time -l` gives the memory and the CPU time.

| Workload | What it does |
|---|---|
| `ping` | 20,000 pings, one after another |
| `select1` | 10,000 `SELECT 1`, one after another |
| `par-select1` | (not in the README this time: too noisy on a shared machine) 16 tasks, each 1,000 `SELECT 1`, on a pool of 16 connections (klickhouse: 16 connections, one per task) |
| `scan-u64` | `SELECT number FROM system.numbers LIMIT 10000000`, summing the column block by block |
| `scan-mixed` | 1,000,000 rows of `UInt64`, `String`, `DateTime('UTC')`, `Nullable(Float64)`, `Array(String)`; each block summed (ids, times, the scores that are not null, the lengths of the strings and of the array elements) |
| `insert-u64` | 10 blocks of 1,000,000 `UInt64` in one `INSERT` into an `ENGINE = Null` table (the server parses the blocks and throws them away) |
| `insert-mixed` | 10 blocks of 100,000 rows of the `scan-mixed` columns, the same way |
| `…-lz4` | the same with LZ4 compression on the wire |

The blocks to insert are made before the clock starts. The scans read what each client offers
for the job: ch-go's typed columns (`proto.ColUInt64` and so on, reused from block to block),
klickhouse's blocks of `Value`s, and suraes's `Block` of `Column`s.

klickhouse 0.17.0 compresses every block (it does not build without its `compression`
feature), so it runs only the `-lz4` scans and inserts, and `select1` and `par-select1`, whose
answers are one tiny block. It has no ping.

## Running

```sh
(cd suraes && suraes build)                                   # build/chbench
(cd go && mkdir -p bin && go build -o bin/chbench .)          # ch-go
(cd rust && cargo build --release)                            # klickhouse
python3 run.py              # ROUNDS=3, ONLY=suraes,ch-go, WORKLOADS=scan-u64,select1
python3 report.py results.json
```

The server for the numbers in the README was `clickhouse/clickhouse-server` 26.12 in Docker
Desktop on the same machine:

```sh
docker run -d --name suraes-clickhouse -p 127.0.0.1:19000:9000 -p 127.0.0.1:18123:8123 \
    -e CLICKHOUSE_PASSWORD=suraes -e CLICKHOUSE_DEFAULT_ACCESS_MANAGEMENT=1 clickhouse/clickhouse-server:latest
```

`run.py` takes `BENCH_LOCK` (a directory made with `mkdir`; it waits while it exists) so that
benchmarks on one machine do not disturb each other. It runs the clients in turn within each
round, so a change in the machine's load falls on all of them. Memory is the peak resident size
of the whole process; CPU is user plus system time of the whole process, which includes making
the blocks to insert.

Through Docker Desktop on macOS a round trip to the server takes about 0.2 ms, and the server,
not the client, sets the pace of `ping`, `select1` and the uncompressed scans. The CPU time shows
the client's own cost better than the wall time there.
