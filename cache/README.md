# cache

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.1" src="https://img.shields.io/badge/cache-v0.1.1-9fbab4?style=flat-square"></a>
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
suraes add cache                # or cache@0.1.1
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
(s = 0.99) keys, on one machine (Apple M5, macOS, best of 5 runs, each in a process of its
own; 8 tasks are 8 threads in Go and Rust). [bench/](bench/) has the programs and how to run
them; [bench/RESULTS.md](bench/RESULTS.md) has every table.

| Workload | Suraes | otter (Go) | quick_cache (Rust) | moka (Rust) |
|---|---:|---:|---:|---:|
| read, 1 task (M ops/s) | 81.4 | 57.2 | **184.5** | 17.9 |
| read, 8 tasks (M ops/s) | 84.8 | **213.4** | 65.5 | 6.2 |
| 75% read, 25% write, 8 tasks (M ops/s) | 65.2 | **74.6** | 57.1 | 6.8 |
| write with eviction, 1 task (M ops/s) | 45.1 | 9.2 | **70.0** | 3.2 |
| hit ratio, 10,000 entries (%) | 64.89 | 62.86 | **64.90** | 63.97 |
| hit ratio, 100,000 entries (%) | 79.01 | 78.07 | **79.04** | 78.85 |
| CPU per operation, 8 tasks with writes (ns) | **46.0** | 115.5 | 136.0 | 1,134.2 |
| peak memory, 1,000,000 entries (MB) | **58** | 138 | 61 | 247 |

The table is the official run of 0.1.1. Much has changed since (see
[CHANGELOG.md](CHANGELOG.md)): reads of numbers take no lock now, and writes that evict cost
less. On a busy machine, by the least time of 5 to 8 alternating runs, 8 tasks read in 0.06 to
0.08 of the time of quick_cache and 0.25 of otter's; with a quarter of writes it is 0.5 and 0.6.
One task is level with quick_cache or up to 10% ahead (reads, writes and both replays), and far
ahead of otter. The official run has not been repeated.

Keys or values that are not numbers are read behind the lock of their shard, so there tasks that
read the same hot keys still wait for each other, and otter, whose reads take no lock, is ahead
from 8 tasks. The hit ratio is level with quick_cache's (0.03 points either way) and above
otter's and moka's.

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
different keys seldom wait for each other. When keys and values are both `Int` or `Double`
(and the cache has no `ttl` and no `stats`), `get` takes no lock at all: it checks a version of
the shard before and after, and asks again behind the lock if an entry moved meanwhile. The
table of such a cache is made at its full size at once. A cache has 64 shards, fewer when it is small (each
holds at least 32 entries), and the capacity is rounded up to a multiple of their number:
`capacity()` says what it became. Each shard evicts on its own when it is full, so the cache
may evict while it holds slightly less than its capacity. `shards=` sets the number (a power
of two).

### Which entries stay

A new key enters the cold ring. A read only marks an entry (up to twice), which costs no
reordering. When a shard is full, its clock hand goes round the cold ring: an entry read since
the hand last passed is promoted to the hot ring, one that was not is evicted, and its hash is
kept as a ghost (in a table of small buckets that holds about as many ghosts as half the shard's
capacity: a new ghost takes the place of the oldest in its bucket). A key set again while
its ghost is still there goes straight to hot. The hot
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
