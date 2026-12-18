# Results

Same workloads in six clients; each in its library's fastest usual way: prepared
statements (binary protocol), and `LOAD DATA LOCAL INFILE` for the bulk load. Median of
3 rounds, each round taking every program in turn, of the best of 5 runs; milliseconds,
lower is better. Every client has TLS off (`ssl-mode=disabled`), so that the comparison
is the protocol and the client, not the cipher.

Clients: suraes `pkg.mysql` 0.2.0; C: MariaDB Connector/C 3.3 (Linux) and libmysqlclient 26.7
(macOS, the one of the server's Homebrew package); Rust: `mysql` crate 26 (sync); Go: go-sql-driver
1.11; JavaScript: mysql2 3.14.1 on Node 22/24; Python: mysqlclient (C extension).

Workloads (`bench/*/`): point = 20,000 `select ? + 1`; rows = 10 × 100,000 rows read as
they arrive, the text column without a new string where the library can (suraes
`copyBytesAt` into one reused buffer, C the buffer it binds, Go `sql.RawBytes`, Rust the
row's value by reference; JavaScript and Python have no such way and make a string); rows-all = the same into structs; rows-named = the same, fields read by
column name (the text column, as in rows, without a new string where the library can); insert = 10,000 inserts in one transaction; batch = the same 10,000 inserts as 10 × 1,000: suraes pipelines each
thousand (statements sent while they are added, replies read while they go); the other
clients have no pipelining for MySQL and take one round trip each (the Rust crate's
`exec_batch` and Go's prepared statement included); load = 200,000 rows
by `LOAD DATA LOCAL INFILE`; pool-point/pool-rows = 16 tasks share 8 connections (Rust: `mysql_async`'s pool; Python: threads and a queue).

## Linux (arm64, Docker on an Apple M5, on AC power; MySQL 8.0.46 in a container beside the clients; data in memory, no flush)

Measured under the shared bench lock (no other timed run on the machine).

| workload | suraes | C | Rust | Go | JavaScript | Python |
|---|---|---|---|---|---|---|
| point | **340** | 629 | 750 | 659 | 829 | 738 |
| rows | 103 | 104 | **102** | 106 | 213 | 404 |
| rows-all | **107** | 127 | 110 | 110 | 237 | 383 |
| rows-named | 105 | 103 | **102** | 112 | 199 | 351 |
| insert | **194** | 340 | 407 | 366 | 441 | 428 |
| batch | **74.8** | 344 | 415 | 363 | 428 | 423 |
| load | 129 | 130 | 130 | **129** | 131 | 182 |

| pool workload | suraes | Rust | Go | JavaScript | Python |
|---|---|---|---|---|---|
| pool-point | **251** | 931 | 302 | 408 | 1668 |
| pool-rows | **46.2** | 130 | 52.9 | 79.7 | 192 |

## macOS (Apple M5 on AC power, battery charging at 37–42%; local mysqld 26.7 over TCP on 127.0.0.1, same settings)

Measured under the lock, on a quiet machine (`pmset -g batt`: AC Power). Third macOS run
of the day; see the note below on the second.

| workload | suraes | C | Rust | Go | JavaScript | Python |
|---|---|---|---|---|---|---|
| point | **234** | 344 | 344 | 376 | 518 | 379 |
| rows | **123** | 126 | 124 | 125 | 180 | 313 |
| rows-all | 126 | 132 | 133 | **125** | 204 | 386 |
| rows-named | 121 | **120** | 125 | 124 | 181 | 426 |
| insert | **153** | 219 | 218 | 228 | 299 | 269 |
| batch | **62.1** | 215 | 218 | 228 | 272 | 254 |
| load | 186 | 187 | 186 | **186** | 188 | 242 |

| pool workload | suraes | Rust | Go | JavaScript | Python |
|---|---|---|---|---|---|
| pool-point | **266** | 591 | 339 | 361 | 942 |
| pool-rows | 56.7 | 124 | **55.6** | 82.8 | 124 |

An earlier macOS run the same day, on battery and before the lock existed, gave point 228,
insert 150, batch 62.9, pool-point 202 and pool-rows 41.0 for this package (every other
client within about 5% of the table above, except Go and Rust in the pools: 254 / 470 and
43.5 / 94.1). A second run under the lock, taken while other programs were running on the
machine (load average above 3), was 10% slower for this package in rows, rows-all and
rows-named than libmysqlclient (138 / 124, 141 / 130, 132 / 121) and pool-point 258; it is
not used. The pool workloads on macOS move by 20–30% between runs of the same code
(pool-point 202, 258, 266; pool-rows 41.0, 51.9, 56.7), so only the ordering against the
Rust, JavaScript and Python pools is reliable there; the Go pool is close in pool-rows.

## What does not win, and why

- **rows, rows-all, rows-named, load** are level, within 1–3%, with the fastest client on
  each platform (on Linux the Rust crate is ahead by 1 ms in rows and 3 ms, 3%, in
  rows-named, and Go ties load; on macOS C is 1 ms ahead in rows-named and Go 1 ms in
  rows-all). These workloads move 100,000-row results or a file: the server takes about
  100 ms of the time, whatever the client; the clients' differences are inside the
  run-to-run noise (the same client moves by 3–5% between rounds). Where the client is
  the cost (point, insert, batch, Linux pools) this package is 1.15–4.6× ahead of the best
  other.
- macOS pool-rows is a tie with Go's pool (56.7 against 55.6).
- The macOS server (26.7) is not the Linux one (8.0); the two tables are not comparable
  with each other, only down each column.

## Reproducing

`sh linux/run.sh mysql:8.0 3` (Docker) and `sh run-macos.sh 3` (against a server of your
own); see [README.md](README.md).
