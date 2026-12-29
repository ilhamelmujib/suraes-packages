<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-mysql-dark.svg?v=5">
  <img alt="Suraes + MySQL" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-mysql-light.svg?v=5" width="100%">
</picture>
</p>

<p align="center">
  <a href="CHANGELOG.md"><img alt="version 0.5.1" src="https://img.shields.io/badge/mysql-v0.5.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="TLS" src="https://img.shields.io/badge/TLS-1.2%20%2B%201.3-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

<h3 align="center">Faster than libmysqlclient. Written in Suraes.</h3>

<p align="center">
  On Linux, 1.8× faster than the fastest client of C, Rust, Go, JavaScript and Python on point queries,
  1.75× on inserts, 4.6× on batches, and level on the workloads where the server is the cost.<br>
  No libmysqlclient, no OpenSSL.
</p>

<p align="center">
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#what-it-does">Features</a> ·
  <a href="#guides">Guides</a> ·
  <a href="bench/">Run the benchmarks</a>
</p>

## Benchmarks

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/bench-mysql-dark.svg?v=5">
  <img alt="pkg.mysql against the fastest other client in each workload, Linux" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/bench-mysql-light.svg?v=5" width="100%">
</picture>
</p>

Seven workloads, the same in six clients, each in its library's fastest usual way
(prepared statements, and `LOAD DATA LOCAL INFILE` for the bulk load): C (MariaDB
Connector/C), Rust (the `mysql` crate), Go (go-sql-driver 1.11), JavaScript (mysql2 3.14 on
Node.js) and Python (mysqlclient, a C extension). Linux (arm64, in Docker on an Apple M5),
MySQL 8.0 in a container beside the clients, with its data in memory and its log not
flushed, so that the server's disk does not hide the clients' differences; TLS off in
every client. In rows and rows-named the text column is read without a new string where the library can
(Suraes `copyBytesAt` into one buffer, C its bound buffer, Go `sql.RawBytes`, Rust the row's
value by reference); JavaScript and Python have no such way. Median of 3 rounds of best of 5;
milliseconds, lower is better.

| Workload | Suraes | C<br><sub>MariaDB Connector/C</sub> | Rust<br><sub>mysql</sub> | Go<br><sub>go-sql-driver</sub> | JavaScript<br><sub>mysql2</sub> | Python<br><sub>mysqlclient</sub> |
|---|---|---|---|---|---|---|
| point: 20,000 one-row queries | **344** | 626 | 738 | 662 | 812 | 756 |
| rows: 10 × 100,000 rows as they arrive | **102** | 110 | 106 | 123 | 218 | 411 |
| rows-all: the same into structs | **107** | 132 | 115 | 123 | 230 | 390 |
| rows-named: fields found by column name | **100** | 111 | 108 | 136 | 203 | 364 |
| insert: 10,000 in one transaction | **194** | 343 | 400 | 358 | 438 | 430 |
| batch: 10 × 1,000 inserts, pipelined | **75.0** | 343 | 403 | 364 | 416 | 428 |
| load: 200,000 rows by `LOAD DATA` | **129** | 132 | 133 | 136 | **129** | 181 |

Where the client is the cost (point, insert, batch, the pool below) this package is the
fastest by 1.15–4.6×. In rows and load every client waits for the server (about 100 ms
for ten 100,000-row results): the fastest ones are within a few percent of each other, about
the noise from run to run. In this run Suraes is first in every row (load is a tie with
JavaScript at 129 ms); a second run of 5 rounds, on a busier machine (load average 3 to 5.6), had it
level with C in rows-named (116 and 116), first in rows and rows-all, and tied in load (128 with Go and
JavaScript). The other clients have no pipelining for MySQL, so batch is one round
trip a statement for them. Full tables and the method: [bench/RESULTS.md](bench/RESULTS.md).

<details>
<summary><b>macOS</b></summary>

