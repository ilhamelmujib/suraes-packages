<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-postgres-dark.svg?v=6">
  <img alt="Suraes + PostgreSQL" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-postgres-light.svg?v=6" width="100%">
</picture>
</p>

<p align="center">
  <a href="CHANGELOG.md"><img alt="version 0.6.1" src="https://img.shields.io/badge/postgres-v0.6.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="TLS" src="https://img.shields.io/badge/TLS-1.3-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

<h3 align="center">Faster than libpq. Written in Suraes.</h3>

<p align="center">
  On Linux, faster than the fastest client of C, Rust, Go, JavaScript and Python in every workload:<br>
  up to 1.9× on point queries and inserts, over TLS too. No libpq, no OpenSSL.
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
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/bench-postgres-dark.svg?v=5">
  <img alt="pkg.postgres against the fastest other client in each workload, Linux" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/bench-postgres-light.svg?v=5" width="100%">
</picture>
</p>

Seven workloads, the same in six clients, each in its library's fastest usual way
(prepared statements, pipelining, and binary COPY where it has them): C (libpq), Rust
(tokio-postgres 0.7), Go (pgx 5.7), JavaScript (node-postgres 8.13 on Node.js), and Python
(psycopg 3.3 with its C implementation). Linux (arm64, in Docker on an Apple M5), PostgreSQL 17 in a
container beside the clients, with `fsync=off` and checkpoints out of the way so that
the server's disk does not hide the clients' differences. Median of 3 rounds of best of
5; milliseconds, lower is better.

| Workload | Suraes | C<br><sub>libpq</sub> | Rust<br><sub>tokio-postgres</sub> | Go<br><sub>pgx</sub> | JavaScript<br><sub>node-postgres</sub> | Python<br><sub>psycopg 3</sub> |
|---|---|---|---|---|---|---|
| point: 20,000 one-row queries | **334** | 654 | 671 | 820 | 686 | 643 |
| rows: 10 × 100,000 rows as they arrive | **180** | 255 | 185 | 188 | 300 | 563 |
| rows-all: the same into structs | **178** | — | 209 | 241 | 357 | 372 |
| rows-named: fields found by column name | **177** | 293 | 212 | 272 | 373 | 557 |
| insert: 10,000 in one transaction | **172** | 336 | 345 | 348 | 372 | 334 |
| pipeline: 10 × 1,000 inserts | **12.3** | 13.2 | 59.1 | 16.7 | 372 | 71.2 |
| copy: 200,000 rows | **28.7** | 38.0 | 29.1 | 32.5 | 38.7 | 37.9 |

This package is the fastest in every workload. On macOS pgx was about 5% ahead in
rows-all in one run and tokio-postgres 2–4% ahead in rows and copy in another, then not in
a third (below): the server takes most of the time in those and which process the system runs
first decides the last milliseconds. On Linux tokio-postgres is within 2% in copy, about the noise.

<details>
<summary><b>macOS</b></summary>

A local PostgreSQL 17.12 over TCP on an Apple M5 (on battery), with the same settings
and clients. Best of 5 runs, then the median of 3 rounds that took turns; milliseconds,
lower is better.

| Workload | Suraes | C<br><sub>libpq</sub> | Rust<br><sub>tokio-postgres</sub> | Go<br><sub>pgx</sub> | JavaScript<br><sub>node-postgres</sub> | Python<br><sub>psycopg 3</sub> |
|---|---|---|---|---|---|---|
| point: 20,000 one-row queries | **196** | 311 | 562 | 374 | 464 | 444 |
| rows: 10 × 100,000 rows as they arrive | **183** | 213 | 191 | 187 | 296 | 554 |
| rows-all: the same into structs | 187 | — | 209 | **178** | 313 | 313 |
| rows-named: fields found by column name | **187** | 248 | 212 | 208 | 328 | 531 |
| insert: 10,000 in one transaction | **113** | 166 | 294 | 200 | 243 | 231 |
| pipeline: 10 × 1,000 inserts | **13.8** | 14.3 | 40.2 | 16.4 | 241 | 59.4 |
| copy: 200,000 rows | 48.9 | 54.5 | 49.1 | 50.7 | 46.9 | 55.1 |

