# Results

Best of the runs; PostgreSQL 18 in Docker and the client on one machine (loopback). The server's work is not in the CPU column: only the client's process.

| Workload | suraes jobs | River (Go) | apalis-postgres (Rust) |
|---|---:|---:|---:|
| insert one job at a time (jobs/s) | **3,863** | 1,283 | 1,116 |
| insert one job at a time from 16 tasks (jobs/s) | **15,736** | 7,325 | 3,530 |
| insert 100,000 jobs in batches of 1,000 (jobs/s) | **188,178** | 114,062 | 98,710 |
| work 50,000 waiting jobs, 100 at a time (jobs/s) | **49,699** | 42,083 | 6,771 |
| insert to start on an idle runner, p50 (µs, lower is better) | **694** | 2,188 | 2,832 |
| 4 tasks insert 40,000 jobs while 100 workers work them (jobs/s) | **4,964** | 2,967 | 2,132 |

## Latency (µs, lower is better)

| | suraes jobs | River (Go) | apalis-postgres (Rust) |
|---|---:|---:|---:|
| insert, one at a time, p50 | **250** | 716 | 867 |
| insert, one at a time, p99 | **396** | 1,301 | 1,538 |
| insert from 16 tasks, p50 | **868** | 2,125 | 4,454 |
| insert from 16 tasks, p99 | **2,196** | 3,662 | 6,520 |
| insert to start, p50 | **694** | 2,188 | 2,832 |
| insert to start, p99 | **2,335** | 28,416 | 7,306 |

## Client CPU time per job (µs, lower is better) and peak memory

CPU is user+sys of the client's process divided by the jobs; memory is its peak resident size.

| Workload | suraes jobs | River (Go) | apalis-postgres (Rust) |
|---|---:|---:|---:|
| insert1 | **16.0** | 114.0 | 102.0 |
| insert16 | **25.6** | 126.2 | 106.9 |
| insertMany | 1.1 | 3.6 | **0.5** |
| work | **7.8** | 21.6 | 17.4 |
| mixed | **70.0** | 182.8 | 135.2 |
| peak memory, work (MB) | 22 | 39 | **11** |
| peak memory, mixed (MB) | 24 | 27 | **10** |
| peak memory, insertMany (MB) | 11 | 22 | **10** |
| binary size (MB) | 1.4 | 15.5 | 4.1 |
