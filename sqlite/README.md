<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-sqlite-dark.svg?v=5">
  <img alt="Suraes + SQLite" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-sqlite-light.svg?v=5" width="100%">
</picture>
</p>

<p align="center">
  <a href="CHANGELOG.md"><img alt="version 0.5.0" src="https://img.shields.io/badge/sqlite-v0.5.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/libsqlite3-loaded%20at%20run%20time-0e1512?style=flat-square">
  <img alt="no headers" src="https://img.shields.io/badge/sqlite3.h-not%20needed-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

<h3 align="center">SQLite for Suraes, with nothing to install at build time.</h3>

<p align="center">
  Rows into your structs, prepared statements kept for you, transactions with savepoints, migrations,<br>
  functions written in Suraes, backups, and a pool for tasks. It loads the system's <code>libsqlite3</code><br>
  with <code>dlopen</code>: no header, no development package, no linking.
</p>

<p align="center">
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#what-it-does">Features</a> ·
  <a href="#guides">Guides</a> ·
  <a href="#in-a-browser">In a browser</a> ·
  <a href="#limits">Limits</a> ·
  <a href="bench/">Run the benchmarks</a>
</p>

## Benchmarks

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/bench-sqlite-dark.svg?v=7">
  <img alt="pkg.sqlite against the fastest other client in each workload, macOS" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/bench-sqlite-light.svg?v=7" width="100%">
</picture>
</p>

The same ten workloads in every client, each in its library's usual way: the raw C API
(the floor), Rust (rusqlite 0.37), Go (mattn/go-sqlite3 1.14 and modernc.org/sqlite 1.64),
JavaScript (better-sqlite3 12.11 on Node.js 24), and Python 3.15's `sqlite3`. macOS 26 on an
Apple M5, in memory except where a file is needed (open, concurrent). Every client that can
use a system library uses the **same SQLite, Homebrew's 3.55.0** (`SURAES_SQLITE_LIB`
points this package at it), so the differences are the bindings'; better-sqlite3 (3.53.2) and
modernc (3.54.1) carry their own. Median of 7 runs that took turns; milliseconds, lower is
better; the checksums of every workload agree between clients.

| Workload | Suraes | C<br><sub>raw API</sub> | Rust<br><sub>rusqlite</sub> | Go<br><sub>mattn</sub> | JavaScript<br><sub>better-sqlite3</sub> | Python<br><sub>sqlite3</sub> | Go<br><sub>modernc</sub> |
|---|---|---|---|---|---|---|---|
| point: 100,000 lookups by key, prepared | 45.7 | **40.3** | 48.2 | 110 | 69.1 | — | 130 |
| point-sql: the same, SQL on each call | **48.6** | — | 48.8 | — | — | 109 | — |
| insert: 100,000 rows, one transaction, prepared | 21.1 | **20.0** | 22.4 | 59.9 | 39.7 | — | 64.0 |
| insert-sql: the same, SQL on each call | **25.0** | — | 27.9 | — | — | 56.5 | — |
| batch: 100,000 rows, bulk helper | **25.5** | — | — | — | — | 41.6 | — |
| scan: 1,000,000 rows, every column | 49.2 | **45.2** | 87.3 | 294 | 376 | 341 | 171 |
| structs: 1,000,000 rows into structs | 78.6 | **64.6** | 141 | 289 | 419 | 673 | 173 |
| aggregate: group by over 1,000,000 rows | 156 | **153** | 156 | 159 | 155 | 156 | 337 |
| open: 2,000 opens, one read each | 68.5 | 67.4 | 69.9 | 94.5 | 75.0 | 76.6 | 93.3 |
| concurrent: 8 readers × 25,000 lookups | **250** | 551 | 555 | 664 | 355 | 9900 | 652 |

**prepared** is a statement prepared once and driven by hand (Suraes: `db.prepare(sql)`, a
`Statement`); **SQL on each call** passes the SQL every time and lets the connection's cache find
the statement (Suraes `queryRow` and `execute`, rusqlite `prepare_cached`, Python `execute`, which
has no other way). The other rows are `executeMany`, `queryEach`, `queryAs` and a `Pool`; the
batch row compares with Python's `executemany`, the only other bulk helper here.