A local MySQL 26.7 over TCP on an Apple M5 (on AC power), with the same settings and
clients (libmysqlclient for C). Best of 5 runs, then the median of 3 rounds that took
turns; milliseconds, lower is better.

| Workload | Suraes | C<br><sub>libmysqlclient</sub> | Rust<br><sub>mysql</sub> | Go<br><sub>go-sql-driver</sub> | JavaScript<br><sub>mysql2</sub> | Python<br><sub>mysqlclient</sub> |
|---|---|---|---|---|---|---|
| point: 20,000 one-row queries | **234** | 344 | 344 | 376 | 518 | 379 |
| rows: 10 × 100,000 rows as they arrive | **123** | 126 | 124 | 125 | 180 | 313 |
| rows-all: the same into structs | 126 | 132 | 133 | **125** | 204 | 386 |
| rows-named: fields found by column name | 121 | **120** | 125 | 124 | 181 | 426 |
| insert: 10,000 in one transaction | **153** | 219 | 218 | 228 | 299 | 269 |
| batch: 10 × 1,000 inserts, pipelined | **62.1** | 215 | 218 | 228 | 272 | 254 |
| load: 200,000 rows by `LOAD DATA` | 186 | 187 | 186 | **186** | 188 | 242 |

On macOS rows, rows-all, rows-named and load are ties (within 1%): the server is the
cost, and which process the system runs first decides the last milliseconds. A macOS run
made while other programs were busy on the machine (load average 3) was 10% slower in
those workloads for this package than for libmysqlclient; the table is a run on a quiet
machine, and `bench/RESULTS.md` lists both.

</details>

<details>
<summary><b>Pool: 16 tasks sharing 8 connections</b></summary>

16 callers share 8 connections: Rust (`mysql_async`'s `Pool` on tokio's multi-threaded
runtime), Go (database/sql's pool), JavaScript (mysql2's pool) and Python (mysqlclient with
threads and a queue of connections, as it has no pool).
Median of 3 rounds of best of 5.

| Workload | Suraes | Rust<br><sub>mysql_async</sub> | Go<br><sub>go-sql-driver</sub> | JavaScript<br><sub>mysql2</sub> | Python<br><sub>mysqlclient</sub> |
|---|---|---|---|---|---|
| pool-point (Linux) | **251** | 931 | 302 | 408 | 1668 |
| pool-rows (Linux) | **46.2** | 130 | 52.9 | 79.7 | 192 |
| pool-point (macOS) | **266** | 591 | 339 | 361 | 942 |
| pool-rows (macOS) | 56.7 | 124 | **55.6** | 82.8 | 124 |

On macOS the pool-rows result is a tie with Go (56.7 and 55.6); the pool-point lead is 1.3×.

A Suraes task is a lightweight task that Suraes itself switches, on one thread per core,
as Go and tokio do; a caller that waits for a connection or a reply costs no system
thread. The pool takes no lock: a connection that comes back goes straight to the caller
that has waited longest.

</details>

To run them: `sh bench/linux/run.sh mysql:8.0 3` (Docker) or `sh bench/run-macos.sh 3`
against a server of your own; see [bench/README.md](bench/README.md).

### Why it is fast

- Each statement is prepared once per connection (up to `statementCache`, 256 by
  default) and after that only bound and run: one round trip, no parsing or planning on
  the server. Pass `statementCache=0` behind a proxy that does not keep statements.
- Rows arrive in the binary protocol and are read as they come: integers, doubles,
  booleans and text are made while the next rows are still on their way, and `queryAs`
  fills the structs from them directly.
- A read looks for the reply for up to 0.2 ms before the thread sleeps, so a quick reply
  is taken without a sleep and a wake-up. The connections of a pool do not look: there
  the processor is shared with the other tasks and the server.
- `pipelined` sends statements while the program is still adding them and reads the
  replies while it sends, so a pipeline of any size cannot stall on full socket buffers.
  `loadRows` streams `LOAD DATA LOCAL INFILE` the same way.

