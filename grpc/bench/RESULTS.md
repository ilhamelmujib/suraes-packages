# Benchmark results

Median of three runs, Apple M5, macOS, loopback. The machine was shared with other jobs while these ran (load average about 12), so absolute numbers are lower and noisier than a quiet run; compare rows within a table, not across runs.

## Servers (ghz, 50 connections, 1,000 calls at once, 100-byte name)

| Workload | Server | calls/s | p50 ms | p99 ms | CPU µs/call | memory MB |
|---|---|---:|---:|---:|---:|---:|
| server-1cpu | suraes | 75,320 | 6.4 | 22.7 | 8.2 | 7.1 |
| server-1cpu | tonic | 75,874 | 7.6 | 21.3 | 8.8 | 19.9 |
| server-1cpu | grpc-go | 63,950 | 12.4 | 36.2 | 13.4 | 31.9 |
| server-all | suraes | 75,732 | 5.7 | 21.8 | 14.3 | 9.4 |
| server-all | tonic | 69,924 | 6.4 | 28.6 | 26.7 | 16.7 |
| server-all | grpc-go | 70,313 | 6.7 | 25.1 | 27.6 | 39.7 |

## Clients (against a grpc-go server)

| Workload | Client | rate/s | seconds | CPU s | memory MB |
|---|---|---:|---:|---:|---:|
| client-unary | suraes | 134,891 | 2.22 | 2.99 | 18.3 |
| client-unary | tonic | 42,417 | 7.07 | 28.65 | 20.9 |
| client-unary | grpc-go | 126,976 | 2.36 | 6.59 | 34.5 |
| client-stream | suraes | 2,176,446 | 0.92 | 1.28 | 6.4 |
| client-stream | tonic | failed (the server answered GOAWAY ENHANCE_YOUR_CALM) | | | |
| client-stream | grpc-go | 1,318,697 | 1.52 | 2.90 | 24.2 |
| client-stream-1k | suraes | 1,209,699 | 0.41 | 0.66 | 13.2 |
| client-stream-1k | tonic | 838,412 | 0.60 | 0.85 | 5.1 |
| client-stream-1k | grpc-go | 783,622 | 0.64 | 1.52 | 26.2 |
| server-stream | suraes | 1,468,021 | 1.36 | 2.34 | 23.9 |
| server-stream | tonic | 2,349,021 | 0.85 | 1.58 | 23.5 |
| server-stream | grpc-go | 1,239,633 | 1.61 | 2.96 | 23.9 |
