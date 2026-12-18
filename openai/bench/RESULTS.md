# Results

Best of the runs; the mock server, the client and its process are on one machine (loopback).

| Workload | suraes | openai-go | async-openai (Rust) | openai-python (sync) | openai-python (async) | openai-node |
|---|---:|---:|---:|---:|---:|---:|
| start: process start to first answer (ms, lower is better) | **0.0** | **0.0** | **0.0** | 260 | 270 | 60.0 |
| chat request, 1 at a time (requests/s) | 30,092 | 18,458 | **31,246** | 2,410 | 2,048 | 8,146 |
| chat request, 64 at a time (requests/s) | 132,166 | 48,839 | **149,762** | 2,271 | 2,150 | 14,000 |
| stream of 100,000 events (tokens/s parsed) | **796,465** | 285,879 | 663,266 | 34,686 | 33,542 | 395,613 |
| time to first token, 20-event stream (µs, lower is better) | **38.0** | 61.0 | 53.0 | 556 | 513 | 231 |
| embeddings 2048×1536 as float (ms per answer, lower is better) | 93.3 | 454 | **53.0** | 2,576 | 2,593 | 81.3 |
| embeddings 2048×1536 as base64 (ms per answer, lower is better) | 18.7 | 26.7 | **10.4** | 71.8 | 78.2 | 28.5 |

## Latency of a chat request, 1 at a time and 64 at a time (µs)

| | suraes | openai-go | async-openai (Rust) | openai-python (sync) | openai-python (async) | openai-node |
|---|---:|---:|---:|---:|---:|---:|
| p50, 1 at a time | 32.0 | 52.0 | **31.0** | 408 | 475 | 94.0 |
| p99, 1 at a time | **43.0** | 139 | 46.0 | 464 | 527 | 562 |
| p50, 64 at a time | **354** | 925 | 389 | 25,171 | 29,260 | 3,802 |
| p99, 64 at a time | 1,796 | 5,241 | **1,130** | 66,069 | 30,592 | 12,689 |

## CPU time per request (ms, lower is better) and peak memory

CPU is user+sys of the whole process minus its own `startup` run, per request (per answer for embeddings); memory is the peak resident size.

| Workload | suraes | openai-go | async-openai (Rust) | openai-python (sync) | openai-python (async) | openai-node |
|---|---:|---:|---:|---:|---:|---:|
| chat request, 1 at a time | **0.0150** | 0.0550 | **0.0150** | 0.3650 | 0.4300 | 0.1800 |
| chat request, 64 at a time | 0.0363 | 0.1137 | **0.0350** | 0.5088 | 0.4550 | 0.1188 |
| stream event | **0.0012** | 0.0041 | 0.0021 | 0.0287 | 0.0297 | 0.0031 |
| embeddings answer, float | 90.0 | 463.3 | **50.0** | 2,573.3 | 2,580.0 | 106.7 |
| embeddings answer, base64 | 16.7 | 26.7 | **10.0** | 70.0 | 73.3 | 46.7 |
| peak memory, chat 64 at a time (MB) | **7** | 34 | 13 | 76 | 74 | 325 |
| peak memory, stream (MB) | **7** | 25 | 10 | 69 | 71 | 112 |
| peak memory, embeddings float (MB) | **97** | 343 | 128 | 482 | 490 | 358 |
| peak memory, embeddings base64 (MB) | **54** | 116 | 68 | 388 | 391 | 363 |
| binary size (MB) | 1.1 | 33.4 | 5.0 | interpreter | interpreter | interpreter |
