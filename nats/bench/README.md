# Benchmarks

The same workloads with each client, against one `nats-server` (default `nats://127.0.0.1:14222`,
`NATS_URL`). Each program takes the workload as its argument and prints one line,
`RESULT workload=… n=… secs=…` (and microseconds for request/reply); `run.py` runs each
workload in a process of its own, `/usr/bin/time -l` gives the memory and the CPU time.

| Workload | What it does |
|---|---|
| `startup` | connect, one round trip (`flush`), close |
| `pub-small` | 2,000,000 publishes of 16 bytes to a subject nobody listens to, then `flush` |
| `pub-1k` | 500,000 publishes of 1,024 bytes, then `flush` |
| `pubsub-small` | 500,000 messages of 16 bytes from one connection to a subscriber on another, until the subscriber has them all |
| `pubsub-1k` | 200,000 messages of 1,024 bytes the same way |
| `reqrep` | 20,000 requests of 16 bytes, one at a time, each timed, answered by one Go responder (the same for every client); 1,000 before them to warm up |

nats-py runs fewer messages (a half to a third) to keep the run short; the rates are
per second all the same.

Every client uses one connection per role, with the library's defaults, except that
subscriptions are allowed to buffer all the messages of the run (a subscriber that falls
behind would otherwise lose messages, and the run would never end): `SetPendingLimits(-1,
-1)` in nats.go, `subscription_capacity(1_000_000)` in async-nats, `pending_msgs_limit=0`
in nats-py, `pendingMsgs`/`pendingBytes` in suraes.

## Running

```sh
export NATS_SERVER=/path/to/nats-server          # started on port 14222 when none listens there
(cd suraes && suraes build)                        # build/natsbench
(cd go && mkdir -p bin && go build -o bin/natsbench .)               # nats.go
(cd rust && cargo build --release)                                   # async-nats
(cd python && python3 -m venv venv && ./venv/bin/pip install nats-py)  # nats-py
python3 run.py                       # ROUNDS=3, ONLY=suraes,nats.go, WORKLOADS=pub-small,reqrep
python3 report.py results.json       # the tables of RESULTS.md
```

`run.py` takes `BENCH_LOCK` (a directory made with `mkdir`; it waits while it exists) so
that benchmarks on one machine do not disturb each other. The CPU column is user + system
time of the whole process divided by the messages, which includes starting the program;
the server's CPU is not in it.
