# Results

Best of the runs, each client in a process of its own, `Int` keys and values. 8 tasks are 8 threads in Go and Rust.

## Throughput (million operations a second)

| | suraes cache | otter v2 (Go) | quick_cache (Rust) | moka (Rust) |
|---|---:|---:|---:|---:|
| read, 1 task (M ops/s) | 64.2 | 54.0 | **174.0** | 15.0 |
| read, 8 tasks (M ops/s) | 72.1 | **201.3** | 64.5 | 6.4 |
| 75% read, 25% write, 8 tasks (M ops/s) | 55.3 | **62.4** | 51.8 | 6.2 |
| write with eviction, 1 task (M ops/s) | 27.9 | 8.2 | **63.8** | 3.2 |
| replay with 10,000 entries: get, set on a miss (M ops/s) | 19.1 | 12.7 | **53.7** | 5.4 |
| replay with 100,000 entries (M ops/s) | 26.5 | 16.5 | **62.6** | 6.9 |
| insert 1,000,000 entries (M ops/s) | 17.4 | 5.3 | **34.0** | 4.3 |

## Hit ratio (%, higher is better)

The replay of 4,000,000 Zipf (s = 0.99) keys over 1,000,000; on a miss the key is set.

| | suraes cache | otter v2 (Go) | quick_cache (Rust) | moka (Rust) |
|---|---:|---:|---:|---:|
| 10,000 entries | **64.92** | 63.58 | 64.89 | 63.95 |
| 100,000 entries | 79.01 | 78.11 | **79.04** | 78.83 |

## CPU time per operation (ns, lower is better) and memory

CPU is user+sys of the whole process (loading the keys included) over the operations; memory is its peak resident size.

| | suraes cache | otter v2 (Go) | quick_cache (Rust) | moka (Rust) |
|---|---:|---:|---:|---:|
| read1 | 16.0 | 28.0 | **5.5** | 67.5 |
| read8 | 49.9 | **40.2** | 119.9 | 1,173.5 |
| mixed8 | **63.8** | 118.0 | 135.2 | 1,234.0 |
| write1 | 40.0 | 275.0 | **15.0** | 317.5 |
| hits10k | 57.5 | 175.0 | **17.5** | 182.5 |
| hits100k | 42.5 | 137.5 | **15.0** | 147.5 |
| memory | 50.0 | 560.0 | **20.0** | 380.0 |
| peak memory, 1,000,000 entries (MB) | 82 | 136 | **62** | 246 |
| peak memory, replay with 100,000 (MB) | 125 | 129 | **80** | 91 |
| binary size (MB) | 0.3 | 4.6 | 0.6 | 0.6 |
