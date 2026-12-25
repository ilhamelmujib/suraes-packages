# Results

Written by `run.py`; one thread, the best time of each workload.

## Compress, level 1 (MB/s, and how many times smaller)

| | log.txt | rows.json | code.txt | nums.bin |
|---|---:|---:|---:|---:|
| suraes zstd | 288 (4.93×) | 254 (4.38×) | 220 (3.46×) | 198 (3.52×) |
| libzstd 1.6.0 (C, through Rust's zstd crate) | 465 (4.93×) | 393 (4.38×) | 358 (3.46×) | 373 (3.52×) |
| klauspost/compress 1.21.0 (Go) | 339 (4.63×) | 309 (4.20×) | 253 (3.50×) | 352 (3.52×) |
| ruzstd 0.8.3 (Rust) | 113 (3.44×) | 101 (3.19×) | 78 (2.60×) | 98 (2.17×) |

## Compress, level 3 (MB/s, and how many times smaller)

| | log.txt | rows.json | code.txt | nums.bin |
|---|---:|---:|---:|---:|
| suraes zstd | 252 (4.74×) | 243 (4.50×) | 187 (3.87×) | 195 (3.53×) |
| libzstd 1.6.0 (C, through Rust's zstd crate) | 366 (4.80×) | 328 (4.56×) | 251 (3.91×) | 370 (3.53×) |
| klauspost/compress 1.21.0 (Go) | 296 (4.77×) | 280 (4.50×) | 227 (3.88×) | 300 (3.52×) |
| ruzstd 0.8.3 (Rust) |  |  |  |  |

## Decompress the frame of `zstd -3` (MB/s)

| | log.txt | rows.json | code.txt | nums.bin |
|---|---:|---:|---:|---:|
| suraes zstd | 1,007 | 1,006 | 845 | 828 |
| libzstd 1.6.0 (C, through Rust's zstd crate) | 1,278 | 1,220 | 1,002 | 1,193 |
| klauspost/compress 1.21.0 (Go) | 1,606 | 1,498 | 1,189 | 774 |
| ruzstd 0.8.3 (Rust) | 396 | 429 | 327 | 265 |

## 20,000 JSON messages of about 190 bytes, a frame each

| | compress, level 1 (messages/s) | level 3 | bytes of all frames (level 3) | decompress (messages/s) |
|---|---:|---:|---:|---:|
| suraes zstd | 148,291 | 141,724 | 3,131,117 | 318,056 |
| libzstd 1.6.0 (C, through Rust's zstd crate) | 247,097 | 234,452 | 3,177,757 | 497,184 |
| klauspost/compress 1.21.0 (Go) | 1,645,267 | 278,999 | 3,489,482 | 742,075 |
| ruzstd 0.8.3 (Rust) | 46,328 |  | 4,280,118 | 560,218 |
