# Results

`pkg.nats` 0.1.0 against nats.go 1.56, async-nats 0.40 (Rust, tokio) and nats-py 2.17, one
`nats-server` 2.15.4 on the same machine (macOS 26, Apple silicon, 4 performance and 6 efficiency
cores), loopback, 5 rounds per workload and client, median shown. Run with `python3 run.py`, tables
made by `python3 report.py` from `results.json`. The machine was not otherwise idle: other
programs were built and run in between (benchmarks took turns through a lock file, but
compiles did not), so the spread between rounds is real; the table says "tie" when a gap is
inside it.

### Throughput (messages per second, higher is better; median of the rounds)

| Workload | suraes | nats.go | async-nats | nats-py |
|---|---:|---:|---:|---:|
| pub-small | **16,347,346** | 16,009,862 | 7,211,235 | 1,157,645 |
| pub-1k | **5,833,492** | 4,873,674 | 3,725,671 | 995,966 |
| pubsub-small | **4,790,424** | 4,134,316 | 3,538,420 | 389,612 |
| pubsub-1k | **2,610,184** | 2,326,609 | 2,489,699 | 320,560 |

### Request/reply, one at a time (microseconds, lower is better)

| Client | p50 | p99 | mean | requests/s |
|---|---:|---:|---:|---:|
| suraes | 57.0 | 78.2 | 57.8 | 17,305 |
| nats.go | 68.6 | 145.0 | 73.3 | 13,639 |
| async-nats | 65.2 | 103.1 | 67.0 | 14,924 |
| nats-py | 124.8 | 173.3 | 127.3 | 7,850 |

### CPU per message (microseconds of user + system time per message, lower is better)

| Workload | suraes | nats.go | async-nats | nats-py |
|---|---:|---:|---:|---:|
| pub-small | 0.05 | 0.07 | 0.25 | 0.92 |
| pub-1k | 0.18 | 0.40 | 0.44 | 1.17 |
| pubsub-small | 0.32 | 0.44 | 0.68 | 2.77 |
| pubsub-1k | 0.70 | 0.95 | 0.70 | 3.60 |
| reqrep | 19.50 | 44.50 | 29.50 | 46.00 |

### Peak memory (MB, lower is better) and startup

| | suraes | nats.go | async-nats | nats-py |
|---|---:|---:|---:|---:|
| memory, pub-small | 4.2 | 12.2 | 7.9 | 56.0 |
| memory, pubsub-1k | 18.3 | 19.7 | 11.9 | 36.9 |
| connect + first round trip (ms) | 1.2 | 0.5 | 1.6 | 0.7 |
| whole process, connect to exit (ms) | 14 | 7 | 6 | 68 |

## Reading it

- **Won**: publish throughput of 1 KB messages, publish-and-receive throughput (16 bytes and 1 KB),
  request/reply latency (p50, p99, mean) and requests per second, CPU time per message in every
  workload but one (`pubsub-1k`, where it ties async-nats), memory of a publisher.
- **Tie**: `pub-small` against nats.go (16.3 M against 16.0 M messages a second; the five rounds of suraes run
  from 14.8 M to 16.6 M, those of nats.go from 15.8 M to 16.7 M).
- **Behind**: startup (connect and one round trip: 1.2 ms against 0.5 ms for nats.go; the whole short
  process, connect to exit, 14 ms against 6-7 ms), and the peak memory of the `pubsub-1k` subscriber (18 MB
  against 12 MB for async-nats).
- The CPU column is user + system time of the whole process divided by the messages; it includes the
  process's start and the server is not in it. For `reqrep` it includes the short spin that a request
  makes before it sleeps for the reply (about 20 microseconds of CPU per request; the p50 is 10 microseconds
  lower for it).
- The tail of request latency is the least stable number: an earlier run of this machine, under
  more load, gave p99 150 microseconds for suraes and 104 for nats.go.

## What made it fast

Found with the Time Profiler (`xcrun xctrace`) and fixed one after the other:

1. **Writes gathered in a buffer** written by a task of its own, swapped with the publishers' buffer so that
   neither is copied; the writer waits 100 microseconds after a write that was just made, so that a
   publisher in a loop fills the buffer (a publisher that fills 256 KiB writes it itself).
   A write per message cost 1.5 M messages a second; this made it 10 M.
2. A publish without headers takes no map (a default `[:]` for `headers` allocated and freed one per call:
   a quarter of the time), repeats the `PUB subject ` bytes of the last publish, and keeps its counters under
   the buffer's own lock instead of in atomics.
3. `clear()` on a list gives its memory back; `truncate(0)` keeps it. Together with 2 this took publishing
   from 10 M to 16 M messages a second.
4. The reader sends **batches** of messages to a subscription: one channel operation per read of the
   socket (up to 256 KiB) rather than per message, which halved the lock traffic between the reader and
   the task that takes the messages.
5. A subject's text is made again for every message: a text shared by every message of a subscription made
   the reference count of that one text a contended atomic between two threads (a third of the time of
   a subscriber).
6. A request looks for its reply a few hundred times before it sleeps (the reply comes within tens of
   microseconds, and waking a sleeping task costs about as much).

## Compiler and runtime findings

Found while writing the package; each was worked around.

- **A leak**: assigning through `inout` into a `Mutex` leaks the old value. Five assignments leak
  four blocks (`suraes test` reports them):

  ```suraes
  import std.task.{Mutex}

  @test
  fun assignThroughMutex() {
      let m: Mutex[String] = Mutex("")
      for i in 0..<5 {
          m.with { inout s -> s = "value {i}" }
      }
  }
  ```

  The same with a struct (`Mutex[ServerInfo]`). Worked around by keeping the value in a field of a
  class that the `Mutex` holds.
- **A compiler panic** instead of a type error: comparing an optional with a value of its wrapped type
  in `assertEq` stops the compiler with `panic: index 0 out of bounds (length 0)` at
  `compiler/lexpr.sur:1139`:

  ```suraes
  fun find(k: String) -> String? = if k == "a" { some("x") } else { nil }

  @test
  fun optionalAgainstValue() {
      assertEq(find("a"), "x")
  }
  ```
- `x == nil` on an optional struct that has a `Channel` field is refused with ``== on `Channel[…]` is not
  supported``, which names a type the code does not mention; the test is written with `if let`.
