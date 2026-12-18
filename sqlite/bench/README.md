# Benchmarks

The same workloads in every client: one program per client runs them all and prints
`name milliseconds checksum`; `compare.py` runs the programs in turns (one round each, as
many rounds as asked), takes the median of each workload, and refuses to compare when the
checksums differ. The results and the method are in [RESULTS.md](RESULTS.md).

| Client | Folder | SQLite |
|---|---|---|
| suraes (`pkg.sqlite`) | `suraes/` | the system's, or `SURAES_SQLITE_LIB` |
| C (the raw API) | `c/` | the one it is linked with |
| Rust (rusqlite) | `rust/` | the one `SQLITE3_LIB_DIR` names; `--features bundled`: its own |
| Go (mattn/go-sqlite3, modernc.org/sqlite) | `go/` | `-tags libsqlite3`: the system's; `-tags modernc`: translated to Go |
| JavaScript (better-sqlite3) | `node/` | its own |
| Python (sqlite3) | `python/` | the interpreter's |

`sh run-macos.sh [rounds]` builds them all and runs them (it needs suraes, a C compiler,
cargo, go, node and python3; `SQLITE_PREFIX` names the SQLite to link, Homebrew's by
default). `STEP=build` only builds and `STEP=run` only runs. `run-macos.sh` also compiles the SQLite of `rusqlite-bundled` (the `libsqlite3-sys` crate's amalgamation and flags) and
that of better-sqlite3 (its amalgamation and `deps/defines.gypi`) into libraries and runs suraes and C on each beside the client
that carries it, so that those clients are compared on the same SQLite code. `linux/run.sh` runs the
package's tests in Docker. `chart.py` redraws the banner and chart of the README.

The workloads, on `:memory:` unless said otherwise (a table `t` of 1,000,000 rows made by
SQLite itself, so every client starts from the same data):

- **point**: 100,000 lookups by primary key with one prepared statement (suraes `Statement`,
  rusqlite `Statement`, the C API, mattn's and modernc's `Stmt`, better-sqlite3's `stmt.get`); each
  reads an integer, a real and a text.
- **point-sql**: the same lookups, the SQL given on each call and the statement taken from the
  connection's cache (suraes `queryRow`, rusqlite `prepare_cached` + `query_row`, Python
  `execute`).
- **insert**: 100,000 rows into a table in one transaction with one prepared statement.
- **insert-sql**: the same, the SQL given on each call (suraes `execute`, rusqlite
  `prepare_cached` + `execute`, Python `execute`).
- **batch**: the same with the client's bulk helper (suraes `executeMany`, Python
  `executemany`; the others have none).
- **scan**: all 1,000,000 rows, every column read (integer, integer, real, text).
- **structs**: the same rows into a list of structs, the columns found by name where the
  client has that (rusqlite, Python's `Row`, better-sqlite3's objects, suraes's `queryAs`).
- **aggregate**: `group by` over the 1,000,000 rows: SQLite does the work.
- **open**: 2,000 times open a database file read-only, read one row, close.
- **scan**, **point** and **aggregate** in the C program read an integer, a real and, for text, only its
  *length in bytes* (`sqlite3_column_bytes`). The suraes program does the same: `getInt`, `getDouble` and
  `getTextLength` (or `textLengthAt(k)?`), which check the column's type, with no `String` made; the
  other clients read the string their API returns. **structs** makes the text in every client (C: `strdup`).
- **concurrent**: a WAL file; 8 readers at the same time, each doing 25,000 lookups on a
  connection of its own, opened inside the timing (suraes: a `Pool` and tasks; Rust and C: threads; Go: a
  `database/sql` pool and goroutines; Node: worker threads; Python: threads).

The `suraes` program's pool maps the file for its readers (`PRAGMA mmap_size`, 256 MiB: the package's default,
`mmapSize=`), which no other client does unless it is told to; `SQLITE_BENCH_MMAP=0` makes the suraes
program read the way SQLite does by default, and `SQLITE_BENCH_MMAP=<bytes>` makes the C program map the
file too, so that the three can be compared (RESULTS.md has them side by side).
