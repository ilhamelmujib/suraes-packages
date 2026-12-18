# Results

Median of 7 runs of each program, which took turns (`compare.py`: one run of each client, then again), on
an Apple M5 (macOS 26.6, on AC power) shared with other work (load average 3 to 5 during these runs), so a
figure is good to 5% or so and two runs of the same program differ by more than that; the same programs
taken again an hour earlier, on a busier machine, moved every row by 5 to 10% with the order unchanged. Milliseconds; lower is better. The checksum of each
workload (a sum over what was read) is the same in every client, or `compare.py` prints no table.

The workloads are described in [README.md](README.md). Every program runs all of them once and
prints the time of each; the data (a table of 1,000,000 rows) is made by SQLite itself in every client.

## The clients

- suraes: `pkg.sqlite` 0.1.0, suraes 0.4.0-dev; a `Statement` for point and insert (read with
  `getInt`/`getDouble`/`getTextLength`), `queryRow`/`execute` for point-sql and insert-sql, `executeMany` for
  batch, `queryEach` for scan and aggregate, `queryAs` for structs, a `Pool` of 8 readers (which map the
  file, by default) for concurrent.
- c: Apple clang 21 `-O2`, the raw `sqlite3_*` API with prepared statements.
- rusqlite 0.37 (libsqlite3-sys 0.35, rustc 1.98), a `Statement` for point and insert, `prepare_cached` on
  each call for point-sql and insert-sql, `row.get("name")` for
  structs; `rusqlite-bundled` is the same with the `bundled` feature (its own SQLite 3.50.2, compiled by the
  crate's build script).
- go-mattn: mattn/go-sqlite3 1.14.55 (cgo, `-tags libsqlite3`), Go 1.27.5, `database/sql` with prepared
  statements; go-modernc: modernc.org/sqlite 1.64.0 (SQLite translated to Go, 3.54.1).
- node: better-sqlite3 12.11.1 on Node.js 24.22.1 (its own SQLite 3.53.2; `stmt.get`, `iterate`, `all`;
  worker threads for concurrent).
- python: Python 3.15.3 `sqlite3` module (linked to Homebrew's SQLite), `execute` (point-sql and
  insert-sql: the module has no prepared statement of its own) and `executemany`,
  `sqlite3.Row` for structs; threads for concurrent.

## SQLite 3.55.0 (Homebrew) for every client that can choose

| client | SQLite |
|---|---|
| suraes, c, rusqlite, go-mattn, python | 3.55.0 (Homebrew's `sqlite`; threading mode: serialized) |
| node (better-sqlite3) | 3.53.2, its own build |
| rusqlite-bundled | 3.50.2, its own build |
| go-modernc | 3.54.1, translated to Go |

| workload | suraes | c | rusqlite | go-mattn | python | node | rusqlite-bundled | go-modernc (earlier run) |
|---|---|---|---|---|---|---|---|---|
| point | 45.7 | **40.3** | 48.2 | 110.5 | — | 69.1 | 46.9 | 130.2 |
| point-sql | **48.6** | — | 48.8 | — | 108.8 | — | 49.9 | — |
| insert | 21.1 | **20.0** | 22.4 | 59.9 | — | 39.7 | 21.8 | 64.0 |
| insert-sql | **25.0** | — | 27.9 | — | 56.5 | — | 27.5 | — |
| batch | **25.5** | — | — | — | 41.6 | — | — | — |
| scan | 49.2 | **45.2** | 87.3 | 293.5 | 340.8 | 375.9 | 78.9 | 170.5 |
| structs | 78.6 | **64.6** | 140.7 | 289.4 | 672.9 | 418.9 | 125.2 | 172.5 |
| aggregate | 155.8 | **153.0** | 155.7 | 158.6 | 156.0 | 155.1 | 160.3 | 336.5 |
| open | 68.5 | 67.4 | 69.9 | 94.5 | 76.6 | 75.0 | **63.6** | 93.3 |
| concurrent | **249.6** | 551.2 | 555.4 | 663.7 | 9900.0 | 354.7 | 936.7 | 652.4 |

Against every client that is not the raw C API, `pkg.sqlite` is first or level in every workload except
`open` against `rusqlite-bundled` (SQLite's own build, see below); against the raw C API it is **not** first in
`point` (1.1×), `insert` (1.05×), `scan` (1.09×), `structs` (1.2×) and `open` (1.02×), is level in `aggregate`
(SQLite alone), and ahead in `concurrent` because the pool maps the file (next section). The gap to C is the
cost of a call through the language (a guard around each call into C, the result of every accessor handed
back in memory, a reference count on the row for the closure) and of an allocated, reference-counted `String`
where C reads the bytes in place; `sample` puts 55% to 70% of `scan` in `sqlite3VdbeExec`, which is the same
code in both. The go-modernc column is from the earlier run of this page (a program of that client did not finish
in this one: `database is locked`, with the machine loaded); the other seven columns are from one run.

Notes:

- `point-sql` and `insert-sql` are in the clients whose library keeps a cache of statements by SQL
  (suraes, rusqlite, Python); Python has only those, so its `point` and `insert` are empty. The
  `batch` row has a second client, Python's `executemany`; the others have no bulk helper.
- The suraes program reads with `Row.getInt`, `getDouble` and `getTextLength` in `point`, `scan` and
  `aggregate`, and `textLengthAt` in `point-sql` (the length of the text in bytes, as the C program reads
  `sqlite3_column_bytes`, with no `String` made); the type is checked in every one (a text where an
  integer is read gives an error), as the checked `intAt(0)?` does. See "What changed" below.
- `aggregate` is SQLite working alone; whatever differs there is noise or the SQLite build.
- `concurrent` (the pool maps the file): see the next section.
- The tables below the first are from the same run: suraes and C against the other SQLite builds.

## `concurrent`: the pool maps the file

`sqlite.pool` gives each reader `PRAGMA mmap_size = 268435456` (`mmapSize=` changes it, 0 turns it off): a
read takes the page from the mapping and not from a system call. The C program does not do this unless asked
(`SQLITE_BENCH_MMAP=<bytes>`; the suraes program: `SQLITE_BENCH_MMAP=0` for none). Median of 7 runs, taken
in turns:

| workload | suraes (pool, mapped, the default) | suraes (`mmapSize=0`) | c | c (mapped) |
|---|---|---|---|---|
| concurrent | **255.3** | 595.9 | 598.3 | 259.9 |

So the win over every other client in `concurrent` is the pool's default and not a faster binding: the same C
program with the same pragma takes the same time (259.9 against 255.3), and this package with the pragma
turned off takes the same time as C without it. Better-sqlite3's 355 ms is a different thing again (its
SQLite build has a 16 MB page cache; see the section on its build). The mapping has the usual caveat of
`mmap_size` (SQLite's documentation): a program that truncates the file while another reads it can fault;
`mmapSize=0` is for that case.

## What changed in the package for these numbers

- `Row.intAt`, `doubleAt`, `textAt` (and with them `queryAs`, `queryRow`) read a result value where
  SQLite keeps it: one `sqlite3_column_value` a row, then the flags and the value are read in place.
  `sqlite3_value`'s layout is not part of SQLite's interface, so when a library is loaded the package runs a
  query with a value of each kind and checks the layout field by field against what the functions of the
  interface return (Homebrew's 3.55.0, Apple's 3.51.0 and better-sqlite3's 3.53.2 pass); a library that does
  not match is read through its functions as before. Before, each column took two to four C calls.
- `Row.getInt`/`getDouble`/`getText`/`getTextLength`: no `Result` to build and check for each value; the
  first error (a column of another type, a missing column) is kept and returned by `queryEach` when the
  closure is done with the row (`Statement.step` and `reset` for a statement's row, `Row.error()`).
- `Row.textLengthAt`: a text's length in bytes, with no `String`.
- `queryAs` finds each field's column once for the statement and reads the rows in its own loop, without a
  closure call a row.
- Instructions retired (`/usr/bin/time -l`, which does not move with the load) for 1,000,000 rows /
  100,000 lookups: scan 1,239 M (C: 1,082 M, 820 M of them SQLite's own `step`), structs 2,098 M → 1,962 M
  with the field cache and the loop of `queryAs` (C: 1,566 M), point-sql 706 M → 666 M with the in-place read
  in `queryRow`, prepared lookups 459 M (C: 422 M), 100,000 inserts 518 M (C: 459 M). The version of this page
  before these changes (`scan` 79.4 ms, `structs` 114) read each column with a call for its type and another
  for its value.

## The system's SQLite (macOS 3.51.0)

suraes loading `/usr/lib/libsqlite3.dylib`, the default, against the C program linked to it (the same run):

| workload | suraes-system | c-system |
|---|---|---|
| point | 47.2 | **45.6** |
| point-sql | **51.7** | — |
| insert | 26.4 | **25.9** |
| insert-sql | **29.5** | — |
| batch | **31.2** | — |
| scan | 51.5 | **44.0** |
| structs | 80.5 | **63.8** |
| aggregate | **168.1** | 170.9 |
| open | 82.5 | **79.7** |
| concurrent | **216.5** | 648.0 |

## The same SQLite build as better-sqlite3's

`run-macos.sh` compiles the SQLite source that better-sqlite3 ships (`deps/sqlite3/sqlite3.c`) with
the defines of its `deps/defines.gypi` (`-O3`) into a library, and runs this package and the C program
against it, beside better-sqlite3 itself (which is not moved: it has that build inside). Median of 7
runs, load average 3 to 5:

| workload | suraes-node-lib | c-node-lib | node |
|---|---|---|---|
| point | 47.0 | **42.6** | 68.6 |
| point-sql | **52.5** | — | — |
| insert | 21.3 | **19.3** | 39.9 |
| insert-sql | **24.0** | — | — |
| batch | **25.2** | — | — |
| scan | 48.7 | **42.5** | 398.1 |
| structs | 76.7 | **63.4** | 431.7 |
| aggregate | 164.8 | **159.6** | 163.8 |
| open | 59.5 | **58.3** | 81.0 |
| concurrent | **210.8** | 374.5 | 368.8 |

Without the mapping, the same C program, this package (`mmapSize=0`) and better-sqlite3 took the same time
to read from 8 threads on this build (349, 356 and 343 ms in an earlier run, which differed by 3 to 4%), and
the same C program 543 ms on Homebrew's build: the difference between those two was the build's (a 16 MB
page cache and no memory statistics in better-sqlite3's), not the binding's. With the pool's default
mapping suraes reads faster than both (210.8 ms against 368.8), and so does C with the same pragma
(`concurrent` table above). (A larger page cache for the pool's readers was tried too: `PRAGMA cache_size =
-16384` on each reader made `concurrent` slower on Homebrew's build, 617 ms against 580 ms, because the
lookups touch each page once; `sqlite3_config(SQLITE_CONFIG_MEMSTATUS, 0)` in the C program changed
nothing, 544 against 548 ms. The mapping, 598 → 256 ms, is what the lookups needed.)

## The same SQLite build as rusqlite-bundled's

The same was done for the SQLite of the `libsqlite3-sys` crate that `rusqlite-bundled` compiles (3.50.2,
the crate's flags, `-O3`), so that suraes, C and rusqlite-bundled run the same SQLite code. Median of 7
runs, load average 3 to 5:

| workload | suraes-bundled-lib | c-bundled-lib | rusqlite-bundled |
|---|---|---|---|
| point | 47.6 | **42.1** | 51.0 |
| point-sql | **52.8** | — | 55.0 |
| insert | 20.9 | **19.6** | 23.1 |
| insert-sql | **24.1** | — | 29.4 |
| batch | **25.0** | — | — |
| scan | 47.3 | **41.5** | 85.2 |
| structs | 76.1 | **60.9** | 130.9 |
| aggregate | 161.1 | **159.9** | 164.8 |
| open | 69.0 | **66.2** | 69.0 |
| concurrent | **252.6** | 1249.8 | 1135.0 |

On the same code suraes is ahead of rusqlite in every workload but `open`, where they are level; the
`open` of the main table (suraes 68.5, rusqlite-bundled 63.6) is the 3.50.2 build being faster at opening
files than 3.55.0 (C on the two builds: 67.4 and 66.2, run to run 3% apart), and not the binding.

## Noise in the lookups

(Taken before the changes above; the lookups of the main table are in the same range.) One run of each, taken in turns 15 times (`python3` over the three programs, under the lock, load average
2 to 4): median (best, standard deviation), milliseconds.

| workload | suraes | rusqlite | rusqlite-bundled | c |
|---|---|---|---|---|
| point | 44.8 (41.3, 2.9) | 45.1 (41.6, 2.9) | 44.5 (41.1, 2.8) | 40.1 (37.5, 4.7) |
| point-sql | 45.9 (42.4, 4.3) | 46.6 (42.7, 3.2) | 45.5 (42.5, 2.1) | — |
| insert | 19.3 (18.7, 0.8) | 20.5 (20.1, 0.7) | 20.0 (19.0, 0.7) | 18.2 (17.8, 0.9) |
| insert-sql | 22.6 (21.9, 1.0) | 26.2 (24.4, 0.9) | 25.9 (23.8, 1.2) | — |

The difference between suraes and rusqlite in `point` and `point-sql` (0.3 and 0.7 ms) is a quarter of
one standard deviation: the two are level, and the gap to the raw C API (about 4 ms, 35 ns a lookup:
the library calls the C program makes, with a call for the type of each column as well) is what a binding cannot take away. A
sampling profile of the lookup loop puts 85% of the time in SQLite (`sqlite3BtreeTableMoveto` alone 68%) and
the package's own code at 7%.

## Versions

- suraes: sqlite 3.55.0 from $(brew --prefix)/opt/sqlite/lib/libsqlite3.dylib
- c: sqlite 3.55.0
- rusqlite: sqlite 3.55.0
- go-mattn: sqlite 3.55.0 via mattn/go-sqlite3 (cgo, libsqlite3)
- python: sqlite 3.55.0 via sqlite3 (Python 3.15.3)
- node: sqlite 3.53.2 via better-sqlite3
- rusqlite-bundled: sqlite 3.50.2
- go-modernc: sqlite 3.54.1 via modernc.org/sqlite (pure Go)

and with the system's SQLite:

- suraes-system: sqlite 3.51.0 from /usr/lib/libsqlite3.dylib
- c-system: sqlite 3.51.0

## Reproducing

`sh run-macos.sh 7` builds and runs everything (`bench/README.md`). The macOS machine had the SQLite
3.55.0 of Homebrew installed (`brew install sqlite`).