What this shows:

- **point, insert:** a round trip takes about a third less than with any other client:
  the reply is taken without the thread sleeping (see [Why it is fast](#why-it-is-fast)).
- **rows, rows-named:** the fastest. `queryAs` reads the rows into the program's
  structs while they arrive; rows-named in libpq looks each value up with
  `PQfnumber`.
- **rows-all:** pgx is about 5% faster on this machine, though this package uses about
  half the processor time pgx uses for it: the difference is in when macOS runs the
  server and the client. With another core busy, or with pgx on one thread
  (`GOMAXPROCS=1`), this package is the faster one.
- **pipeline:** the fastest; tokio-postgres and node-postgres send one statement after
  another.
- **copy:** every client waits for the server; the results stay within the server's
  own variation from run to run (the same client takes 35 to 55 ms).


Two reruns of the same code today, on battery power with a PostgreSQL 17.12 started for them
(Suraes, C, Rust, Go, JavaScript; no Python here), 3 and 5 rounds: the first had Suraes ahead
except rows (220 against Rust's 215) and copy (41.5 against 39.9); the second had it ahead in every
row (rows 217 against 231, copy 39.4 against 43.2) and level with C in pipeline (16.8 and 16.7).
The order of the clients in the server-bound rows changes from run to run.
</details>

<details>
<summary><b>Over TLS and over a unix socket</b></summary>

Linux as above, with the server's `ssl=on` and `?sslmode=require` (TLS 1.3, AES-GCM;
best of 3 runs):

| Workload | Suraes | C<br><sub>libpq</sub> | Go<br><sub>pgx</sub> | Python<br><sub>psycopg 3</sub> |
|---|---|---|---|---|
| point | **378** | 738 | 786 | 822 |
| rows | **176** | 265 | 189 | 591 |
| rows-all | **187** | — | 239 | 393 |
| rows-named | **187** | 300 | 261 | 571 |
| insert | **195** | 379 | 363 | 410 |
| pipeline | **13.9** | 14.9 | 18.5 | 76.5 |
| copy | **31.8** | 40.6 | 35.1 | 42.1 |

Encryption costs this package about 5–13% (point 334 → 378 ms; rows 177 → 176–187):
records are sealed and opened with the processor's AES instructions (arm64 and
x86-64) at over 2 GB/s.

Over the server's unix socket on the same Linux setup (`?host=/var/run/postgresql`;
best of 3 runs), against libpq: point **263** / 457, rows **166** / 247, rows-named
**173** / 285, insert **140** / 238, pipeline **13.9** / 14.4, copy **30.1** / 41.1.

</details>

<details>
<summary><b>Pool: 16 tasks sharing 8 connections</b></summary>

16 callers share 8 connections: Rust (deadpool-postgres 0.14 on tokio's multi-threaded
runtime), Go (pgxpool), JavaScript (node-postgres's `Pool`), and Python (psycopg_pool with
threads). The same server and settings, on AC power; median of 3 rounds of best of 5.

| Workload | Suraes | Rust<br><sub>deadpool-postgres</sub> | Go<br><sub>pgxpool</sub> | JavaScript<br><sub>node-postgres</sub> | Python<br><sub>psycopg_pool</sub> |
|---|---|---|---|---|---|
| pool-point: 32,000 one-row queries | **177.5** | 198.2 | 232.2 | 295.5 | 1722 |
| pool-rows: 3,200 × 100 rows into structs | **34.4** | 36.0 | 41.4 | 85.5 | 179 |

- On macOS and Linux a Suraes task is a lightweight task that Suraes switches itself, on one
  thread per core, as Go and tokio do; a caller that waits for a connection or a reply
  costs no system thread. The pool takes no lock: a connection that comes back is
  handed straight to the caller that waited longest.
- These numbers need Suraes 0.3's runtime. With a thread per task
  (`SURAES_TASKS=threads`, and on Windows) pool-point takes about 209 ms.
- On Linux (arm64, in Docker on the same machine, the server in a container beside
  it): Suraes 238 / 40.8 ms, deadpool-postgres 268 / 45.3, pgxpool 325 / 56.2,
  node-postgres 441 / 110 (pool-point / pool-rows, median of 3 rounds).

