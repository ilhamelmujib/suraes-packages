# amqp benchmarks

Compares the suraes `amqp` client with the usual AMQP 0-9-1 clients of other languages,
all against one RabbitMQ broker on loopback:

| client | library | notes |
|---|---|---|
| `suraes` | this package | `suraes/build/amqpbench` (skipped if not built) |
| `go` | `amqp091-go` | goroutine + channels, the library's own idioms |
| `amqprs` | `amqprs` (Rust, tokio) | `AsyncConsumer`, `ChannelCallback` for confirms |
| `lapin` | `lapin` (Rust, tokio) | `PublisherConfirm` futures, `Consumer` stream |
| `pika` | `pika` `BlockingConnection` | `confirm` uses `SelectConnection` (see below) |
| `node` | `amqplib` | callback API, `sendToQueue` + `drain` |

## Workloads

Every client takes `<workload> <count> <size>` and prints one line:
`ok msgs=<n> secs=<s> rate=<msgs/s> p50_us=<..> p99_us=<..>` (latencies are 0 when not
measured). `AMQP_URL` defaults to `amqp://guest:guest@127.0.0.1:35672/%2f`.

- **publish**: declare and purge `bench.q`, publish `count` messages of `size` bytes to
  the default exchange with routing key `bench.q`, no confirms; then a passive
  `queue.declare` as a round trip to prove the broker has read everything. Timed from the
  first publish to that reply. Measures the client's write path.
- **confirm**: the same with publisher confirms and at most 1000 unconfirmed messages in
  flight; waits for every confirm.
- **consume**: `bench.q` is pre-filled by `go/bin/bench fill` (not timed). The client
  consumes with manual ack, prefetch 1000, and acks with `multiple=true` every 100
  deliveries and on the last one. Timed from `basic.consume` to the last ack sent.
- **consume-auto**: as consume with `no_ack`, no prefetch.
- **rpc**: one connection, two channels. A responder consumes `bench.rpc` and replies to
  `reply_to` with the same `correlation_id` through the default exchange; the requester
  sends one request at a time using direct reply-to (`amq.rabbitmq.reply-to`) and records
  each round trip. p50/p99 are round-trip times; `rate` is requests/s.
- **startup**: connect, open a channel, declare `bench.q`, close.

Default sizes: 1,000,000 × 16 B and 200,000 × 1 KB for publish/confirm/consume/
consume-auto, 20,000 × 16 B for rpc; startup is the median of at least 5 runs.

## Running

```sh
./build.sh                   # go, rust (release), python venv, npm, suraes if available
python3 run.py               # all clients x workloads, 3 rounds, median
python3 run.py --clients go,suraes --workloads publish,rpc --rounds 1 --scale 0.01
python3 report.py            # re-render results.json as markdown (run.py does it too)
```

`run.py` runs each measurement as its own process under `/usr/bin/time -l`, which gives
peak RSS and user+sys CPU. It empties `bench.q` / `bench.rpc` through the management API
before each run (`AMQP_MGMT`, default `http://127.0.0.1:45672`, guest/guest). A client that
fails gets an `error` cell and the run continues. Results go to `results.json` and
`results.md`. Set `BENCH_LOCK=<dir>` to take a `mkdir` lock for the whole run when the
machine is shared.

The broker needs the management plugin and `guest` access from loopback.

## Fairness notes

- **Durable queue.** RabbitMQ 4.x rejects transient non-exclusive queues by default
  (feature `transient_nonexcl_queues` is deprecated), so `bench.q` and `bench.rpc` are
  declared `durable=true` (classic). Messages are still transient (`delivery_mode` 1), so
  nothing is persisted to disk. All clients must declare the queue with exactly the same
  arguments, or the broker answers `PRECONDITION_FAILED`.
- **The broker is a bottleneck.** On loopback, one publishing connection to a classic queue
  tops out at a rate set by the broker's queue process; fast clients can cluster near it.
  When rates are close, compare **CPU µs per message** and **RSS**: they show how much
  work the client itself does to reach the same rate. Latency in `rpc` is dominated by two
  broker hops; client differences are in the tens of µs.
- CPU includes process start, connect and (for the managed runtimes) runtime start-up and
  GC, spread over the message count; use the large counts to make that negligible.
- Client count of connections/channels is the same everywhere: one connection, one channel
  (two for rpc). No client batches beyond what the protocol and the library's normal API do.
- `pika`'s `BlockingChannel` can only wait for one confirm at a time (`confirm_delivery`),
  which would make the 1000-message window impossible, so its `confirm` workload uses
  `SelectConnection` with an asynchronous ack callback, as the pika documentation shows.
  Its other workloads use `BlockingConnection`.
- `amqplib` `ack(msg, true)` and the others' `multiple` acks are all a single `basic.ack`
  frame with `multiple=true`.
- Payloads are all `x`; message properties are empty (rpc: `reply_to`, `correlation_id`).
- The Rust clients are built `--release` with LTO; Go and Node are the stock toolchains.
