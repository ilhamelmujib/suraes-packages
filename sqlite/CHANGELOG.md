# Changelog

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