## Install

```sh
suraes add mysql               # or mysql@0.5.1
```

mysql 0.5 needs Suraes 0.6. With Suraes 0.5, use mysql 0.4.0: `suraes add mysql@0.4.0`.

## Quick start

```suraes
import pkg.mysql

@derive(Record)
struct Todo {
    id: Int
    title: String
    done: Bool
}

fun main() -> Result[(), Error] {
    let db = mysql.connectUrl("mysql://app:secret@127.0.0.1:3306/app")?
    db.migrate("migrations")?                    // 001_todo.up.sql, 002_….up.sql, …
    db.execute("insert into todo (title) values (?)", [mysql.Value.text("write the docs")])?
    let todos: [Todo] = db.queryAs("select id, title, done from todo order by id")?
    for t in todos {
        print("{t.id} {t.title} {t.done}")
    }
    ok(())
}
```

A MySQL client in Suraes. It speaks the wire protocol (the text protocol and the binary
protocol of prepared statements) over `std.net`, encrypted with `std.tls` (TLS 1.2 and
1.3, written in Suraes), and needs no C library (no libmysqlclient, no OpenSSL). It is
tested against MySQL 8.0, 8.4 and a 26.7 (innovation) server; MariaDB speaks the same protocol but
is not in the tests.

<table>
  <tr>
    <td width="33%" valign="top"><b>No libmysqlclient, no OpenSSL</b><br>The wire protocol, the logins and TLS written in Suraes. One static binary.</td>
    <td width="33%" valign="top"><b>Rows into your structs</b><br><code>queryAs</code> fills <code>@derive(Record)</code> structs while rows arrive.</td>
    <td width="33%" valign="top"><b>Pools for tasks</b><br><code>mysql.pool</code> hands a returned connection straight to the next caller.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><b>Migrations</b><br>Numbered SQL files, checksummed, under a lock, with rollbacks.</td>
    <td width="33%" valign="top"><b>Pipelines and LOAD DATA</b><br>Many statements in one round trip; <code>LOAD DATA LOCAL INFILE</code> for bulk loads.</td>
    <td width="33%" valign="top"><b>Every login</b><br><code>caching_sha2_password</code>, <code>sha256_password</code>, <code>mysql_native_password</code>, with or without TLS.</td>
  </tr>
</table>

## What it does

