# Changelog

## 0.5.1

- Runs on Suraes 0.7 too.
- Compiles with Suraes main 2c246307 and later, which refuse to pass a borrowed closure on to an optional
  parameter. No change in behaviour.
- The fields and methods of `Rows`, `QueryEvent` and `Migration` that programs use are marked
  `public`. Suraes now refuses the use of a private one from another package, so programs
  need this version with Suraes 0.7. No change in behaviour.

## 0.5.0

Needs Suraes 0.6 (`RecordReader.hasField`).

- `queryAs` and `records()` leave a field with a default at its default when the result has
  no column of its name (`Row.hasField`), so a query need not name every column.

## 0.4.0

Needs Suraes 0.5.

- `QueryEvent.log()` writes a statement of the query log with `std.log`: at `debug` with
  `sql`, `params`, `ms` and `rows`, or at `warn` with `error` when it failed
  (`db.onQuery { e -> e.log() }`).

## 0.3.0

Needs Suraes 0.4.

- The URL's `%xx` decoding is `std.url`'s now, not a copy (`setup.unescape` stays). Needs Suraes 0.4.
  No behaviour change.

## 0.2.0

- Prepared statements in the binary protocol (`COM_STMT_PREPARE`/`EXECUTE`) with a
  per-connection statement cache; binary rows read as they arrive.
- `queryAs` into `@derive(Record)` structs, `queryEach`, `queryRow`, `rows.decode[T]()`.
- TLS through `std.tls` (1.2 and 1.3): `ssl-mode` `disabled`, `preferred`, `required`,
  `verify_ca`, `verify_identity`; a CA file or the system roots; the name is checked.
- Logins: `caching_sha2_password` (fast path, full login over TLS, or with the server's
  RSA key without TLS), `sha256_password`, `mysql_native_password`, auth switches.
- `Pool` (`pool`, `poolUrl`): tasks share connections, a returned connection goes to the
  waiter, broken/idle/old connections are replaced, `waitTimeout`, `stats`, `close`.
- Transactions with savepoints, `pipeline`/`pipelined`, `loadData`/`loadRows`/`loadIn`
  (`LOAD DATA LOCAL INFILE`), migrations (`migrate`, `rollbackMigrations`,
  `migrationStatus`, advisory lock), unix sockets, `onQuery`, `cancelToken`.
- Benchmarks against libmysqlclient/MariaDB Connector/C, the `mysql` crate,
  go-sql-driver, mysql2 and mysqlclient (`bench/RESULTS.md`).

## 0.1.0

- First release: `connect` (MySQL protocol 10 over `std.net`, no C library),
  `caching_sha2_password` and `mysql_native_password` logins including the RSA public
  key exchange for a full `caching_sha2_password` login and the server's auth switch,
  `query`/`queryWith`/`execute` with `?` parameters, `Rows`/`Row` reading a cell as
  text, `Int`, `Double`, `Bool` or bytes, `begin`/`commit`/`rollback`, `ping`, `use`,
  and `MysqlError` for socket, server and parse failures.
