# Results

Fri Dec 18 15:58:15 2026 · Apple M5 · `Darwin Marias-MacBook-Air.local 25.6.0 Darwin Kernel Version 25.6.0: Fri Jul 31 19:16:20 PDT 2026; root:xnu-12377.161.14~5/RELEASE_ARM64_T8142 arm64`

Median of 5 runs of each cell, after one run that is not counted. Calls a second, higher is better;
start-up in milliseconds and peak memory in MB, lower is better. The driver (`bench/driver`) is one program for every server.

## Protocol 2026-07-28 (modern)

| calls a second | suraes | rust | go | typescript | python |
|---|---:|---:|---:|---:|---:|
| stdio sequential | **44,806** | 31,060 | 26,646 | 34,103 | 2,378 |
| stdio pipelined | **132,818** | 37,289 | 59,655 | 73,319 | 3,432 |
| stdio pipelined, 10 KB | **83,146** | 34,268 | 35,446 | 42,786 | 3,316 |
| http sequential | **23,581** | 13,982 | 12,630 | 5,967 | 2,456 |
| http 16 connections | **96,277** | 62,687 | 24,554 | 9,528 | 3,834 |
| http 16 connections, 10 KB | **38,667** | 35,271 | 15,137 | 7,573 | 3,781 |
| start to first answer (ms) | **2.0** | 2.2 | 4.1 | 69.6 | 226.9 |
| peak memory, stdio pipelined (MB) | **3.3** | 5.4 | 21.5 | 229.9 | 73.8 |

## Protocol 2025-11-25 (legacy, with `initialize`)

| calls a second | suraes | rust | go | typescript | python |
|---|---:|---:|---:|---:|---:|
| stdio sequential | **52,183** | 32,421 | 33,445 | 41,807 | 2,485 |
| stdio pipelined | **174,483** | 37,629 | 86,464 | 112,208 | 3,647 |
| stdio pipelined, 10 KB | **88,964** | 34,331 | 43,095 | 53,309 | 3,556 |
| http sequential | **25,236** | 9,267 | 17,742 | 6,187 | 1,572 |
| http 16 connections | **100,369** | 2,908 | 61,576 | 9,667 | 2,306 |
| http 16 connections, 10 KB | **40,567** | 8,537 | 21,957 | 7,763 | 2,005 |
| start to first answer (ms) | **1.9** | 2.2 | 4.1 | 71.9 | 232.7 |
| peak memory, stdio pipelined (MB) | 5.4 | **5.4** | 21.2 | 171.5 | 73.2 |