| | |
|---|---|
| Connect | `mysql.connect(addr=, user=, password=, database=, timeout=, readTimeout=, options=, statementCache=)` or `mysql.connectUrl("mysql://user:pass@host:3306/db?time_zone=%2B00:00")`; other query parameters become session variables. A unix socket: `addr="/var/run/mysqld/mysqld.sock"` (or `unix:` before it), `mysql://user@%2Frun%2Fmysqld%2Fmysqld.sock/db`, or `?socket=/path` |
| Logins | `caching_sha2_password` (the fast path from the server's cache; a full login over TLS, or without TLS with the password encrypted by the server's RSA key), `sha256_password`, `mysql_native_password`, and the server's auth switch |
| TLS | `ssl-mode=` `disabled`, `preferred` (the default), `required`, `verify_ca`, `verify_identity` (`sslmode=` and libpq's spellings work too); `ssl-ca=` a PEM file or `system`; parameters of `connect` and `pool` too; `db.encrypted()` |
| Queries | `query(sql, params)` → `Rows`, `queryRow` (one row, or `.noRows`), `execute` (rows changed), `batch(sql)` (several statements, no parameters) |
| Parameters | `?` from a `[Value]`: `.null` `.bool` `.int` `.double` `.text` `.bytes`. A value is never pasted into the SQL. `quoteIdent` and `quoteLiteral` are for names you build into SQL yourself |
| Prepared statements | every statement with parameters (and every `query`) is prepared once per connection and cached (`statementCache`); rows come in the binary protocol |
| Into your structs | `let todos: [Todo] = db.queryAs(sql, params)?` for a `@derive(Record)` struct: each field from the column of its name, read while the rows arrive; `rows.records()` for a result already received |
| Reading rows | `rows.row(i)`, `rows.first()`, `rows.rows()`; by name `r.int("id")`, `r.text`, `r.double`, `r.bool`, `r.bytes`, `r.get` (text or `nil`), `r.isNull`; by position `r.intAt(0)`, …; `r.copyBytes("name", &buf)` / `r.copyBytesAt(1, &buf)` copy text into a buffer you reuse, without a new string per row; `rows.decode[T]()` into your own `@derive(Json)` struct |
| Streaming | `queryEach(sql, params) { row -> … }` reads rows as they arrive, without holding the whole result |
| Transactions | `transaction { tx -> … }` commits on `ok` and rolls back on `err`; nested, it uses a savepoint. Also `begin`, `commit`, `rollback`, `savepoint`, `rollbackTo`, `release`, `inTransaction()` |
| Migrations | `migrate(dir)`, `migrateList(list)`, `rollbackMigrations(dir, steps=)`, `migrationStatus(dir)` |
| Pipelines | `pipelined { p -> p.add(sql, params) }` sends each statement as it is added, all in one round trip, and returns their `[Rows]`; `pipeline(p)` for a `Pipeline` built first |
| Bulk load | `loadRows(table, columns) { w -> … }` writes rows with `w.int`, `w.text`, `w.double`, `w.bool`, `w.bytes`, `w.null`, `w.endRow()` as a `LOAD DATA LOCAL INFILE`; `loadData(sql) { w -> … }` for your own statement; `loadIn(table, columns, rows)`. The server needs `local_infile=ON` |
| Query log | `onQuery { e -> print(e) }`: SQL, parameter count, time and rows of every statement; `onQuery { e -> e.log() }` writes them with `std.log` (debug, failures as warnings) |
| Cancel | `db.cancelToken()`, then `token.cancel()` from another task (`KILL QUERY` on a second connection) |
| Pool | `mysql.poolUrl(url, size=10)` or `mysql.pool(…)`: connections shared by tasks; `db.with { c -> … }`, `transaction`, `execute`, `batch`, `queryAs`, `stats()`, `close()`; `waitTimeout`, `maxLifetime` |
| Misc | `ping()`, `use(database)`, `serverVersion()`, `connectionId()` |

## Guides

### Migrations

Files in a folder, numbered:

```
migrations/
  001_create_users.up.sql
  001_create_users.down.sql      (optional: undoes 001)
  002_add_email_index.up.sql
```

- `migrate(dir)` applies the ones not applied yet, in order. Each runs in its own
  transaction. MySQL commits a statement that changes the schema (`CREATE TABLE`, …) by
  itself, so a migration of several of them that fails in the middle is not undone as a
  whole: keep a migration to one schema change. A file whose first line is
  `-- no transaction` runs outside a transaction.
- Applied migrations are recorded in the table `suraes_migrations` with a SHA-256 of
  their SQL. A file changed after it was applied is an error, not a silent skip.
- A named lock (`GET_LOCK`) is held while migrating. Two copies of a program that start at
  once do not both migrate.
- `rollbackMigrations(dir, steps=1)` runs the `down` files of the newest migrations.
  Rolling back a migration that has no `down` file is an error.
- `migrationStatus(dir)` lists every migration with whether and when it was applied.
- `migrateList([migrate.Migration(…)])` takes the migrations from the program instead
  of a folder, so one binary carries its schema.

### Pool

A `Client` is one connection for one task at a time. Tasks that share connections use a
`Pool`:

```suraes
let db = mysql.poolUrl(env.var("DATABASE_URL") ?? "", size=8)?
scope {
    for id in ids {
        spawn {
            db.execute("update item set seen = now() where id = ?", [mysql.Value.int(id)])
        }
    }
}
let items: [Item] = db.queryAs("select id, name from item")?
```

- `db.with { c -> … }` takes a connection that is not in use, runs the closure with it,
  and gives it back, also when the closure panics. When all `size` are in use it waits:
  without limit by default, or up to `waitTimeout` seconds, then `.pool`.
- The first connection is opened by `pool`/`poolUrl`, so a wrong address or password
  shows at once; the others when they are needed.
- A connection comes back as it was taken: a transaction left open is rolled back (and
  `with` returns `.pool`, so the bug shows), and an `onQuery` set inside the closure is
  removed. Session variables set with `SET` stay with the connection.
- A connection that broke, that the server closed while it was not in use (a restart,
  `wait_timeout`), or that is older than `maxLifetime` (an hour by default) is replaced
  by a new one.
- Read `Rows` and `Row` into values inside the closure (or use `queryAs`): they read
  from the connection's buffers.
- `db.stats()`: connections open, in use, opened in all, and how often a caller waited.
  `db.close()` closes them; the pool also closes them when it is no longer used.

### Errors

Every call returns `Result[_, MysqlError]`:

- `.connect` and `.auth`: the connection or the login failed.
- `.io`: the connection failed or timed out during a query.
- `.server(code, sqlState, message)`: the server refused the statement. `e.code()` is the
  error number, like `1062` for a duplicate key, and `e.sqlState()` the SQLSTATE.
- `.decode`: a column is missing or holds another type than the one asked for.
- `.noRows`: `queryRow` found nothing.
- `.migration`: a migration cannot be read, applied, or rolled back.
- `.pool`: the pool is closed, no connection was free within `waitTimeout`, or a closure
  left a transaction open.
- `.protocol`: the server sent bytes that are not the protocol.

After a `.server` error the client is still usable. After an `.io` or `.protocol` error
the connection is closed, and later calls return `.io` saying so.

## Limits

Not yet:

- A statement that returns several result sets (`CALL` of a procedure that selects twice,
  or several `SELECT`s in `batch`) gives the first one; the rest are read and dropped.
- No client certificates (`ssl-cert`, `ssl-key`), no compression, no `COM_STMT_SEND_LONG_DATA`
  (a parameter is sent whole, up to `max_allowed_packet`).
- No GSSAPI, LDAP, Kerberos or FIDO logins, and no replication protocol.
- `mysql_native_password` needs a server that still has it (it is off by default in 8.4
  and gone in 9). `sha256_password` and `caching_sha2_password` without TLS need the
  server's RSA key, which the client asks for.
- MariaDB is not tested.

## Tests

```sh
suraes test                                                  # protocol and parsing; live tests do nothing
MYSQL_URL=mysql://user:pass@127.0.0.1:3306/db suraes test    # and against a server
```

`tests/tls_test.sur` needs a server with TLS: `MYSQL_TLS_URL` (as `MYSQL_URL`) and
`MYSQL_TLS_CA`, the root that signed the server's certificate (made for `127.0.0.1` and
`localhost`); `MYSQL_NATIVE_URL`, `MYSQL_SHA256_URL`, `MYSQL_PLAIN_URL` (a user with the
`RELOAD` privilege and a password) and `MYSQL_NOPASSWORD_URL` are users with each login
method. `tests/unix_test.sur` needs `MYSQL_SOCKET`, the server's socket file (and
`MYSQL_SOCKET_USER`, `MYSQL_SOCKET_PASSWORD`).

The live tests use temporary tables only, and a database of their own for migrations.

## Trademarks

This is an independent client for [MySQL](https://www.mysql.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Oracle. MySQL is a registered trademark of Oracle and/or its affiliates.

## License

Apache 2.0.

<sub>MySQL is a trademark of Oracle and/or its affiliates. This package is not made, endorsed or supported by them; the logo is shown only to say what the package talks to. The Suraes logo belongs to the Suraes project.</sub>
