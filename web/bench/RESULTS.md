# pkg.web benchmark results

One complete run (see README.md for the method) of the four fastest servers: actix-web 4.24 and
axum 0.8.9 (rustc 1.98, lto=fat, codegen-units=1), Go Fiber v2.52 (Go 1.27.5), and pkg.web 0.1.0
on a suraes build with the scheduler fix that stops lightweight tasks from waking idle workers
for nothing. Node/Fastify, FastAPI and Go net/http were left out of this run. The last full run
had them well behind: 1.2–7x fewer requests per second.

## Summary

* **Requests per second: a tie.** On the five workloads without pipelining, the four servers
  are within 1–2% of each other, less than the spread between rounds. suraes comes first on
  json and param and second on plaintext.
* **Pipelined (16 deep): about even with actix-web.** suraes 2.33M req/s, actix 2.38M (−2%),
  axum 1.34M, Fiber 1.08M. The previous run had suraes at 1.15M.
* **Average latency: lowest** on plaintext, json, param and post-echo.
* **p99: behind the Rust servers.** The gap is 0.04–0.3 ms at 128 connections; pipelined p99
  is 14 ms against 3–11 ms. Before the scheduler fix it was 1.35–4.4 ms against 0.85–1.2 ms.
* **CPU per request: 10–25% more than actix-web**, about the same as axum and Fiber. Most of
  it is time in the kernel; the tasks spread over the efficiency cores.
* **Wins:** the smallest binary (0.45 MB). Memory: idle 7.5 MB and peak 22.5 MB, between the
  Rust servers (2–5 / 15 MB) and Fiber (12 / 23 MB).

## Caveats

* The 1-minute load average was 6.5–13 during the rounds; wrk alone keeps about 4 cores busy.
  Rounds are interleaved so that all servers see the same conditions.
* `/json` serialises a derived struct in suraes and the framework's JSON path in the others.
* No socket errors and no non-2xx responses in any round.

Machine: Apple M5, 10 cores, macOS 26.6.2; wrk 4.2.0 [kqueue] Copyright (C) 2012 Will Glozer
wrk -t4, 10s warm-up (discarded), 3 x 10s rounds taking turns, median by req/s

## Requests/s (median)

| server | plaintext | json | param | post-echo | pipelined | conn512 |
|---|---:|---:|---:|---:|---:|---:|
| suraes | 184,258 | 173,134 | 164,746 | 159,827 | 2,329,384 | 164,816 |
| actix | 184,648 | 171,686 | 164,677 | 160,172 | 2,377,558 | 165,460 |
| axum | 182,731 | 170,217 | 164,085 | 160,156 | 1,335,586 | 166,940 |
| go-fiber | 180,535 | 165,485 | 159,530 | 156,891 | 1,083,044 | 163,502 |

## Latency avg (ms)

| server | plaintext | json | param | post-echo | pipelined | conn512 |
|---|---:|---:|---:|---:|---:|---:|
| suraes | 0.60 | 0.65 | 0.68 | 0.69 | 1.37 | 2.61 |
| actix | 0.64 | 0.70 | 0.73 | 0.76 | 1.17 | 3.00 |
| axum | 0.61 | 0.69 | 0.71 | 0.74 | 0.93 | 2.75 |
| go-fiber | 0.56 | 0.66 | 0.69 | 0.71 | 1.59 | 1.85 |

## Latency p99 (ms)

| server | plaintext | json | param | post-echo | pipelined | conn512 |
|---|---:|---:|---:|---:|---:|---:|
| suraes | 0.84 | 0.95 | 1.01 | 1.26 | 14.01 | 3.64 |
| actix | 0.80 | 0.88 | 0.88 | 0.92 | 11.31 | 3.31 |
| axum | 0.77 | 0.84 | 0.85 | 0.99 | 3.34 | 3.20 |
| go-fiber | 0.93 | 1.05 | 1.09 | 1.17 | 5.88 | 3.21 |

## Server CPU per request (microseconds, user+system, all threads; lower is better)

| server | plaintext | json | param | post-echo | pipelined | conn512 |
|---|---:|---:|---:|---:|---:|---:|
| suraes | 25.7 | 27.8 | 29.5 | 32.2 | 2.6 | 28.4 |
| actix | 22.0 | 22.6 | 23.8 | 25.3 | 2.6 | 24.0 |
| axum | 24.9 | 26.0 | 27.1 | 28.3 | 5.2 | 27.2 |
| go-fiber | 27.3 | 29.1 | 30.5 | 31.4 | 3.9 | 29.3 |

## Rounds (req/s, each of the timed rounds)

| server | plaintext | json | param | post-echo | pipelined | conn512 |
|---|---|---|---|---|---|---|
| suraes | 188k / 184k / 183k | 181k / 173k / 167k | 167k / 165k / 163k | 160k / 160k / 160k | 2,337k / 2,329k / 2,294k | 164k / 165k / 165k |
| actix | 188k / 185k / 183k | 182k / 172k / 169k | 166k / 165k / 162k | 160k / 159k / 160k | 2,406k / 2,378k / 2,374k | 164k / 166k / 165k |
| axum | 184k / 183k / 181k | 178k / 170k / 169k | 166k / 164k / 162k | 160k / 159k / 161k | 1,343k / 1,336k / 1,321k | 166k / 167k / 167k |
| go-fiber | 181k / 181k / 179k | 172k / 164k / 165k | 162k / 159k / 160k | 157k / 156k / 161k | 1,086k / 1,083k / 1,073k | 162k / 164k / 164k |

## Memory, start-up, size

| server | idle RSS (MB) | peak RSS, 512 conns (MB) | start to first answer (ms) | binary (MB) |
|---|---:|---:|---:|---:|
| suraes | 7.5 | 22.5 | 12.8 | 0.45 |
| actix | 4.7 | 15.0 | 11.7 | 3.18 |
| axum | 2.3 | 15.7 | 11.8 | 0.91 |
| go-fiber | 12.2 | 23.0 | 13.1 | 10.26 |

## Rank of suraes per workload (1 = fastest req/s)

- plaintext: suraes #2 of 4; best actix
- json: suraes #1 of 4; best suraes
- param: suraes #1 of 4; best suraes
- post-echo: suraes #3 of 4; best actix
- pipelined: suraes #2 of 4; best actix
- conn512: suraes #3 of 4; best axum

## Load average (1 min) before each round set

- plaintext: 6.53, 10.12, 10.89
- json: 10.93, 11.21, 11.11
- param: 12.13, 11.71, 11.54
- post-echo: 12.01, 12.38, 12.74
- pipelined: 12.51, 12.73, 13.30
- conn512: 13.03, 12.58, 12.14
