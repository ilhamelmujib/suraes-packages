# Results

Best of the runs; PostgreSQL 18 with pgvector 1.0 in Docker and the client on one machine (loopback). The server's work is not in the CPU column: only the client's process.

| Workload | suraes pgvector | pgvector-go (pgx) | pgvector-rust (tokio-postgres) |
|---|---:|---:|---:|
| insert a 1536-d vector, one at a time (rows/s) | 4,399 | **4,403** | 4,098 |
| insert a 1536-d vector from 16 tasks (rows/s) | 18,487 | 18,119 | **19,903** |
| COPY 50,000 rows of 768-d vectors (rows/s) | **91,624** | 90,016 | 80,782 |
| read 50,000 rows of 768-d vectors (rows/s) | **97,689** | 90,826 | 89,084 |
| nearest 10 of 100,000 (HNSW, cosine), one at a time (queries/s) | **1,360** | 1,327 | 1,314 |
| nearest 10 of 100,000 from 16 tasks (queries/s) | **7,544** | 7,368 | 6,789 |
| encode a 1536-d vector, no server (vectors/s) | 342,466 | **1,311,046** | 906,331 |
| decode a 1536-d vector, no server (vectors/s) | 339,859 | 361,801 | **1,699,813** |

## Latency (µs, lower is better)

| | suraes pgvector | pgvector-go (pgx) | pgvector-rust (tokio-postgres) |
|---|---:|---:|---:|
| insert, one at a time, p50 | 217 | **215** | 230 |
| insert, one at a time, p99 | 357 | **333** | 430 |
| insert from 16 tasks, p50 | 709 | 756 | **700** |
| insert from 16 tasks, p99 | 3,789 | 2,947 | **2,762** |
| search, one at a time, p50 | **714** | 731 | 742 |
| search, one at a time, p99 | **1,008** | 1,037 | 1,045 |
| search from 16 tasks, p50 | **1,878** | 1,886 | 2,053 |
| search from 16 tasks, p99 | **4,738** | 4,851 | 5,373 |

## Client CPU time per operation (µs, lower is better) and peak memory

CPU is user+sys of the client's process divided by the rows, queries or vectors; memory is its peak resident size.

| Workload | suraes pgvector | pgvector-go (pgx) | pgvector-rust (tokio-postgres) |
|---|---:|---:|---:|
| insert1 | 206.0 | 38.0 | **28.0** |
| insert16 | 27.5 | 55.0 | **20.0** |
| copy | **3.0** | 4.6 | 8.0 |
| read | 35.4 | **9.6** | 13.0 |
| knn | **15.0** | 55.0 | 45.0 |
| knn16 | 27.5 | 42.5 | **25.0** |
| encode | 2.5 | **0.5** | 1.0 |
| decode | 2.5 | 2.5 | **0.5** |
| peak memory, read (MB) | **5** | 19 | 7 |
| peak memory, copy (MB) | **2** | 20 | 7 |
| peak memory, insert16 (MB) | 30 | 21 | **8** |
| peak memory, knn16 (MB) | 27 | 21 | **8** |
| binary size (MB) | 1.3 | 13.8 | 1.3 |