</details>

To run them, with `PG_URL=postgres://user:pass@127.0.0.1:5432/db`: `suraes run` in
`bench/suraes` and `bench/suraes-pool`, `go run .` in `bench/go` and `bench/go-pool`,
`cargo run --release` (and `--bin pool`) in `bench/rust`, `python main.py` and `python
pool.py` in `bench/python` (with `psycopg[binary]` and `psycopg-pool`), `npm install &&
node main.js` (and `node pool.js`) in `bench/node`, and `bench/c/main.c` built against
libpq (with `?sslmode=disable`).

### Why it is fast

- Each statement is prepared once per connection (up to `statementCache`, 256 by
  default) and after that only bound and run. A statement that runs again costs one
  round trip, with no parsing or planning on the server. Pass `statementCache=0` behind
  PgBouncer in transaction mode.
- Results arrive in binary for integers, `double precision`, booleans, and `bytea`.
  Those values, and the strs of text columns, are made as each row arrives, while the
  next rows are still on their way.
- A read looks for the reply for up to 0.2 ms before the thread goes to sleep, so a
  quick reply is taken without a sleep and a wake-up (a round trip of a small
  statement is about a third shorter). How long it looks follows how long replies
  take; it costs that much CPU while waiting. The connections of a pool do not look:
  there the processor is shared with the other tasks and the server.
- `pipelined` sends statements while the program is still adding them, and reads
  replies while it sends, so a pipeline of any size cannot stall on full socket
  buffers. `copyRows` does the same for COPY, in the binary format.

## Install

```sh
suraes add postgres            # or postgres@0.6.1
```

postgres 0.6 needs Suraes 0.6. With Suraes 0.5, use postgres 0.4.0: `suraes add postgres@0.4.0`.

## Quick start

```suraes
import pkg.postgres

@derive(Record)
struct Todo {
    id: Int
    title: String
    done: Bool
}

fun main() -> Result[(), Error] {
    let db = postgres.connectUrl("postgres://app:secret@127.0.0.1:5432/app")?
    db.migrate("migrations")?                    // 001_todo.up.sql, 002_….up.sql, …
    db.execute("insert into todo (title) values ($1)", [postgres.Value.text("write the docs")])?
    let todos: [Todo] = db.queryAs("select id, title, done from todo order by id")?
    for t in todos {
        print("{t.id} {t.title} {t.done}")
    }
    ok(())
}
```

A PostgreSQL client in Suraes. It speaks the wire protocol (version 3) over `std.net`,
encrypted with `std.tls` (TLS 1.3, written in Suraes), and needs no C library (no
libpq, no OpenSSL). It is tested against PostgreSQL 17; the SCRAM login needs
PostgreSQL 10 or later.

<table>
  <tr>
    <td width="33%" valign="top"><b>No libpq, no OpenSSL</b><br>The wire protocol, SCRAM and TLS 1.3 written in Suraes. One static binary.</td>
    <td width="33%" valign="top"><b>Rows into your structs</b><br><code>queryAs</code> fills <code>@derive(Record)</code> structs while rows arrive.</td>
    <td width="33%" valign="top"><b>Pools for tasks</b><br><code>postgres.pool</code> hands a returned connection straight to the next caller.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><b>Migrations</b><br>Numbered SQL files, checksummed, under an advisory lock, with rollbacks.</td>
    <td width="33%" valign="top"><b>Pipelines and COPY</b><br>Many statements in one round trip; binary COPY for bulk loads.</td>
    <td width="33%" valign="top"><b>LISTEN/NOTIFY</b><br>Notifications, query logs, and cancelling a running statement.</td>
  </tr>
</table>

## What it does