What this shows:

- **First, or level, against every client but the raw C API**, in every workload but `open`, where
  rusqlite's bundled SQLite 3.50.2 (63.6 ms) opens files faster than 3.55 does for every client (C: 67.4;
  on that same build Suraes and rusqlite tie, 69.0 and 69.0). Rows into structs are 1.8× as fast as
  rusqlite, scans 1.8×, inserts by SQL 1.1×, prepared inserts and lookups 1.05–1.07×; `point-sql` and
  `aggregate` are ties (SQLite alone in `aggregate`: 153–160 ms in every client but modernc's 337).
- **The raw C API is faster in the loops that call it per value:** a prepared lookup takes 1.13× as long
  in Suraes, an insert 1.05×, a scan 1.09×, structs 1.2×, `open` 1.02×. Each call into C goes through a
  guard that the language puts around it, an accessor hands its `Result` back in memory, the row is
  reference-counted for the closure, and a `String` is an allocation where C reads bytes in place
  (`structs`); more than half of a scan is `sqlite3VdbeExec`, which is the same code in both. The values of
  a row are read where SQLite keeps them (one call a row, after a check at load time that the library's
  layout is the known one), which took `scan` from 79 to 49 ms and structs from 114 to 79.
- **`concurrent` is ahead of every client, C included, because the pool maps the file for its readers**
  (`mmapSize`, 256 MiB, a default you can turn off): the same C program with the same `mmap_size` pragma takes the same
  time (260 ms against 255), and this package with `mmapSize=0` takes the same time as C without it (596 and 598).
  better-sqlite3's 355 ms is its SQLite build (a 16 MB page cache); on that build the same pool reads in
  211 ms against its 369 (see [bench/RESULTS.md](bench/RESULTS.md)).
- **Go, JavaScript and Python** take 1.5–9× as long as Suraes on lookups, inserts, scans and structs
  (cgo and the interpreters cost more per call than SQLite does per row); opening a database takes
  1.1–1.4× as long, and the pool of Go 2.7×.
- **Two runs of one program differ by 5 to 10% on this shared machine**, more than some of the gaps above
  (the table is the median of 7 runs taken in turns, load average 3 to 5; the order of the rows did not change
  between runs). The instructions a program retires do not move with the load: scan 1,239 M against C's 1,082 M,
  structs 1,962 M against 1,566 M, prepared lookups 459 M against 422 M, inserts 518 M against 459 M.

<details>
<summary><b>With the system's SQLite (macOS 3.51.0)</b></summary>

The same Suraes program and the C one against `/usr/lib/libsqlite3.dylib`, which is what
`sqlite.open()` loads without a setting. Median of 7 runs:

| Workload | Suraes | C |
|---|---|---|
| point, prepared | 47.2 | **45.6** |
| point-sql | **51.7** | — |
| insert, prepared | 26.4 | **25.9** |
| insert-sql | **29.5** | — |
| batch | **31.2** | — |
| scan | 51.5 | **44.0** |
| structs | 80.5 | **63.8** |
| aggregate | **168** | 171 |
| open | 82.5 | **79.7** |
| concurrent | **217** | 648 |

A prepared lookup costs 1.03× the C one here and an insert 1.02×: Apple's build runs a profiling
hook on each step, which is the same for every client and hides some of the difference.

</details>

To run them: `sh bench/run-macos.sh` (needs Suraes, a C compiler, cargo, go, node, python3 and
Homebrew's `sqlite`); the method and the other tables are in [bench/RESULTS.md](bench/RESULTS.md).


## Install

```sh
suraes add sqlite            # or sqlite@0.5.1
```

With Suraes 0.3, which cannot add by name yet:
`suraes add sqlite --git https://github.com/ilhamelmujib/suraes-packages.git --tag sqlite-v0.2.0 --dir sqlite`.

sqlite 0.5 needs Suraes 0.7; with Suraes 0.6 use sqlite 0.4.0.

The package needs a `libsqlite3` **at run time**, not to build: macOS and iOS have one
(`/usr/lib/libsqlite3.dylib`); on Linux install it (`apt install libsqlite3-0`,
`apk add sqlite-libs`, `dnf install sqlite-libs`). On Android it uses the platform's own
SQLite, through its Java classes ([Android](#android)). A program that cannot find it gets an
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
(`workers.sur`), and a function written in Suraes (`functions.sur`).

## What it does

- **Opening:** a file, `:memory:`, a temporary database, a URI; read-only or creating;
  `busyTimeout`; foreign keys on by default; `journalMode="wal"`, `synchronous`.
- **Queries:** `execute` (returns the rows changed), `query`, `queryEach` (streams, never keeps
  the rows), `queryRow`, `queryInt`/`queryText`/`queryValue`, `queryAs`/`queryOneAs` (into
  `@derive(Record)` structs, each field from the column of its name), `exec` (a script).
- **Parameters:** by position (`?`, `?1`) and by name (`:id`, `@id`, `$id`); `Int`, `Double`,
  `String`, `[UInt8]` blobs, `Bool`, and `NULL`.
- **Rows:** read by name or position, each in the type you ask for (`intAt`, `doubleAt`,
  `textAt`, `blobAt`, `boolAt`, …: a column of another type is an error, not a silent
  conversion). For loops that read many values, `getInt`, `getDouble`, `getText` and
  `getTextLength` return the value itself and keep the first error for the end of the row,
  and `textLengthAt` gives a text's length in bytes without making a `String`.
- **Statements:** each is prepared once per connection and kept (up to `statementCache`,
  128 by default, the least recently used leaves first); `db.prepare(sql)` gives a
  `Statement` you bind, step and read yourself.
- **Transactions:** `deferred`, `immediate`, `exclusive`; nested ones are savepoints; an
  `err` rolls back; `executeMany` runs one statement for many rows in one transaction.
- **Migrations:** files (`001_create_users.up.sql` / `.down.sql`) or lists in the program,
  checksummed, each under the write lock, `-- no transaction` for `VACUUM` and friends.
- **Functions** written in Suraes, called from SQL; **backups**, **blobs** read and written
  in pieces, **WAL** and **checkpoints**, a **query log**.
- **A pool:** one connection that writes, several that read, shared by tasks.
- **Errors** as an enum with SQLite's extended codes: `busy`, `locked`, `constraint`
  (`isUnique()`, `isForeignKey()`, …), `readonly`, and the others.

## Guides

### Opening a database

```suraes
let db = sqlite.open("app.db", journalMode: "wal", busyTimeout: 2.0)?     // creates it if needed
let ro = sqlite.open("app.db", readOnly: true)?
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
`db.rollbackMigrations(steps: 1)` runs the `down` files, `db.migrationStatus()` lists
them, and `db.migrateList([Migration(version: 1, name: "users", up: "…", down: "…")])`
carries the schema in the program. A first line of `-- no transaction` runs the file
outside one (`VACUUM`, `PRAGMA journal_mode`).

### A pool for tasks

```suraes
let db = sqlite.pool("app.db", readers: 4)?
scope {
    for id in ids {
        spawn { db.execute("update item set seen = 1 where id = ?", [sqlite.Value.int(id)]) }
    }
}
let names: [Name] = db.queryAs("select name from item")?
```

The file is put in WAL mode; the readers map it into memory (`mmapSize`, 256 MiB by default,
0 to turn it off), which makes many small reads from several tasks more than twice as fast as
reading with system calls (a mapped file has one risk, as SQLite's documentation says: a disk
error, or another program cutting the file short while it is read, stops the program with
`SIGBUS` instead of returning an error; use `mmapSize=0` where that can happen); one
connection writes (a task at a time, the others wait for it without holding a thread) and
`readers` connections only read, at the same time as the writer. `read { db -> … }` and
`write { db -> … }` give a closure the connection; `transaction { … }` is an immediate
transaction on the writer. A connection comes back as it was taken: a transaction left open
is rolled back and reported.

The waiting for a **lock of the database** (`busyTimeout`) holds its thread: SQLite waits
in C, where Suraes cannot switch tasks. With WAL a reader never waits for the writer, and
the pool lets only one task write, so it comes up only when another *process* holds the
lock.

### Functions written in Suraes

```suraes
db.createFunction("shout", 1, deterministic: true) { args ->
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
`db.onQuery { e -> e.log() }` writes each one with `std.log`: at `debug` (shown with
`SURAES_LOG=debug`), and a failed one at `warn`, with the fields `sql`, `params`, `ms`
and `rows` or `error`.

### Which SQLite it uses

On macOS `/usr/lib/libsqlite3.dylib` (in the system's library cache, so it is not a file you
can see, but `dlopen` finds it), on Linux `libsqlite3.so.0` and then `libsqlite3.so`. To use
another, set `SURAES_SQLITE_LIB=/path/to/libsqlite3.dylib`, or pass
`sqlite.open(…, library: "/path/…")`, to try a newer build (Homebrew's `sqlite`) or
one with extensions compiled in. `db.version()`, `db.libraryPath()` and
`sqlite.libraryVersion()` say which one is in use.

Rows are read where SQLite keeps their values, not through a C call for each column. That
layout is not part of SQLite's interface, so when a library is loaded a test query checks
every field against the functions; a library that does not match (another version, another
build, a UTF-16 database) is read through the functions. `SURAES_SQLITE_RAW=0` reads every
library through the functions.

| System | `libsqlite3` | threading mode |
|---|---|---|
| macOS 26 (system) | 3.51.0 | multi-thread |
| Homebrew `sqlite` | 3.55.0 | serialized |
| Debian 12 `libsqlite3-0` | 3.40.1 | serialized |

Connections are opened without SQLite's own mutex (`SQLITE_OPEN_NOMUTEX`) and each is used by
one task at a time, which every threading mode but 0 allows. A library built single-threaded
(`SQLITE_THREADSAFE=0`, rare) cannot be shared by threads: `sqlite.pool` refuses it
(`db.threadMode()` says 0).

### Android

Android keeps its `libsqlite.so` private: an app's `dlopen` of it fails. There the package
runs SQL through the platform's `android.database.sqlite` classes, over JNI, with the same
API: `sqlite.open`, statements, rows into structs, transactions and savepoints, migrations,
errors with SQLite's extended codes, and pools. Nothing is added to the app, and no Java
code is written.

- **Where files go.** A relative path opens in the app's own databases folder
  (`/data/user/0/<package>/databases/`, what `Context.getDatabasePath` gives); `:memory:`
  and absolute paths work as elsewhere.
- **One thread.** The framework ties a transaction to the Java thread that began it, so the
  package keeps one thread of its own for every call into Java; tasks send it their work and
  wait for the answer. Connections are used one statement at a time there, so a pool's
  readers do not read in parallel on Android.
- **Values are written into the statement.** The framework binds only strings to a query, so
  each value goes into the text as a SQL literal, with its type kept (an integer stays an
  integer, a blob a blob, `-0.0` and the largest integers as they are). The framework's
  cache of compiled statements helps less, since the text changes with the values.
- **The Java virtual machine.** From Android 12 the package finds it itself. Before, give it
  once before the first `open`: `sqlite.useJavaVM(vm)` with the app's `JavaVM*` (the `ui`
  package's activity has it, word 1 of `ANativeActivity`).
- **Not there:** functions written in Suraes (`createFunction`), the backup API, and
  incremental blob reading (`openBlob`) return an error that says so; `VACUUM INTO` works.
  Whether a transaction is open (`inTransaction`) is followed from the statements that
  succeed, which is right unless SQLite rolls one back by itself (a full disk, an
  `ON CONFLICT ROLLBACK` constraint).

Measured on emulators (23 December 2026, `examples/android-check`, a debug build): Android 16
(API 36, SQLite 3.44.3) about 17 µs an insert once the runtime has warmed up, 3000 rows read
in 6 ms; Android 14 (API 34, SQLite 3.39.2) about 100 µs an insert, 3000 rows in 13 ms. The
first few thousand statements of a debug build run slower while Android's runtime compiles
its code. Not measured yet on a phone.

## In a browser

A browser has no `libsqlite3` to load, so for a program built with `--target wasm32-wasi` (a `ui` app
on the web) the package carries SQLite itself: [`wasm/sqlite3.o`](wasm/) is the SQLite amalgamation
(3.55.0, public domain) compiled to a relocatable WebAssembly object, with a small file system for it
(`wasm/vfs.c`). The package's `suraes.toml` lists it (`[link] wasm32 = ["wasm/sqlite3.o"]`) and
`suraes build --target wasm32-wasi` links it into the program, so the API is the one above and
`sqlite.open(path)` needs nothing else. It adds about 730 KB to the program (the object, with its
linking tables, is 410 KB compressed; the linked code compresses to less). [`wasm/README.md`](wasm/README.md) says how it is built and why it is a file in the package.

```sh
suraes build --target wasm32-wasi     # a project that depends on `sqlite`
app web                               # a ui app: build/app/web (the ui package's tool)
```

What a page gives a database file:

- **It lasts.** A file under the app's data folder (`ui.dataFolder()`) is kept by the page's loader in
  IndexedDB, in pieces of 64 KiB, and read back before the app starts (ui/web/README.md, "Storage
  that lasts"). A transaction that committed is there after a reload and after the tab is closed;
  SQLite's `fsync` waits until what it wrote is in the database of the browser, journal first, so
  a tab that is closed in the middle of a transaction leaves a database that the next start rolls back
  to the last commit (checked: `ui/tools/web/check.sh`, "sqlite" scenes, Chromium, Firefox and WebKit).
  `:memory:` works as everywhere. Use a path under the data folder: anything else is lost.
- **Rollback journal, no WAL.** The journal mode is `DELETE` (a `PRAGMA journal_mode = WAL` stays on
  `delete`): write-ahead logging needs shared memory between connections, and a page has one thread.
  A [Pool](#a-pool-for-tasks) works (its tasks take turns; a task that waits for a lock lets the others
  run), without the parallel readers of WAL.
- **One tab to a database file.** Every tab keeps the files in its own memory and writes whole
  pieces back, so two tabs that write one file would undo each other's pages. `sqlite.open` takes a
  lock of the page (Web Locks) on the path and `close` gives it back; a second tab that opens the same
  file gets `err(.open(5, "the database is open in another tab of this app …"))` and the first goes
  on. The lock goes with the tab (a tab that is closed or crashes frees it). A browser without Web
  Locks (an insecure page that is not `localhost`) opens it anyway: do not open two tabs there.
- **Locks inside the page.** Connections of different tasks keep out of each other's way (`SQLITE_BUSY`,
  the busy timeout sleeps and lets the other tasks run).
- **Size.** A file is kept whole in memory, and the page's storage is the browser's quota (often a
  fraction of the free disk; Safari empties a site not visited for seven days). A few MB are
  comfortable: in the check a 4 MB transaction commits and the frames go on after it.
- **Not available** (an error from the call): functions written in Suraes (`createFunction`: a function
  of the program and a function of the C code have different types in WebAssembly), `PRAGMA`
  `journal_mode = WAL`, loading another library (`library=`), and `useJavaVM`. The backup API, blobs and
  the rest of the API work.
- **Tasks.** Run the queries of a task in `ui.background` with a [Pool](#a-pool-for-tasks), as on
  every platform; a `Database` cannot be shared by tasks (the compiler refuses it). SQLite's own
  work runs between two waits of the program, so a long query holds the page still as long as it
  runs (it is as fast as native code of the same kind): split a big job in steps. Another
  task can enter SQLite while one waits for a lock (the busy timeout): the C code runs on the stack of the
  task that calls it, which needs 128 KiB free.

## Limits

- **macOS, Linux, iOS and Android** ([Android](#android) goes through the platform's Java
  classes) and [a browser](#in-a-browser) (SQLite is linked into the program); not Windows.
- **SQLite 3.20 or newer** (2017); the blob and checkpoint functions are optional.
- **Scalar functions only**: no aggregate or window functions, collations, virtual tables, hooks
  (`update_hook`, `progress_handler`, …), extension loading, or `sqlite3_serialize`.
- **A busy wait holds a thread** (see the pool above); `interrupt` stops a statement from another task.
- **No encryption** (SQLCipher is another library: `library=` can load it).
- A callback into Suraes (a function) must not panic; return `err` instead.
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

## Trademarks

This is an independent client for [SQLite](https://sqlite.org/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the SQLite project. SQLite is a trademark of Hipp, Wyrick & Company, Inc.
