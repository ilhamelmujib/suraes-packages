# Changelog

## 0.1.0

- First version: a PostgreSQL client over the wire protocol (version 3), with no C
  library. `connect` and `connectUrl` (SCRAM-SHA-256 or cleartext login, session
  options, connect and read timeouts).
- Queries with `$n` parameters (`Value`), `query`, `queryRow`, `execute`, `batch`, and
  `queryEach` to read rows as they arrive. Rows by column name or position, or decoded
  into a `@derive(Json)` struct. Statements prepared once per connection; integers,
  `double precision`, booleans, and `bytea` read in binary.
- Transactions (`transaction` commits or rolls back, nested ones use savepoints),
  savepoints, and `inTransaction`.
- Migrations from a folder or from the program: checksums, an advisory lock,
  `-- no transaction`, rollback with `.down.sql` files, and `migrationStatus`.
- Pipelines of any size, COPY in and out, LISTEN/NOTIFY, a query log (`onQuery`),
  server notices (`onNotice`), and cancelling a running statement (`cancelToken`).
- `PgError` with the server's SQLSTATE code.
- Not yet: TLS, a connection pool, MD5 login.
- Needs suraes 0.3 (`Conn.readInto`, `trySend`, `tryReadInto`, and `wait` in `std.net`).
