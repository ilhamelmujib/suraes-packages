# Changelog

## Not released yet

- `describe(sql)` on a client: the types of a statement's parameters and its columns, without running it.

## 0.6.0

- Runs on Suraes 0.7 too.
- The fields and methods of `Rows`, `QueryEvent` and `Migration` that programs use are marked
  `public`. Suraes now refuses the use of a private one from another package, so programs
  need this version with Suraes 0.7. No change in behaviour.
- `Pool.connect()` opens a connection of its own with the pool's settings, outside the pool,
  for a task that keeps one for a long time (a `LISTEN` loop).
- Types of extensions (pgvector's `vector`, …), for packages that decode them:
  `Value.typed(oid, bytes)` sends a parameter in a type's binary form (OID 0: the type the
  statement needs there); `readInBinary(oids)` on a client or a pool asks for those types'
  values in binary, and `copyRows` then writes them in binary (`CopyWriter.binaryValue`,
  `isBinary`); `Row.rawAt(k)` / `raw(column)` give a value's bytes without a copy
  (`RawValue`).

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

- The SCRAM login's base64 and the URL's `%xx` decoding are `std.base64` and `std.url`'s now, not
  copies; `scram.base64`/`scram.unbase64` stay. Needs Suraes 0.4. `unbase64` now refuses base64 whose last
  character has spare bits set, which no server sends.
- TLS: connections are encrypted with Suraes's own `std.tls` (TLS 1.3), with
  libpq's `sslmode` (`disable`, `allow`, `prefer` — the default now —, `require`,
  `verify-ca`, `verify-full`) and `sslrootcert` (a PEM file or `system`), as
  parameters of `connect` and `pool` and in a URL. `db.encrypted()`. Needs Suraes 0.3.
- SCRAM-SHA-256-PLUS: over TLS the login signs the server's certificate
  (`tls-server-end-point`), so a server in the middle cannot pass it on;
  `channel_binding=require` refuses any login without it.
- MD5 login.
- Unix sockets, as libpq names them: a directory (`/var/run/postgresql`, or
  `/tmp:5433`) or the socket file as `addr`; `%2F…` as a URL's host, or `?host=/dir`
  (and `?port=`). TLS is not used over them, as with libpq. Needs Suraes 0.3's
  `std.net`.

## 0.2.0

- `db.queryAs(sql, params)` reads rows into a `@derive(Record)` struct while they
  arrive, each field from the column of its name; `rows.records()` for a result
  already received. Needs Suraes's `std.record` (0.3).
- `db.pipelined { p -> p.add(sql, params) }` sends each statement as it is added, in
  one round trip and one transaction; when the closure fails after some were sent,
  they are rolled back.
- `db.copyRows(table, columns) { w -> … }` writes rows in PostgreSQL's binary COPY
  format when every column has one (integers, `double precision`, `bool`, text types,
  `bytea`, `json`, `jsonb`), and as text otherwise.
- `postgres.pool(…)` / `postgres.poolUrl(url, size=10)`: connections shared by the
  tasks of a program. `with { c -> … }` takes a free connection (waiting, up to
  `waitTimeout` if set), and gives it back clean: a transaction left open is rolled
  back and reported, the query log removed. Broken connections, ones the server
  closed while idle, and ones older than `maxLifetime` are replaced. `transaction`,
  `execute`, `batch`, `queryAs`, `stats()`, `close()`. New error `PgError.pool`.
  Taking and giving back a connection takes no lock, and a connection given back
  while callers wait goes straight to the first of them. Benchmarked against pgxpool,
  deadpool-postgres, psycopg_pool, and node-postgres.
- Faster: a read looks for the reply briefly before sleeping (a small round trip is a
  third shorter); binary numbers and the strs of text columns are made as each row
  arrives; the cells of a result and the read buffer get their room at once; a
  statement run again is not looked up; COPY sends sooner and writes numbers faster.
- Fixed: reading `Int.MIN` (or a number outside `Int`) in text format panicked; it is
  now a value or a decode error.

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
- Needs Suraes 0.3 (`Conn.readInto`, `trySend`, `tryReadInto`, and `wait` in `std.net`).
