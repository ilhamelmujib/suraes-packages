# Benchmarks

The same workloads with each cache, `Int` keys and values, on one machine. `gen.py` writes
the keys every client reads (`data/`, Zipf-distributed with s = 0.99, the skew of YCSB).
`run.py` runs every (client, workload) as a process of its own under `/usr/bin/time -l`,
takes the best of several runs, and writes `results.json` and `RESULTS.md`.

| Workload | What it does |
|---|---|
| read1 | a cache of 100,000 entries, full; 20,000,000 gets of Zipf keys over those 100,000, one task |
| read8 | the same from 8 tasks (threads in Go and Rust), 10,000,000 gets each |
| mixed8 | 8 tasks, 5,000,000 operations each: every fourth a set, the others gets |
| write1 | 4,000,000 sets of Zipf keys over 1,000,000 into a cache of 100,000: most of them evict |
| hits10k | the 4,000,000 keys replayed through a cache of 10,000: get, and set on a miss; the hit ratio and the time |
| hits100k | the same with 100,000 entries |
| memory | 1,000,000 sets of new keys into a cache of 1,000,000: the time and the peak memory |

Each program sums what it read, and `RESULTS.md` keeps the hits, so a cache that returned
wrong values or kept fewer entries shows.

The clients, each with its defaults and only a size limit:

- **otter v2** (Go, github.com/maypok86/otter, 2.4.0): `MaximumSize`. A W-TinyLFU policy
  like Java's Caffeine, with lock-free reads.
- **quick_cache** (Rust, 0.6.24): `sync::Cache::new(n)`. A CLOCK-Pro variant over shards,
  each behind a read-write lock. This package copies its policy.
- **moka** (Rust, 0.12.16, `sync`): `Cache::new(n)`. Caffeine's design.
- **suraes cache**: `cache.create[Int, Int](capacity=n)`: 64 shards, stats off.

## Running

```sh
(cd suraes && suraes build)                    # this package
(cd go && go build -o gobench .)               # otter
(cd rust && cargo build --release)             # quick_cache and moka
python3 run.py [--runs 3] [client] [workload]
```
