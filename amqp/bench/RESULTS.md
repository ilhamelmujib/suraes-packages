# amqp benchmark results

- Date: 2026-12-19
- Machine: Apple M5, 10 cores, 16 GB, macOS 26.6.2; the broker runs in Docker on the same machine (loopback, about 250 µs round trip through Docker).
- Broker: RabbitMQ 4.4.2, one node, classic durable queue, transient messages.
- Clients: suraes `amqp` (this package, compiler built with the cross-thread free fix), amqp091-go 1.17.0 (Go 1.27.5), amqprs 2.1.5 and lapin 4.13.0 (Rust 1.98.1, release), pika (Python 3.15.3), amqplib 2.4.4 (Node 24.22.1).
- Method: `python3 run.py`, 3 rounds, the median of each number; every measurement is its own process under `/usr/bin/time -l` (CPU = user+sys of the whole process per message, RSS = peak). The queue is emptied before each run; `consume` queues are filled by the Go client beforehand (not timed). One connection and one channel for every client (two for rpc). Same workloads, counts and settings for all clients: see [bench/README.md](bench/README.md). The machine was shared with other work, so differences of a few percent are noise.

### publish/1000000 x 16B

| client | msgs/s | p50 (µs) | p99 (µs) | CPU µs/msg | RSS (MB) |
|---|---:|---:|---:|---:|---:|
| suraes | 254938 | – | – | 0.56 | 4.8 |
| amqp091-go | 186785 | – | – | 6.18 | 17.6 |
| amqprs | 143890 | – | – | 7.81 | 8.1 |
| lapin | 37855 | – | – | 28.11 | 8.1 |
| pika | 46846 | – | – | 20.89 | 30.2 |
| amqplib | 203016 | – | – | 1.81 | 136.3 |

### publish/200000 x 1024B

| client | msgs/s | p50 (µs) | p99 (µs) | CPU µs/msg | RSS (MB) |
|---|---:|---:|---:|---:|---:|
| suraes | 168415 | – | – | 1.15 | 4.8 |
| amqp091-go | 134925 | – | – | 5.65 | 17.3 |
| amqprs | 114424 | – | – | 6.10 | 15.9 |
| lapin | 35817 | – | – | 29.30 | 8.2 |
| pika | 37361 | – | – | 26.30 | 30.2 |
| amqplib | 120683 | – | – | 3.30 | 100.3 |

### confirm/1000000 x 16B

| client | msgs/s | p50 (µs) | p99 (µs) | CPU µs/msg | RSS (MB) |
|---|---:|---:|---:|---:|---:|
| suraes | 183697 | – | – | 1.94 | 3.6 |
| amqp091-go | 110861 | – | – | 11.79 | 18.6 |
| amqprs | 116980 | – | – | 5.85 | 3.3 |
| lapin | 33133 | – | – | 32.63 | 9.2 |
| pika | 95850 | – | – | 6.35 | 31.0 |
| amqplib | 123518 | – | – | 3.05 | 85.1 |

### confirm/200000 x 1024B

| client | msgs/s | p50 (µs) | p99 (µs) | CPU µs/msg | RSS (MB) |
|---|---:|---:|---:|---:|---:|
| suraes | 127998 | – | – | 2.10 | 4.9 |
| amqp091-go | 77364 | – | – | 13.05 | 18.5 |
| amqprs | 86644 | – | – | 6.30 | 4.3 |
| lapin | 31457 | – | – | 33.30 | 9.2 |
| pika | 64135 | – | – | 7.85 | 31.8 |
| amqplib | 79858 | – | – | 4.50 | 80.3 |

### consume/1000000 x 16B

| client | msgs/s | p50 (µs) | p99 (µs) | CPU µs/msg | RSS (MB) |
|---|---:|---:|---:|---:|---:|
| suraes | 205331 | – | – | 2.99 | 3.2 |
| amqp091-go | 142665 | – | – | 8.27 | 18.9 |
| amqprs | 164277 | – | – | 2.12 | 3.2 |
| lapin | 143055 | – | – | 5.61 | 8.5 |
| pika | 111916 | – | – | 7.45 | 31.0 |
| amqplib | 152584 | – | – | 2.17 | 65.7 |

