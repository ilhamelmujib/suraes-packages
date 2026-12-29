# Changelog

## Unreleased

Reads of a cache from numbers to numbers (`Int` or `Double`, without `ttl` and `stats`) take no
lock. Eight tasks reading the same hot keys take about a tenth of the time, and with a quarter of
writes about two fifths. A shard has a version, odd while entries move: a reader looks at it before
and after, and asks again behind the lock if it changed. Such a cache makes its tables at their
full size when it is created, and `clear()` keeps their memory.

Writes that evict take about a tenth to two fifths less time than in 0.1.1, with the same hit ratio:

- A new entry in a full shard takes the slot of the entry it evicts, and with it its place in
  the ring, so no links are written.
- The four ghosts of a bucket are one word: all are compared at once, and the oldest is
  shifted out. Ghosts take a quarter of the memory.
- The table is at most half full (three quarters before), so searches and removals are shorter.
- The path of a hit is compiled into the caller.
- The table, the links of the rings and the ghosts are read and written at their addresses,
  with no check of the index (it is a slot or masked), and a new entry is written in one step.

## 0.1.1

- Runs on Suraes 0.7 too.
Faster, and smaller: the same policy and API, a new layout of each shard. Best of 5 runs on
one machine (Apple M5), before and after; quick_cache for reference ([bench/](bench/)):

| | before | after | quick_cache |
|---|---:|---:|---:|
| read, 1 task (M ops/s) | 63.1 | 81.4 | 184.5 |
| read, 8 tasks (M ops/s) | 66.6 | 84.8 | 65.5 |
| 75% read, 25% write, 8 tasks (M ops/s) | 59.1 | 65.2 | 57.1 |
| write with eviction, 1 task (M ops/s) | 29.3 | 45.1 | 70.0 |
| replay, 10,000 entries (M ops/s) | 19.7 | 31.8 | 57.7 |
| replay, 100,000 entries (M ops/s) | 27.3 | 44.0 | 65.8 |
| insert 1,000,000 entries (M ops/s) | 18.3 | 22.8 | 35.5 |
| hit ratio, 10,000 / 100,000 entries (%) | 64.92 / 79.01 | 64.89 / 79.01 | 64.90 / 79.04 |
| peak memory, 1,000,000 entries (MB) | 86 | 58 | 61 |

Still behind quick_cache in one task and on writes (the lock and the checks on every array
access are most of the time left); ahead of it from 8 tasks and in memory.

- **One slot per entry**: the key, the value, the flags and 32 bits of the hash are one
  element of a single array, so a hit reads one cache line; the ring links are packed in
  one integer per slot and only writes and evictions touch them.
- **The table holds the low 32 bits of each hash**, which also say where the entry belongs, so
  moving or growing the table reads no entry.
- **Ghosts in buckets of four** instead of a ring plus a probing table: a new ghost takes
  an empty place in its bucket or replaces an older one. No deletion with shifting, and
  about 5 bytes an entry instead of 12. The hit ratio is level with before (the 10,000-entry
  replay is 0.03 points lower, the 100,000-entry one equal).
- **A short path for the read**: the table probe is written out in `get`, and a cache with
  no expiry and no counts (`ttl=0`, `stats=false`) does not test for them.
- **The shard is found before the lock call**: a method call next to the read of the list
  of shards made the compiler open a borrow region (two thread-local lookups) on every
  operation.
- **Arrays reserve their capacity** when the first entry arrives (reserved, not touched: a
  large cache that is empty costs no memory), so growing no longer copies them.

## 0.1.0

First release. Needs Suraes 0.6.

- **A cache shared by tasks**: `cache.create[K, V](capacity=n)` makes a `Cache` that every
  task can use at once. The keys are split over shards (64, fewer for a small cache), each
  behind its own lock.
- **quick_cache's policy** (a CLOCK-Pro variant): a read only counts; a new key enters the
  cold ring (the hot one while it has room); a cold entry read since the clock hand passed it
  goes hot, and one that was not is evicted, leaving its hash as a ghost; a key whose ghost
  is found comes back hot. Entries read again are kept over ones read once, and a scan of new
  keys does not push out the ones in use.
- **Each shard** keeps its own open-addressing table (linear probing, deletion by shifting
  back, so no tombstones) over arrays of entries: no allocation per entry.
- `get`, `peek` (without counting a read), `contains`, `set`, `getOrSet` (compute on a
  miss), `remove`, `clear`, `count`, `capacity`, and `stats` (evictions; hits and misses with
  `stats=true`).
- **Expiry**: `ttl=` seconds after each set. An expired entry is never returned; it is
  removed when it is read or when the clock hand reaches it.
- **Keys**: `Int`, `String`, `Char` and `Bool`, and any type that implements `cache.Key` (a
  `hash()`; `cache.mix` combines the hashes of a struct's fields).

Not in 0.1:

- Loading a missing key once for many tasks that ask for it at once: `getOrSet` may compute
  it in more than one task.
- Weights (a limit in bytes instead of entries), per-entry expiry, refresh, and
  eviction listeners.
- Expired entries are not swept in the background: they take room until read or evicted.
