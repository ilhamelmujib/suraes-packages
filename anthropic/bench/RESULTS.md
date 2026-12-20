# Results

Best of the runs; the mock server, the client and its process are on one machine (Apple M5, macOS, loopback).

Versions: suraes 0.6.0; anthropic-sdk-go v2.25.0 (go1.27.5); anthropic 0.3.0 (Rust, cargo 1.98.1, tokio); anthropic 2.23.0 (Python 3.15.3, httpx2); @anthropic-ai/sdk 1.23.0 (Node 24.22.1).

| Workload | suraes | anthropic-sdk-go | anthropic (Rust) | anthropic-python (sync) | anthropic-python (async) | anthropic-sdk-typescript |
|---|---:|---:|---:|---:|---:|---:|
| start: process start to exit after one message (ms, lower is better) | **3.1** | 5.4 | 6.0 | 582 | 586 | 83.5 |
| message request, 1 at a time (requests/s) | **32,751** | 18,429 | 27,358 | 2,937 | 2,418 | 7,231 |
| message request, 64 at a time (requests/s) | 122,050 | 42,989 | **122,504** | 2,788 | 2,656 | 12,490 |
| stream of 100,000 text deltas (events/s parsed) | 992,162 | 318,851 | **2,698,109** | 147,800 | 136,004 | 1,148,053 |
| time to first text delta, 20-event stream (µs, lower is better) | **35.0** | 74.0 | 52.0 | 326 | 397 | 206 |
| streamed tool call, 100,000 input_json_delta events joined (events/s) | 969,012 | 680,772 | **2,418,779** | 52,087 | 49,687 | 658,575 |
| batch results, 50,000 JSONL lines (lines/s) | 443,105 | 130,044 | **1,176,415** | 64,218 | 62,437 | 476,804 |

## Latency of a message request, 1 at a time and 64 at a time (µs)

| | suraes | anthropic-sdk-go | anthropic (Rust) | anthropic-python (sync) | anthropic-python (async) | anthropic-sdk-typescript |
|---|---:|---:|---:|---:|---:|---:|
| p50, 1 at a time | **30.0** | 51.0 | 36.0 | 338 | 406 | 101 |
| p99, 1 at a time | **42.0** | 144 | 58.0 | 373 | 459 | 641 |
| p50, 64 at a time | **418** | 1,126 | 461 | 20,982 | 23,983 | 4,162 |
| p99, 64 at a time | 1,695 | 5,067 | **1,462** | 51,270 | 25,021 | 14,858 |

## CPU time per request (ms, lower is better) and peak memory

CPU is user+sys of the whole process minus its own `startup` run, per request or event; memory is the peak resident size.

| Workload | suraes | anthropic-sdk-go | anthropic (Rust) | anthropic-python (sync) | anthropic-python (async) | anthropic-sdk-typescript |
|---|---:|---:|---:|---:|---:|---:|
| message request, 1 at a time | **0.0100** | 0.0550 | 0.0150 | 0.2950 | 0.3600 | 0.2000 |
| message request, 64 at a time | **0.0288** | 0.1237 | 0.0488 | 0.4263 | 0.3663 | 0.1313 |
| stream event | 0.0009 | 0.0038 | **0.0003** | 0.0067 | 0.0073 | 0.0011 |
| tool input event | 0.0009 | 0.0016 | **0.0004** | 0.0191 | 0.0201 | 0.0021 |
| batch result line | 0.0022 | 0.0092 | **0.0008** | 0.0154 | 0.0162 | 0.0026 |
| peak memory, messages 64 at a time (MB) | **6** | 27 | 16 | 113 | 112 | 336 |
| peak memory, stream (MB) | **7** | 22 | 11 | 108 | 109 | 123 |
| peak memory, tool call (MB) | **7** | 22 | 12 | 112 | 112 | 183 |
| peak memory, batch results (MB) | **3** | 21 | 12 | 109 | 110 | 127 |
| binary size (MB) | 1.2 | 12.9 | 7.1 | interpreter | interpreter | interpreter |
