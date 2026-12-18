# Results

Best of the runs; the server, the client and the files are on one machine.

| Workload | suraes | aws-sdk-go-v2 | minio-go | aws-sdk-s3 (Rust) |
|---|---:|---:|---:|---:|
| start: process start to first PUT+GET (ms, lower is better) | **1.3** | 1.5 | 1.5 | 1.7 |
| PUT 4 KB, 1 task (ops/s) | **1,692** | 1,612 | 1,613 | 1,475 |
| GET 4 KB, 1 task (ops/s) | **8,032** | 6,426 | 7,185 | 6,457 |
| PUT 4 KB, 32 tasks (ops/s) | **1,895** | 1,885 | 1,851 | 1,453 |
| GET 4 KB, 32 tasks (ops/s) | **32,897** | 15,657 | 13,306 | 18,866 |
| upload 100 MB file, multipart (MB/s) | **2,261** | 1,615 | 1,473 | 2,150 |
| download 100 MB to a file (MB/s) | 2,499 | 2,467 | 1,407 | **5,494** |
| list 2,000 keys (keys/s) | **58,387** | 50,636 | 44,984 | 58,010 |

## CPU time per operation (ms, lower is better) and peak memory

CPU is user+sys of the whole process minus its own `startup` run; memory is the peak resident size.

| Workload | suraes | aws-sdk-go-v2 | minio-go | aws-sdk-s3 (Rust) |
|---|---:|---:|---:|---:|
| PUT 4 KB, 1 task | **0.020** | 0.080 | 0.080 | 0.045 |
| GET 4 KB, 1 task | **0.020** | 0.080 | 0.075 | 0.050 |
| PUT 4 KB, 32 tasks | **0.044** | 0.181 | 0.143 | 0.099 |
| GET 4 KB, 32 tasks | **0.036** | 0.216 | 0.177 | 0.132 |
| upload 100 MB file, multipart (ms per run) | **20** | 100 | 120 | 70 |
| download 100 MB to a file (ms per run) | **30** | 110 | 80 | 80 |
| list 2,000 keys | 0.001 | 0.004 | 0.006 | **0.000** |
| peak memory, MB (smallest / largest workload) | 2 / 30 | 15 / 25 | 14 / 27 | 16 / 212 |
