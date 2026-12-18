# Results

Fri Dec 18 11:29:03 2026 · Apple M5 · `Darwin Marias-MacBook-Air.local 25.6.0 Darwin Kernel Version 25.6.0: Fri Jul 31 19:16:20 PDT 2026; root:xnu-12377.161.14~5/RELEASE_ARM64_T8142 arm64`

Median of 5 runs of each cell, after one run that is not counted. Calls a second, higher is better;
start-up in milliseconds and peak memory in MB, lower is better. The driver (`bench/driver`) is one program for every server.

## Protocol 2026-07-28 (modern)

| calls a second | suraes | rust | go | typescript | python |
|---|---:|---:|---:|---:|---:|
| stdio sequential | **44,994** | 31,231 | 26,945 | 34,887 | 2,324 |
| stdio pipelined | **132,191** | 37,159 | 53,113 | 67,367 | 3,302 |
| stdio pipelined, 10 KB | **82,039** | 33,490 | 34,660 | 42,783 | 3,259 |
| http sequential | **23,230** | 13,926 | 12,623 | 5,931 | 2,407 |
| http 16 connections | **96,842** | 60,448 | 20,058 | 8,011 | 3,955 |
| http 16 connections, 10 KB | **38,850** | 34,655 | 13,387 | 6,542 | 3,727 |
| start to first answer (ms) | 2 | 2 | 4 | 72 | 231 |
| peak memory, stdio pipelined (MB) | 10 | 5 | 21 | 230 | 74 |

## Protocol 2025-11-25 (legacy, with `initialize`)

| calls a second | suraes | rust | go | typescript | python |
|---|---:|---:|---:|---:|---:|
| stdio sequential | **51,908** | 30,973 | 31,627 | 42,050 | 2,421 |
| stdio pipelined | **138,196** | 28,599 | 60,607 | 86,000 | 3,533 |
| stdio pipelined, 10 KB | **82,464** | 29,602 | 35,293 | 43,903 | 3,427 |
| http sequential | **24,200** | 8,506 | 12,013 | 4,775 | 1,385 |
| http 16 connections | **100,724** | 2,788 | 57,056 | 8,072 | 2,189 |
| http 16 connections, 10 KB | **40,546** | 8,037 | 19,486 | 6,581 | 1,910 |
| start to first answer (ms) | 2 | 2 | 4 | 78 | 260 |
| peak memory, stdio pipelined (MB) | 6 | 5 | 22 | 171 | 73 |

