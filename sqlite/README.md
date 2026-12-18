<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-sqlite-dark.svg?v=3">
  <img alt="suraes + SQLite" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-sqlite-light.svg?v=3" width="100%">
</picture>
</p>

<p align="center">
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/sqlite-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/libsqlite3-loaded%20at%20run%20time-0e1512?style=flat-square">
  <img alt="no headers" src="https://img.shields.io/badge/sqlite3.h-not%20needed-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

<h3 align="center">SQLite for suraes, with nothing to install at build time.</h3>

<p align="center">
  Rows into your structs, prepared statements kept for you, transactions with savepoints, migrations,<br>
  functions written in suraes, backups, and a pool for tasks. It loads the system's <code>libsqlite3</code><br>
  with <code>dlopen</code>: no header, no development package, no linking.
</p>

<p align="center">
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#what-it-does">Features</a> ·
  <a href="#guides">Guides</a> ·
  <a href="#limits">Limits</a> ·
  <a href="bench/">Run the benchmarks</a>
</p>

## Benchmarks

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/bench-sqlite-dark.svg?v=4">
  <img alt="pkg.sqlite against the fastest other client in each workload, macOS" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/bench-sqlite-light.svg?v=4" width="100%">
</picture>
</p>

The same eight workloads in every client, each in its library's usual way: the raw C API
(the floor), Rust (rusqlite 0.37), Go (mattn/go-sqlite3 1.14 and modernc.org/sqlite 1.64),
JavaScript (better-sqlite3 12.11 on Node.js 24), and Python 3.15's `sqlite3`. macOS 26 on an
Apple M5, in memory except where a file is needed (open, concurrent). Every client that can
use a system library uses the **same SQLite, Homebrew's 3.55.0** (`SURAES_SQLITE_LIB`
points this package at it), so the differences are the bindings'; better-sqlite3 (3.53.2) and
modernc (3.54.1) carry their own. Median of 7 runs that took turns; milliseconds, lower is
better; the checksums of every workload agree between clients.

| Workload | suraes | C<br><sub>raw API</sub> | Rust<br><sub>rusqlite</sub> | Go<br><sub>mattn</sub> | JavaScript<br><sub>better-sqlite3</sub> | Python<br><sub>sqlite3</sub> | Go<br><sub>modernc</sub> |
|---|---|---|---|---|---|---|---|
| point: 100,000 lookups by key, prepared | 45.3 | **40.0** | 43.8 | 104 | 66.6 | — | 130 |
| point-sql: the same, SQL on each call | 47.2 | — | **43.9** | — | — | 105 | — |
| insert: 100,000 rows, one transaction, prepared | 20.3 | **18.3** | 20.2 | 55.5 | 38.1 | — | 64.0 |
| insert-sql: the same, SQL on each call | **23.4** | — | 25.7 | — | — | 51.9 | — |
| batch: 100,000 rows, bulk helper | **25.0** | — | — | — | — | 37.4 | — |
| scan: 1,000,000 rows, every column | 79.4 | **41.2** | 80.1 | 260 | 355 | 314 | 171 |
| structs: 1,000,000 rows into structs | 114 | **59.6** | 130 | 263 | 421 | 618 | 173 |
| aggregate: group by over 1,000,000 rows | 193 | 186 | 186 | **177** | 189 | 194 | 337 |
| open: 2,000 opens, one read each | 66.4 | **65.4** | 65.9 | 97.2 | 73.1 | 74.1 | 93.3 |
| concurrent: 8 readers × 25,000 lookups | 546 | 543 | 550 | 596 | **355** | 9242 | 652 |

**prepared** is a statement prepared once and driven by hand (suraes: `db.prepare(sql)`, a
`Statement`); **SQL on each call** passes the SQL every time and lets the connection's cache find
the statement (suraes `queryRow` and `execute`, rusqlite `prepare_cached`, Python `execute`, which
has no other way). The other rows are `executeMany`, `queryEach`, `queryAs` and a `Pool`; the
batch row compares with Python's `executemany`, the only other bulk helper here.

