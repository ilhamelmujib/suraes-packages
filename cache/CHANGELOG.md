# Changelog

## 0.1.0

First release. Needs suraes 0.6.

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
