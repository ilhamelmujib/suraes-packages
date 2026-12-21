# Results

Best of the runs, each client in a process of its own, `Int` keys and values. 8 tasks are 8 threads in Go and Rust.

## Throughput (million operations a second)

| | suraes cache | otter v2 (Go) | quick_cache (Rust) | moka (Rust) |
|---|---:|---:|---:|---:|
| read, 1 task (M ops/s) | 81.4 | 57.2 | **184.5** | 17.9 |
| read, 8 tasks (M ops/s) | 84.8 | **213.4** | 65.5 | 6.2 |
| 75% read, 25% write, 8 tasks (M ops/s) | 65.2 | **74.6** | 57.1 | 6.8 |
| write with eviction, 1 task (M ops/s) | 45.1 | 9.2 | **70.0** | 3.2 |
| replay with 10,000 entries: get, set on a miss (M ops/s) | 31.8 | 14.0 | **57.7** | 5.5 |
| replay with 100,000 entries (M ops/s) | 44.0 | 19.0 | **65.8** | 7.3 |
| insert 1,000,000 entries (M ops/s) | 22.8 | 6.3 | **35.5** | 5.1 |

## Hit ratio (%, higher is better)

The replay of 4,000,000 Zipf (s = 0.99) keys over 1,000,000; on a miss the key is set.

| | suraes cache | otter v2 (Go) | quick_cache (Rust) | moka (Rust) |
|---|---:|---:|---:|---:|
| 10,000 entries | 64.89 | 62.86 | **64.90** | 63.97 |
| 100,000 entries | 79.01 | 78.07 | **79.04** | 78.85 |

## CPU time per operation (ns, lower is better) and memory

CPU is user+sys of the whole process (loading the keys included) over the operations; memory is its peak resident size.

| | suraes cache | otter v2 (Go) | quick_cache (Rust) | moka (Rust) |
|---|---:|---:|---:|---:|
| read1 | 13.0 | 25.5 | **5.5** | 56.5 |
| read8 | 41.9 | **41.2** | 120.6 | 1,274.1 |
| mixed8 | **46.0** | 115.5 | 136.0 | 1,134.2 |
| write1 | 25.0 | 242.5 | **12.5** | 320.0 |
| hits10k | 35.0 | 157.5 | **17.5** | 180.0 |
| hits100k | 27.5 | 117.5 | **15.0** | 137.5 |
| memory | 40.0 | 490.0 | **20.0** | 330.0 |
| peak memory, 1,000,000 entries (MB) | **58** | 138 | 61 | 247 |
| peak memory, replay with 100,000 (MB) | **63** | 129 | 80 | 91 |
| binary size (MB) | 0.3 | 4.6 | 0.6 | 0.6 |