What this shows:

- **SQLite is most of the time.** `aggregate` is SQLite alone: 177–194 ms in every
  client (modernc, which translated SQLite to Go, takes 337). A point lookup costs
  about 400 ns in SQLite itself (the C API: 40 ms for 100,000).
- **Level with rusqlite, ahead on rows into structs.** Against rusqlite: rows into structs 12%
  ahead, inserts by SQL 9% ahead, prepared inserts, scans, opening and the pool within 1%, lookups
  3% (prepared) and 7% (by SQL) behind. Two runs of one program on this machine differ by about as
  much: a quieter run had `queryRow` at 42.5 ms against rusqlite's 44.0. Against the raw C API a
  prepared lookup costs 1.13× and an insert 1.11×.
- **The SQL-on-each-call methods cost little more than a prepared statement:** `queryRow` 1.04×,
  `execute` 1.15×. A row of up to four columns is kept in the row itself, with no list of
  values.
- **Reading strings costs an allocation**, as in Rust, and the C loop does not make one: scans and
  structs take 1.9× the C floor in suraes, and 0.99× and 0.88× rusqlite.
- **Go, JavaScript and Python** take 1.5–5.4× as long as suraes on lookups, inserts, scans and
  structs (cgo and the interpreters cost more per call than SQLite does per row); opening a
  database takes 1.0–1.5× as long, and the pool of Go and modernc 1.1–1.2×.
- **better-sqlite3 wins `concurrent` because of its SQLite build, not its binding:** it compiles SQLite
  with a 16 MB page cache and no memory statistics. The same C program, and this package, against
  *that* build (compiled here from its source with its defines) take 349 and 356 ms, as Node does
  (343), runs differing by 3 to 4%; see [bench/RESULTS.md](bench/RESULTS.md). Python's 9.2 s is 8 threads
  sharing its interpreter lock.
- **`rusqlite-bundled` wins `scan` and `open` because of its SQLite build too (3.50.2):** on that same
  code compiled into a library, suraes scans in 69.1 ms against rusqlite's 72.5 and structs in 103 against
  116, and the lookups, `open` and the other rows are ties or ahead.
- **The lookups are a tie with rusqlite:** 15 runs in turns, median (best) in ms, `point` 44.8 (41.3)
  against 45.1 (41.6), `point-sql` 45.9 (42.4) against 46.6 (42.7), standard deviation 3 to 4 ms.

<details>
<summary><b>With the system's SQLite (macOS 3.51.0)</b></summary>

The same suraes program and the C one against `/usr/lib/libsqlite3.dylib`, which is what
`sqlite.open()` loads without a setting. Median of 7 runs:

| Workload | suraes | C |
|---|---|---|
| point, prepared | 45.9 | **42.2** |
| point-sql | **46.2** | — |
| insert, prepared | 24.6 | **23.6** |
| insert-sql | **26.5** | — |
| batch | **28.0** | — |
| scan | 69.6 | **40.1** |
| structs | 104 | **59.2** |
| aggregate | 190 | **185** |
| open | 74.6 | **72.5** |
| concurrent | **596** | 598 |

A prepared lookup costs 1.09× the C one here and an insert 1.04×: Apple's build runs a profiling
hook on each step, which is the same for every client and hides some of the difference.

</details>