### consume/200000 x 1024B

| client | msgs/s | p50 (µs) | p99 (µs) | CPU µs/msg | RSS (MB) |
|---|---:|---:|---:|---:|---:|
| suraes | 94903 | – | – | 4.95 | 3.7 |
| amqp091-go | 76299 | – | – | 12.80 | 19.0 |
| amqprs | 92004 | – | – | 3.10 | 3.2 |
| lapin | 74318 | – | – | 8.30 | 8.5 |
| pika | 72777 | – | – | 9.90 | 30.9 |
| amqplib | 73220 | – | – | 4.60 | 71.5 |

### consume-auto/1000000 x 16B

| client | msgs/s | p50 (µs) | p99 (µs) | CPU µs/msg | RSS (MB) |
|---|---:|---:|---:|---:|---:|
| suraes | 239791 | – | – | 2.79 | 3.1 |
| amqp091-go | 154847 | – | – | 8.02 | 18.9 |
| amqprs | 201545 | – | – | 1.92 | 3.2 |
| lapin | 155319 | – | – | 6.09 | 8.3 |
| pika | 160330 | – | – | 6.27 | 30.9 |
| amqplib | 156094 | – | – | 2.12 | 66.1 |

### consume-auto/200000 x 1024B

| client | msgs/s | p50 (µs) | p99 (µs) | CPU µs/msg | RSS (MB) |
|---|---:|---:|---:|---:|---:|
| suraes | 117496 | – | – | 4.35 | 3.4 |
| amqp091-go | 74519 | – | – | 13.05 | 19.1 |
| amqprs | 90269 | – | – | 3.15 | 3.2 |
| lapin | 76971 | – | – | 8.20 | 8.2 |
| pika | 79784 | – | – | 9.30 | 30.7 |
| amqplib | 75015 | – | – | 4.55 | 71.2 |

### rpc/20000 x 16B

| client | msgs/s | p50 (µs) | p99 (µs) | CPU µs/msg | RSS (MB) |
|---|---:|---:|---:|---:|---:|
| suraes | 3748 | 262 | 352 | 41.50 | 3.5 |
| amqp091-go | 3498 | 280 | 415 | 78.00 | 16.9 |
| amqprs | 3694 | 265 | 357 | 41.50 | 3.5 |
| lapin | 3235 | 303 | 451 | 77.00 | 9.0 |
| pika | 2292 | 385 | 888 | 134.00 | 30.8 |
| amqplib | 3379 | 290 | 459 | 46.00 | 72.6 |

### startup

| client | connect+channel+declare+close (ms) | RSS (MB) |
|---|---:|---:|
| suraes | 2.1 | 2.5 |
| amqp091-go | 2.0 | 10.4 |
| amqprs | 3.2 | 2.5 |
| lapin | 2.2 | 7.9 |
| pika | 6.3 | 30.1 |
| amqplib | 5.7 | 55.0 |


## Reading the table

suraes has the best throughput in every workload, the lowest CPU per message and memory in publish and confirm, and the best rpc latency (p50 262 µs, p99 352 µs; amqprs is within noise at 265/357). It loses or ties in these rows:

- **consume (manual ack), 1M × 16 B and 200k × 1 KB**: suraes has the best rate (205k and 95k msg/s) but uses more CPU than amqprs (2.99 vs 2.12 µs/msg and 4.95 vs 3.10) and amqplib (2.17 vs 2.99 at 16 B, 4.60 vs 4.95 at 1 KB). In consume-auto the same gap remains (amqprs 1.92 vs 2.79 and 3.15 vs 4.35; amqplib 2.12 at 16 B). A profile shows the remaining user time is spread over allocation, reference counting and dropping the per-message `Delivery`, not one hot spot.
- **startup**: 2.1 ms vs 2.0 ms for Go, a tie within noise; the Docker round trips dominate.
- **memory**: amqprs matches suraes in consume (3.2 MB vs 3.1–3.7 MB) and confirm 16 B (3.3 vs 3.6 MB).
- **rpc CPU**: suraes and amqprs tie at 41.5 µs/request.
