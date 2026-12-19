# Changelog

## Unreleased

Needs suraes 0.6 (`RecordReader.hasField`).

- `queryAs` and `records()` leave a field with a default at its default when the result has
  no column of its name (`Row.hasField`), so a query need not name every column.

## 0.3.0

Needs suraes 0.5.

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
- Functions written in suraes, called from SQL (`db.createFunction`), online backup
  (`db.backupTo`, `db.restoreFrom`, `db.vacuumInto`), blobs read and written in pieces
  (`db.openBlob`), a query log (`db.onQuery`).
- `sqlite.pool(path, readers=4)`: one connection that writes and several that read (WAL),
  shared by the tasks of a program.
- Errors as an enum with SQLite's extended result codes: `.busy`, `.locked`, `.constraint`
  (`isUnique()`, `isForeignKey()`, `isNotNull()`, `isCheck()`), `.readonly`, `.sqlite`.
- Benchmarked against the raw C API, rusqlite, better-sqlite3, mattn/go-sqlite3,
  modernc.org/sqlite, and Python's sqlite3: see `bench/RESULTS.md`.
