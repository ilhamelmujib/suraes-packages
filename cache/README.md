# cache

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/cache-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-nothing-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**An in-memory cache with a size limit, shared by tasks.** Keep the results of slow
work (a query, an HTTP call, a rendered page) and get them back in nanoseconds. When the
cache is full, the entry least likely to be read again goes: the policy is
[quick_cache](https://github.com/arthurprs/quick-cache)'s CLOCK-Pro variant, which keeps
entries read again over ones read once, so a scan of new keys does not push out the ones in
use. Entries can expire after a time.

```sh
suraes add cache                # or cache@0.1.0
```

## Quick start

```suraes
import pkg.cache

fun main() {
    let squares = cache.create[Int, Int](capacity=10_000)
    squares.set(3, 9)
    print(squares.get(3))                          // some(9)
    print(squares.get(4))                          // nil
    let n = squares.getOrSet(12) { 12 * 12 }       // computed once, then kept
    print(n)                                       // 144
}
```

A `Cache` is a class: pass it to tasks and every one of them can read and write it at once.

## What it does

| | |
|---|---|
| `cache.create[K, V](capacity=, ttl=, stats=, shards=)` | a cache of at most about `capacity` entries |
| `get(key) -> V?` | the value, counting the read (it keeps the entry in the cache) |
| `peek(key) -> V?`, `contains(key)` | the same without counting a read |
| `set(key, value)` | adds or replaces; when the shard is full, another entry is evicted |
| `getOrSet(key) { … }` | the value, computed and added on a miss |
| `remove(key) -> V?`, `clear()` | takes entries out |
| `count()`, `capacity()` | how many entries there are, and the most there can be |
| `stats()` | evictions; hits, misses and `hitRatio()` with `stats=true` |

## Benchmarks

The same workloads with [otter](https://github.com/maypok86/otter) v2.4.0 (Go, Caffeine's
W-TinyLFU with lock-free reads), [quick_cache](https://github.com/arthurprs/quick-cache)
0.6.24 (Rust, the policy this package copies) and [moka](https://github.com/moka-rs/moka)
0.12.16 (Rust, sync), each with its defaults and a size limit, `Int` keys and values, Zipf
(s = 0.99) keys, on one machine (Apple M5, macOS, best of 3 runs, each in a process of its
own; 8 tasks are 8 threads in Go and Rust). [bench/](bench/) has the programs and how to run
them; [bench/RESULTS.md](bench/RESULTS.md) has every table.

| Workload | suraes | otter (Go) | quick_cache (Rust) | moka (Rust) |
|---|---:|---:|---:|---:|
| read, 1 task (M ops/s) | 64.2 | 54.0 | **174.0** | 15.0 |
| read, 8 tasks (M ops/s) | 72.1 | **201.3** | 64.5 | 6.4 |
| 75% read, 25% write, 8 tasks (M ops/s) | 55.3 | **62.4** | 51.8 | 6.2 |
| write with eviction, 1 task (M ops/s) | 27.9 | 8.2 | **63.8** | 3.2 |
| hit ratio, 10,000 entries (%) | **64.92** | 63.58 | 64.89 | 63.95 |
| hit ratio, 100,000 entries (%) | 79.01 | 78.11 | **79.04** | 78.83 |
| CPU per operation, 8 tasks with writes (ns) | **63.8** | 118.0 | 135.2 | 1,234.0 |
| peak memory, 1,000,000 entries (MB) | 82 | 136 | **62** | 246 |

Where it is behind: quick_cache is 2.7 times as fast in one task (5.5 ns a read against 16)
and 2.3 times as fast at writes, and it needs less memory (62 MB against 82 for a million
entries). Each operation here takes a shard's `Mutex` and calls a method of the shard, which
costs more than its read lock and inlined table. otter reads 2.8 times as fast from 8 tasks
(201 M a second against 72) and is 11% ahead with writes. Its reads take no lock, so tasks
that read the same hot keys never wait for each other, while here they wait for that key's
shard. suraes is ahead of otter in one task, on every write and replay row, and in memory.
It is ahead of quick_cache from 8 tasks, and of moka on every row. Its hit ratio is level
with quick_cache's (0.03 points either way) and above otter's and moka's.

## Guides

### Keys

`Int`, `String`, `Char` and `Bool` are keys already. Another type is a key when it implements
`cache.Key`: `==` (structs have it) and a `hash()` that is equal for equal keys. Combine the
hashes of a struct's fields with `cache.mix`:

```suraes
struct Tile: cache.Key {
    zoom: Int
    x: Int
    y: Int
    fun hash() -> Int = cache.mix(cache.mix(zoom.hash(), x.hash()), y.hash())
}

let tiles = cache.create[Tile, [UInt8]](capacity=1000)
```

### Capacity and shards

The keys are split over shards by their hash, each with its own lock, so tasks that use
different keys seldom wait for each other. A cache has 64 shards, fewer when it is small (each
holds at least 32 entries), and the capacity is rounded up to a multiple of their number:
`capacity()` says what it became. Each shard evicts on its own when it is full, so the cache
may evict while it holds slightly less than its capacity. `shards=` sets the number (a power
of two).

### Which entries stay

A new key enters the cold ring. A read only marks an entry (up to twice), which costs no
reordering. When a shard is full, its clock hand goes round the cold ring: an entry read since
the hand last passed is promoted to the hot ring, one that was not is evicted, and its hash is
kept as a ghost. A key set again while its ghost is still there goes straight to hot. The hot
ring holds most of the entries (97%), and its hand evicts what has not been read for a full
turn. This is quick_cache's policy; on a Zipf workload it keeps as many hits as theirs, and a
few more than Caffeine's W-TinyLFU in otter and moka (see the benchmarks).

### Expiry

`ttl=` gives every entry that many seconds after it was set (a set again starts them again).
An expired entry is never returned. It is removed when it is read, or when the clock hand
reaches it, so until then it takes room and `count()` includes it. With a TTL, each operation
reads the clock once.

### Missing values

`getOrSet` computes a missing value without holding a lock, so slow work does not block the
other keys of its shard. Two tasks that miss the same key at once may then both compute it;
the value set last stays. When computing twice is not acceptable, use a `Mutex` around that
work.

### Statistics

`stats()` always counts evictions. Counting hits and misses means a write to the shard on
every read, which slows down tasks that read the same keys at once, so it is off unless the
cache is made with `stats=true`.

## Tests

`suraes test` runs the cache tests; they need nothing else.
