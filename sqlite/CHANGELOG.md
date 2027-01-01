# Changelog

## 0.5.1

- A method written twice is there once, so the package builds without an error in Suraes 0.7. It does the same as
  before.

## 0.5.0

Needs Suraes 0.7 (`suraes = ">=0.7, <0.8"`).

- **Android.** Android keeps its libsqlite private (an app's `dlopen` of it fails), so the
  package now runs SQL there through the platform's `android.database.sqlite` classes over
  JNI, with the same API. One thread of the package's own makes every call into Java (the
  framework ties a transaction to its Java thread); tasks send it their work. Values go into
  each statement's text as SQL literals with their types kept (the framework binds only
  strings to a query); scripts are split into statements as `sqlite3_complete` splits them,
  triggers whole. A relative path opens in the app's databases folder. `sqlite.useJavaVM(vm)`
  gives the Java virtual machine before Android 12; from 12 the package finds it.
  `createFunction`, the backup API and `openBlob` return an error there.
- Checked on emulators with `examples/android-check` (13 checks: values of each type,
  scripts with triggers, 3000 rows across batches, rows into structs, named parameters,
  transactions and savepoints, constraint and syntax errors, a statement used again, a file
  database, migrations, 320 KB of text and 300 KB of blob, six tasks with their own
  connections, a pool): all pass on Android 16 (API 36, SQLite 3.44.3) and Android 14 (API 34,
  SQLite 3.39.2). About 17 µs an insert warm on API 36, 100 µs on API 34. The SQL text reader
  is tested on macOS against SQLite itself: each literal reads back as the value bound.
- macOS, Linux and iOS still call the C library directly. `bench/suraes` against 0.4.0 on
  macOS, four rounds in turns: every workload within the spread between rounds.
- iOS: the package runs on the iOS simulator with the system's `/usr/lib/libsqlite3.dylib`
  (3.51.0); no change was needed.
- Not checked: an Android phone, Android before 14 (and so `useJavaVM`, which only Android 11
  and older need), an iPhone.
- **In a browser.** A program built for `wasm32-wasi` (a `ui` app on the web) has SQLite: the package ships
  the SQLite 3.55.0 amalgamation compiled to a WebAssembly object (`wasm/sqlite3.o`, built by
  `wasm/build.sh`; about 730 KB added to a program) and lists it in `suraes.toml` (`[link]`), and the
  compiler links it in. The API is the same. A database file in the data folder lasts (the ui
  loader keeps it in IndexedDB); journal mode `DELETE`; one tab to a file (a second tab's `open`
  returns an error); no functions written in Suraes, no WAL. Needs a Suraes that links WebAssembly
  objects (`--link`, `[link]`); with an older one the program builds and `open` says SQLite is not
  there. `Pool` works on single-threaded SQLite when the program is WebAssembly.
- The fields and methods of `Rows`, `PoolStats` and `Migration` that programs use are marked
  `public`. Suraes now refuses the use of a private one from another package, so programs
  need this version with Suraes 0.7. No change in behaviour.

## 0.4.0

Needs Suraes 0.6 (`RecordReader.hasField`).

- `queryAs` and `records()` leave a field with a default at its default when the result has
  no column of its name (`Row.hasField`), so a query need not name every column.

## 0.3.0

Needs Suraes 0.5.

- `QueryEvent.log()` writes a statement of the query log with `std.log`: at `debug` with
  `sql`, `params`, `ms` and `rows`, or at `warn` with `error` when it failed
  (`db.onQuery { e -> e.log() }`).

## 0.2.0

- Reading a row of a statement is faster: the values are read where SQLite keeps them, after
  checking at load time that the library's `sqlite3_value` has the layout the package knows
  (any other library is read through its functions, as before), one `sqlite3_column_value` a row
  instead of a call or two for each column. `intAt`, `doubleAt`, `textAt` and `queryAs` use it.
  `SURAES_SQLITE_RAW=0` turns it off. Tested against the values SQLite gives for them in SQL,
  in compound selects (each arm keeps its row elsewhere) and in a UTF-16 database.
- `Row.getInt`, `getDouble`, `getText` and `getTextLength`: the value itself (0, 0.0, "" for a
  column of another type), with the first error kept: `queryEach` returns it when the closure is done
  with the row, `Statement.step` and `reset` for the row of a statement, `Row.error()` tells it.
  `Row.textLengthAt(k)`: the length of a text in bytes, with no `String` made.
- `queryAs` finds the columns of the first eight fields of a struct once and reads the rows without
  a closure call each.
- A `Statement`'s row follows a schema change that gives the statement other columns.
- `pool(…, mmapSize=)`: the readers map up to 256 MiB of the file (`PRAGMA mmap_size`); 0 turns it off.

## 0.1.0

The first release.

- `sqlite.open(path)` opens a file, `:memory:`, a temporary database, or a URI
  (`file:data.db?mode=ro`), for reading only or for creating; with a busy timeout, foreign
  keys on, and optionally `journalMode`/`synchronous` set. `db.enableWal()`, `db.pragma(…)`,
  `db.setPragma(…)`, `db.checkpoint(…)`.
- It talks to the system's `libsqlite3`, loaded with `dlopen` when a database is opened: the
  package needs no `sqlite3.h`, no development package and no linking, on macOS
  (`/usr/lib/libsqlite3.dylib`) and Linux (`libsqlite3.so.0`). `SURAES_SQLITE_LIB` or
  `open(library=…)` choose another one (Homebrew's, a newer build). A missing library is
  an `err(.library(…))` that says what to install. `sqlite.libraryVersion()`,
  `db.version()`, `db.threadMode()`.
- `db.execute`, `db.query`, `db.queryEach` (streams the rows), `db.queryRow`,
  `db.queryInt`, `db.queryText`, `db.queryValue`, and `db.queryAs` / `db.queryOneAs`
  (rows into `@derive(Record)` structs by column name); parameters by position (`?`, `?1`)
  and by name (`:id`, `@id`, `$id`); `db.exec` for a script.
- Each statement is prepared once per connection and kept (the least recently used goes
  when `statementCache` is full); `db.prepare(sql)` gives a `Statement` to bind, step and
  read yourself.
- `db.transaction(mode) { … }` (deferred, immediate or exclusive; savepoints when nested;
  rolled back on `err`), `begin`/`commit`/`rollback`, `savepoint`/`rollbackTo`/`release`,
  `db.executeMany(sql, rows)` (one statement, one transaction).
- Migrations as files or in the program (`db.migrate`, `migrateList`, `rollbackMigrations`,
  `migrationStatus`), with a checksum of each applied one and the write lock taken per
  migration.
- Functions written in Suraes, called from SQL (`db.createFunction`), online backup
  (`db.backupTo`, `db.restoreFrom`, `db.vacuumInto`), blobs read and written in pieces
  (`db.openBlob`), a query log (`db.onQuery`).
- `sqlite.pool(path, readers=4)`: one connection that writes and several that read (WAL),
  shared by the tasks of a program.
- Errors as an enum with SQLite's extended result codes: `.busy`, `.locked`, `.constraint`
  (`isUnique()`, `isForeignKey()`, `isNotNull()`, `isCheck()`), `.readonly`, `.sqlite`.
- Benchmarked against the raw C API, rusqlite, better-sqlite3, mattn/go-sqlite3,
  modernc.org/sqlite, and Python's sqlite3: see `bench/RESULTS.md`.
