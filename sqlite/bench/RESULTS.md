# Results

Median of 7 runs of each program, which took turns (`compare.py`: one run of each client, then again), on
an Apple M5 (macOS 26.6, on AC power) shared with other work, so a figure is good to a few percent and
two runs of the same program differ by more than that. Milliseconds; lower is better. The checksum of each
workload (a sum over what was read) is the same in every client, or `compare.py` prints no table.

The workloads are described in [README.md](README.md). Every program runs all of them once and
prints the time of each; the data (a table of 1,000,000 rows) is made by SQLite itself in every client.

## The clients

- suraes: `pkg.sqlite` 0.1.0, suraes 0.4.0-dev; a `Statement` for point and insert, `queryRow`/`execute`
  for point-sql and insert-sql, `executeMany` for batch, `queryEach` for scan and aggregate, `queryAs` for
  structs, a `Pool` of 8 readers for concurrent.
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

| workload | suraes | c | rusqlite | go-mattn | python | node | rusqlite-bundled | go-modernc |
|---|---|---|---|---|---|---|---|---|
| point | 45.3 | **40.0** | 43.8 | 104.4 | — | 66.6 | 43.6 | 130.2 |
| point-sql | 47.2 | — | **43.9** | — | 104.8 | — | 44.1 | — |
| insert | 20.3 | **18.3** | 20.2 | 55.5 | — | 38.1 | 19.5 | 64.0 |
| insert-sql | **23.4** | — | 25.7 | — | 51.9 | — | 25.0 | — |
| batch | **25.0** | — | — | — | 37.4 | — | — | — |
| scan | 79.4 | **41.2** | 80.1 | 260.1 | 313.6 | 354.8 | 73.4 | 170.5 |
| structs | 114.3 | **59.6** | 130.4 | 263.4 | 617.7 | 421.3 | 118.0 | 172.5 |
| aggregate | 192.9 | 186.0 | 186.4 | **177.0** | 193.9 | 188.5 | 192.6 | 336.5 |
| open | 66.4 | 65.4 | 65.9 | 97.2 | 74.1 | 73.1 | **62.4** | 93.3 |
| concurrent | 545.7 | 542.6 | 549.7 | 595.6 | 9241.8 | **354.7** | 825.3 | 652.4 |

Notes:

- `point-sql` and `insert-sql` are in the clients whose library keeps a cache of statements by SQL
  (suraes, rusqlite, Python); Python has only those, so its `point` and `insert` are empty. The
  `batch` row has a second client, Python's `executemany`; the others have no bulk helper.
- The machine's load went from 1.8 to 4.1 during this run (a browser on the same machine), so a few
  percent either way is noise: an earlier, quieter run had suraes at 42.5 ms against rusqlite's 44.0
  on point-sql.
- `aggregate` is SQLite working alone; whatever differs there is noise or the SQLite build.
- `concurrent`: node's worker threads run its SQLite, which is compiled with `SQLITE_DEFAULT_CACHE_SIZE=-16000`
  (16 MB of page cache a connection, SQLite's default is 2 MB) and `SQLITE_DEFAULT_MEMSTATUS=0`; the
  next section shows it is the build and not the binding.

## The system's SQLite (macOS 3.51.0)

suraes loading `/usr/lib/libsqlite3.dylib`, the default, against the C program linked to it:

| workload | suraes-system | c-system |
|---|---|---|
| point | 45.9 | **42.2** |
| point-sql | **46.2** | — |
| insert | 24.6 | **23.6** |
| insert-sql | **26.5** | — |
| batch | **28.0** | — |
| scan | 69.6 | **40.1** |
| structs | 104.3 | **59.2** |
| aggregate | 189.6 | **184.9** |
| open | 74.6 | **72.5** |
| concurrent | **596.2** | 598.3 |

## The same SQLite build as better-sqlite3's

`libsqlite3-bb.dylib` was compiled from the SQLite source that better-sqlite3 ships
(`deps/sqlite3/sqlite3.c`) with the defines of its `deps/defines.gypi`, and the C program and this
package were run against it, beside better-sqlite3 itself. Median of 3 runs, from an earlier version of
the package (before the main table above; it was not run again):

| workload | suraes-bb | c-bb | node |
|---|---|---|---|
| point | 55.1 | **36.2** | 59.1 |
| scan | 77.0 | **38.4** | 372.1 |
| open | 59.0 | **51.4** | 71.7 |
| concurrent | 346.4 | 373.4 | **338.7** |

With the same build, the raw C API, suraes and better-sqlite3 take the same time to read from 8 threads:
the difference in the main table is the build's, not the binding's.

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