| | |
|---|---|
| Connect | `postgres.connect(addr=, user=, password=, database=, timeout=, readTimeout=, options=, statementCache=)` or `postgres.connectUrl("postgres://user:pass@host:5432/db?application_name=api")`. A unix socket as libpq names it: `addr="/var/run/postgresql"` (the directory; `/tmp:5433` with a port) or the socket file, `postgres://user@%2Fvar%2Frun%2Fpostgresql/db`, or `?host=/var/run/postgresql`. Login with SCRAM-SHA-256 (with channel binding over TLS), MD5 or cleartext |
| TLS | `sslmode=` `disable`, `allow`, `prefer` (the default), `require`, `verify-ca`, `verify-full`; `sslrootcert=` a PEM file or `system`; `channel_binding=` `disable`, `prefer`, `require`. Parameters of `connect` and `pool` too; `db.encrypted()` |
| Queries | `query(sql, params)` → `Rows`, `queryRow` (one row, or `.noRows`), `execute` (rows changed), `batch(sql)` (several statements, no parameters) |
| Parameters | `$1`, `$2`, … from a `[Value]`: `.null` `.bool` `.int` `.double` `.text` `.bytes`. A value is never pasted into the SQL. `quoteIdent` and `quoteLiteral` are for names you build into SQL yourself |
| Into your structs | `let todos: [Todo] = db.queryAs(sql, params)?` for a `@derive(Record)` struct: each field from the column of its name, read while the rows arrive; `rows.records()` for a result already received |
| Reading rows | `rows.row(i)`, `rows.first()`, `rows.rows()`; by name `r.int("id")`, `r.text`, `r.double`, `r.bool`, `r.bytes`, `r.get` (text or `nil`), `r.isNull`; by position `r.intAt(0)`, …; `rows.decode[T]()` into your own `@derive(Json)` struct |
| Streaming | `queryEach(sql, params) { row -> … }` reads rows as they arrive, without holding the whole result |
| Transactions | `transaction { tx -> … }` commits on `ok` and rolls back on `err`; nested, it uses a savepoint. Also `begin`, `commit`, `rollback`, `savepoint`, `rollbackTo`, `release`, `inTransaction()` |
| Migrations | `migrate(dir)`, `migrateList(list)`, `rollbackMigrations(dir, steps=)`, `migrationStatus(dir)` |
| Pipelines | `pipelined { p -> p.add(sql, params) }` sends each statement as it is added, all in one round trip and one transaction, and returns their `[Rows]`; `pipeline(p)` for a `Pipeline` built first |
| COPY | `copyRows(table, columns) { w -> … }` writes rows with `w.int`, `w.text`, `w.double`, `w.bool`, `w.bytes`, `w.null`, `w.endRow()`, in PostgreSQL's binary format when every column has one; `copyFrom("copy t from stdin") { w -> … }` in text; `copyIn(sql, rows)`; `copyOut(sql)` → text |
| LISTEN/NOTIFY | `listen`, `unlisten`, `notify(channel, payload)`, `notifications(timeout=)` → `[Notification]` |
| Extension types | `Value.typed(oid, bytes)` (a parameter in a type's binary form), `readInBinary(oids)` on a client or pool (their results and COPY in binary), `r.rawAt(k)` (a value's bytes, no copy): what the [`pgvector`](../pgvector/) package decodes with |
| Query log | `onQuery { e -> print(e) }`: SQL, parameter count, time, and rows of every statement; `onQuery { e -> e.log() }` writes them with `std.log` (debug, failures as warnings); `onNotice { m -> … }` for the server's notices |
| Cancel | `db.cancelToken()`, then `token.cancel()` from another task; the statement fails with `57014` |
| Pool | `postgres.poolUrl(url, size=10)` or `postgres.pool(…)`: connections shared by tasks; `db.with { c -> … }`, `transaction`, `execute`, `batch`, `queryAs`, `stats()`, `close()` |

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
  transaction, so a migration that fails leaves nothing half done. A file whose first
  line is `-- no transaction` runs outside one, for statements such as `CREATE INDEX
  CONCURRENTLY`.
- Applied migrations are recorded in the table `suraes_migrations` with a SHA-256 of
  their SQL. A file changed after it was applied is an error, not a silent skip.
- A PostgreSQL advisory lock is held while migrating. Two copies of a program that
  start at once do not both migrate.
- `rollbackMigrations(dir, steps=1)` runs the `down` files of the newest migrations.
  Rolling back a migration that has no `down` file is an error.