To run them: `sh bench/run-macos.sh` (needs suraes, a C compiler, cargo, go, node, python3 and
Homebrew's `sqlite`); the method and the other tables are in [bench/RESULTS.md](bench/RESULTS.md).


## Install

```sh
suraes add sqlite            # or sqlite@0.1.0
```

With suraes 0.3, which cannot add by name yet:
`suraes add sqlite --git https://github.com/ilhamelmujib/suraes-packages.git --tag sqlite-v0.1.0 --dir sqlite`.

The package needs a `libsqlite3` **at run time**, not to build: macOS has one
(`/usr/lib/libsqlite3.dylib`); on Linux install it (`apt install libsqlite3-0`,
`apk add sqlite-libs`, `dnf install sqlite-libs`). A program that cannot find it gets an
error that says so, from `sqlite.open` (see [Which SQLite it uses](#which-sqlite-it-uses)).

## Quick start

```suraes
import pkg.sqlite

@derive(Record)
struct Todo {
    id: Int
    title: String
    done: Bool
}

fun main() -> Result[(), Error] {
    let db = sqlite.open("app.db")?
    db.migrate("migrations")?                    // 001_todo.up.sql, 002_….up.sql, …
    db.execute("insert into todo (title) values (?)", [sqlite.Value.text("write the docs")])?
    let todos: [Todo] = db.queryAs("select id, title, done from todo order by id")?
    for t in todos {
        print("{t.id} {t.title} {t.done}")
    }
    ok(())
}
```

`sqlite.open()` with no argument is a private database in memory. The `examples/` folder
has a to-do list (`todo.sur`), a bulk load (`bulk.sur`), tasks sharing a pool
(`workers.sur`), and a function written in suraes (`functions.sur`).

## What it does

- **Opening:** a file, `:memory:`, a temporary database, a URI; read-only or creating;
  `busyTimeout`; foreign keys on by default; `journalMode="wal"`, `synchronous`.
- **Queries:** `execute` (returns the rows changed), `query`, `queryEach` (streams, never keeps
  the rows), `queryRow`, `queryInt`/`queryText`/`queryValue`, `queryAs`/`queryOneAs` (into
  `@derive(Record)` structs, each field from the column of its name), `exec` (a script).
- **Parameters:** by position (`?`, `?1`) and by name (`:id`, `@id`, `$id`); `Int`, `Double`,
  `String`, `[UInt8]` blobs, `Bool`, and `NULL`.
- **Statements:** each is prepared once per connection and kept (up to `statementCache`,
  128 by default, the least recently used leaves first); `db.prepare(sql)` gives a
  `Statement` you bind, step and read yourself.
- **Transactions:** `deferred`, `immediate`, `exclusive`; nested ones are savepoints; an
  `err` rolls back; `executeMany` runs one statement for many rows in one transaction.
- **Migrations:** files (`001_create_users.up.sql` / `.down.sql`) or lists in the program,
  checksummed, each under the write lock, `-- no transaction` for `VACUUM` and friends.
- **Functions** written in suraes, called from SQL; **backups**, **blobs** read and written
  in pieces, **WAL** and **checkpoints**, a **query log**.
- **A pool:** one connection that writes, several that read, shared by tasks.
- **Errors** as an enum with SQLite's extended codes: `busy`, `locked`, `constraint`
  (`isUnique()`, `isForeignKey()`, …), `readonly`, and the others.

## Guides

### Opening a database

```suraes
let db = sqlite.open("app.db", journalMode="wal", busyTimeout=2.0)?     // creates it if needed
let ro = sqlite.open("app.db", readOnly=true)?
let uri = sqlite.open("file:app.db?mode=ro&immutable=1")?
let scratch = sqlite.open()?                                              // in memory
```

A connection closes itself when its last reference goes away (`db.close()` does it now).
A connection is used by one task at a time; give each task its own, or use a
[pool](#a-pool-for-tasks).

### Values and rows

SQLite is dynamically typed, so the typed reads check what they find. `row.int("id")?`
is an error for `NULL` (`column "id" holds NULL, not an integer`), for text, and for a
real that has a fraction; `row.text` accepts numbers (SQLite converts them); `row.double`
accepts integers. Read a column that may be `NULL` with `row.isNull("note")?` first, or
with `String?` in a struct. Text that is not valid UTF-8 comes back repaired (U+FFFD).

```suraes
let r = db.queryRow("select id, name, price, photo from item where id = ?", [sqlite.Value.int(7)])?
print(r.text("name")?, r.double("price")?, (r.blob("photo")?).count)
when r.value("price")? { … }     // sqlite.Value: null, bool, int, double, text, blob
```

`queryRow` returns the first row (or `err(.noRows)`), copied, so it stays valid;
`queryEach` hands out each row as it is read and the row is valid only inside the closure.

Dates have no type in SQLite: store them as ISO-8601 text (`datetime('now')`,
`strftime`) or as integers (Unix seconds), as the program prefers.

### Prepared statements

`execute`, `query` and the others look the SQL up in the connection's cache: a statement
that runs again is only bound and run. For a hot loop, a `Statement` skips the lookup and
the list of values:

```suraes
let st = db.prepare("insert into point (x, y) values (?, ?)")?
db.transaction { tx ->
    for p in points {
        st.bindInt(1, p.x)?
        st.bindInt(2, p.y)?
        let _ = st.step()?
        st.reset()?
    }
    ok(())
}?
```

### Transactions

```suraes
db.transaction(sqlite.TxMode.immediate) { tx ->     // BEGIN IMMEDIATE: takes the write lock now
    tx.execute("update account set balance = balance - ? where id = ?", [sqlite.Value.int(50), sqlite.Value.int(1)])?
    tx.execute("update account set balance = balance + ? where id = ?", [sqlite.Value.int(50), sqlite.Value.int(2)])?
    ok(())                                           // commits; an `err` would roll back
}?
```

Inside a transaction, `tx.transaction { … }` is a savepoint: its failure undoes only its
part. `begin`, `commit`, `rollback`, `savepoint`, `rollbackTo` and `release` are there for
control by hand. A `deferred` transaction that starts by reading can fail with `busy` when
it first writes; `immediate` cannot.

### Migrations

```suraes
let ran = db.migrate("migrations")?        // ["1_create_users", "2_add_email"]
```

Files named `001_create_users.up.sql`, with an optional `001_create_users.down.sql`. Each
runs in its own transaction, once; the table `suraes_migrations` keeps its number, name,
checksum and time, and a file changed after it was applied is an error.
`db.rollbackMigrations(steps=1)` runs the `down` files, `db.migrationStatus()` lists
them, and `db.migrateList([Migration(version=1, name="users", up="…", down="…")])`
carries the schema in the program. A first line of `-- no transaction` runs the file
outside one (`VACUUM`, `PRAGMA journal_mode`).

### A pool for tasks

```suraes
let db = sqlite.pool("app.db", readers=4)?
scope {
    for id in ids {
        spawn { db.execute("update item set seen = 1 where id = ?", [sqlite.Value.int(id)]) }
    }
}
let names: [Name] = db.queryAs("select name from item")?
```

The file is put in WAL mode; one connection writes (a task at a time, the others wait for
it without holding a thread) and `readers` connections only read, at the same time as the
writer. `read { db -> … }` and `write { db -> … }` give a closure the connection;
`transaction { … }` is an immediate transaction on the writer. A connection comes back as
it was taken: a transaction left open is rolled back and reported.

The waiting for a **lock of the database** (`busyTimeout`) holds its thread: SQLite waits
in C, where suraes cannot switch tasks. With WAL a reader never waits for the writer, and
the pool lets only one task write, so it comes up only when another *process* holds the
lock.

### Functions written in suraes

```suraes
db.createFunction("shout", 1, deterministic=true) { args ->
    when args[0] {
        .text(s) -> ok(sqlite.Value.text(s.uppercased()))
        else -> err("shout takes text")
    }
}?
let name = db.queryText("select shout(name) from person where id = 1")?
```

The closure gets the arguments as `[Value]` and returns a value or a message that fails
the statement. They are scalar functions of one connection (no aggregates, collations or
virtual tables yet).

### Backups, blobs, WAL

`db.backupTo("copy.db")` (SQLite's online backup: a consistent snapshot while the
database is used), `db.restoreFrom("copy.db")`, `db.vacuumInto("small.db")`;
`db.openBlob("file", "data", rowid)` reads a blob in pieces (`write=true` overwrites
bytes of one made with `zeroblob(n)`); `db.enableWal()`, `db.checkpoint(.truncate)`.

### Errors

```suraes
when db.execute("insert into user (email) values (?)", [sqlite.Value.text(email)]) {
    ok(_) -> print("welcome")
    err(e) -> if e.isUnique() { print("taken") } else { print(e.message()) }
}
```

`SqliteError` has `.busy`, `.locked`, `.constraint`, `.readonly`, `.open`, `.library`,
`.sqlite` (the rest: a syntax error, no such table, …), `.decode` (a value of the wrong type
or a missing column), `.noRows`, `.migration`, `.pool` and `.closed`. `e.code()` is
SQLite's result code (`19` constraint, `5` busy) and `e.extendedCode()` the extended one
(`2067` unique, `787` foreign key).

### The query log

`db.onQuery { e -> if e.seconds > 0.05 { print(e) } }` calls the function after each
statement, with its SQL, number of parameters, time, rows or error.

### Which SQLite it uses

On macOS `/usr/lib/libsqlite3.dylib` (in the system's library cache, so it is not a file you
can see, but `dlopen` finds it), on Linux `libsqlite3.so.0` and then `libsqlite3.so`. To use
another, set `SURAES_SQLITE_LIB=/path/to/libsqlite3.dylib`, or pass
`sqlite.open(…, library="/path/…")`, to try a newer build (Homebrew's `sqlite`) or
one with extensions compiled in. `db.version()`, `db.libraryPath()` and
`sqlite.libraryVersion()` say which one is in use.

| System | `libsqlite3` | threading mode |
|---|---|---|
| macOS 26 (system) | 3.51.0 | multi-thread |
| Homebrew `sqlite` | 3.55.0 | serialized |
| Debian 12 `libsqlite3-0` | 3.40.1 | serialized |

Connections are opened without SQLite's own mutex (`SQLITE_OPEN_NOMUTEX`) and each is used by
one task at a time, which every threading mode but 0 allows. A library built single-threaded
(`SQLITE_THREADSAFE=0`, rare) cannot be shared by threads: `sqlite.pool` refuses it
(`db.threadMode()` says 0).

## Limits

- **macOS and Linux**; not Windows or WebAssembly (no `dlopen` there).
- **SQLite 3.20 or newer** (2017); the blob and checkpoint functions are optional.
- **Scalar functions only**: no aggregate or window functions, collations, virtual tables, hooks
  (`update_hook`, `progress_handler`, …), extension loading, or `sqlite3_serialize`.
- **A busy wait holds a thread** (see the pool above); `interrupt` stops a statement from another task.
- **No encryption** (SQLCipher is another library: `library=` can load it).
- A callback into suraes (a function) must not panic; return `err` instead.
- Text is exchanged as UTF-8; a database in UTF-16 works (SQLite converts).

## Why it is the speed it is

- **One library, loaded once.** `dlopen` and about 70 `dlsym` calls run the first time a program opens a
  database; later opens find the library again (a small table kept for the run).
- **Statements are kept.** Each connection keeps up to `statementCache` prepared statements, and the
  one that ran last is found without a lookup: a statement that runs again is only bound and run.
- **Rows are read where SQLite keeps them.** `queryEach` and `queryAs` read each value from the
  statement while the row is current: text with one allocation (ASCII text is checked a word at a
  time and copied), numbers with none.
- **No hidden work.** The query log, and the count of changed rows for a statement that is not an
  `insert`, `update` or `delete`, cost nothing when they are not asked for.