- `migrationStatus(dir)` lists every migration with whether and when it was applied.
- `migrateList([migrate.Migration(…)])` takes the migrations from the program instead
  of a folder, so one binary carries its schema.

### Pool

A `Client` is one connection for one task at a time. Tasks that share connections use a
`Pool`:

```suraes
let db = postgres.poolUrl(env.var("DATABASE_URL") ?? "", size=8)?
scope {
    for id in ids {
        spawn {
            db.execute("update item set seen = now() where id = $1", [postgres.Value.int(id)])
        }
    }
}
let items: [Item] = db.queryAs("select id, name from item")?
let total = db.with { c ->
    let r = c.queryRow("select count(*) as n from item")?
    r.int("n")
}?
```

- `db.with { c -> … }` takes a connection that is not in use, runs the closure with
  it, and gives it back, also when the closure panics. When all `size` are in use it
  waits: without limit by default, or up to `waitTimeout` seconds, then `.pool`.
- The first connection is opened by `pool`/`poolUrl`, so a wrong address or password
  shows at once; the others when they are needed.
- A connection comes back as it was taken: a transaction left open is rolled back
  (and `with` returns `.pool`, so the bug shows), and `onQuery`/`onNotice` set inside
  the closure are removed. `SET` and `LISTEN` stay with the connection: for
  notifications, use a `Client` of its own (`pool.connect()` opens one with the pool's
  settings).
- A connection that broke, that the server closed while it was not in use (a restart,
  `idle_session_timeout`), or that is older than `maxLifetime` (an hour by default) is
  replaced by a new one. Looking costs no round trip.
- Read `Rows` and `Row` into values inside the closure (or use `queryAs`): they read
  from the connection's objects.
- `db.stats()`: connections open, in use, opened in all, and how often a caller
  waited. `db.close()` closes them; the pool also closes them when it is no longer
  used.

### Errors

Every call returns `Result[_, PgError]`:

- `.connect` and `.auth`: the connection or the login failed.
- `.io`: the connection failed or timed out during a query.
- `.server(code, message)`: the server refused the statement. `e.code()` is the
  SQLSTATE, like `23505` for a duplicate key.
- `.decode`: a column is missing or holds another type than the one asked for.
- `.noRows`: `queryRow` found nothing.
- `.migration`: a migration cannot be read, applied, or rolled back.
- `.pool`: the pool is closed, no connection was free within `waitTimeout`, or a
  closure left a transaction open.
- `.protocol`: the server sent bytes that are not the protocol.

After a `.server` error the client is still usable. After an `.io` or `.protocol`
error the connection is closed, and later calls return `.io` saying so.

## Limits

Not yet:

- No TLS 1.2 (PostgreSQL 12 and later with OpenSSL 1.1.1 or later speak TLS 1.3), no
  client certificates (`sslcert`, `sslkey`), no `sslnegotiation=direct`.
- No GSSAPI or Kerberos login, no `COPY … FROM` of binary format, and
  no replication protocol.

## Tests

```sh
suraes test                                                # protocol and parsing; live tests do nothing
PG_URL=postgres://user:pass@127.0.0.1:5432/db suraes test  # and against a server
```

`tests/tls_test.sur` needs a server with `ssl=on`: `PG_TLS_URL` (as `PG_URL`), and
`PG_TLS_CA`, the root that signed the server's certificate (made for `127.0.0.1`);
`PG_MD5_URL`, if set, a user that logs in with MD5. `tests/unix_test.sur` needs
`PG_SOCKET_DIR`, the directory of the server's socket (`PG_SOCKET_PASSWORD` if it asks
for one).

The live tests use temporary tables only and leave the database's own tables alone.

## Trademarks

This is an independent client for [PostgreSQL](https://www.postgresql.org/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the PostgreSQL project. Postgres, PostgreSQL and the Slonik Logo are trademarks or registered trademarks of the PostgreSQL Community Association of Canada.

## License

Apache 2.0.

<sub>PostgreSQL is a trademark of its owner (the PostgreSQL Community Association). This package is not made, endorsed or supported by them; the logo is shown only to say what the package talks to. The Suraes logo belongs to the Suraes project.</sub>
