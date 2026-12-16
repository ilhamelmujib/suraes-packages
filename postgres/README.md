# postgres

```sh
suraes add postgres --git https://github.com/ilhamelmujib/suraes-packages.git --tag postgres-v0.1.0 --dir postgres
```

```suraes
import pkg.postgres

@derive(Json)
struct Todo {
    id: Int
    title: String
    done: Bool
}

fun main() -> Result[(), Error] {
    let db = postgres.connectUrl("postgres://app:secret@127.0.0.1:5432/app")?
    db.migrate("migrations")?                    // 001_todo.up.sql, 002_….up.sql, …
    db.execute("insert into todo (title) values ($1)", [postgres.Value.text("write the docs")])?
    let todos: [Todo] = (db.query("select id, title, done from todo order by id")?).decode()?
    for t in todos {
        print("{t.id} {t.title} {t.done}")
    }
    ok(())
}
```

A PostgreSQL client in suraes. It speaks the wire protocol (version 3) over `std.net`
and needs no C library (no libpq). It is tested against PostgreSQL 17; the SCRAM
login needs PostgreSQL 10 or later.

## What it does

| | |
|---|---|
| Connect | `postgres.connect(addr=, user=, password=, database=, timeout=, readTimeout=, options=, statementCache=)` or `postgres.connectUrl("postgres://user:pass@host:5432/db?application_name=api")`. Login with SCRAM-SHA-256 or cleartext |
| Queries | `query(sql, params)` → `Rows`, `queryRow` (one row, or `.noRows`), `execute` (rows changed), `batch(sql)` (several statements, no parameters) |
| Parameters | `$1`, `$2`, … from a `[Value]`: `.null` `.bool` `.int` `.double` `.text` `.bytes`. A value is never pasted into the SQL. `quoteIdent` and `quoteLiteral` are for names you build into SQL yourself |
| Reading rows | `rows.row(i)`, `rows.first()`, `rows.rows()`; by name `r.int("id")`, `r.text`, `r.double`, `r.bool`, `r.bytes`, `r.get` (text or `nil`), `r.isNull`; by position `r.intAt(0)`, …; `rows.decode[T]()` into your own `@derive(Json)` struct |
| Streaming | `queryEach(sql, params) { row -> … }` reads rows as they arrive, without holding the whole result |
| Transactions | `transaction { tx -> … }` commits on `ok` and rolls back on `err`; nested, it uses a savepoint. Also `begin`, `commit`, `rollback`, `savepoint`, `rollbackTo`, `release`, `inTransaction()` |
| Migrations | `migrate(dir)`, `migrateList(list)`, `rollbackMigrations(dir, steps=)`, `migrationStatus(dir)` |
| Pipelines | `pipeline(p)` sends many statements in one round trip and returns their `[Rows]` |
| COPY | `copyFrom("copy t from stdin") { w -> … }` writes rows with `w.int`, `w.text`, `w.double`, `w.bool`, `w.bytes`, `w.null`, `w.endRow()`; `copyIn(sql, rows)`; `copyOut(sql)` → text |
| LISTEN/NOTIFY | `listen`, `unlisten`, `notify(channel, payload)`, `notifications(timeout=)` → `[Notification]` |
| Query log | `onQuery { e -> print(e) }`: SQL, parameter count, time, and rows of every statement; `onNotice { m -> … }` for the server's notices |
| Cancel | `db.cancelToken()`, then `token.cancel()` from another task; the statement fails with `57014` |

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

### Errors

Every call returns `Result[_, PgError]`:

- `.connect` and `.auth`: the connection or the login failed.
- `.io`: the connection failed or timed out during a query.
- `.server(code, message)`: the server refused the statement. `e.code()` is the
  SQLSTATE, like `23505` for a duplicate key.
- `.decode`: a column is missing or holds another type than the one asked for.
- `.noRows`: `queryRow` found nothing.
- `.migration`: a migration cannot be read, applied, or rolled back.
- `.protocol`: the server sent bytes that are not the protocol.

After a `.server` error the client is still usable. After an `.io` or `.protocol`
error the connection is closed, and later calls return `.io` saying so.

### Speed

- Each statement is prepared once per connection (up to `statementCache`, 256 by
  default) and after that only bound and run. A statement that runs again costs one
  round trip, with no parsing or planning on the server. Pass `statementCache=0` behind
  PgBouncer in transaction mode.
- Results arrive in binary for integers, `double precision`, booleans, and `bytea`.
  Values are read from the bytes received only when you ask for them.
- A pipeline sends while it reads, so a pipeline of any size cannot stall on full
  socket buffers.

## Benchmarks

The same five workloads written with this package and with libpq in C (`bench/`),
against a local PostgreSQL 17 over TCP on an Apple M5. Best of 5 runs, in
milliseconds; lower is better. The ranges come from repeated runs.

| Workload | What it does | suraes `postgres` | libpq (C) |
|---|---|---|---|
| point | 20,000 queries `select $1::int + 1`, one row each | 309–312 | 310–312 |
| rows | 10 × 100,000 rows of 4 columns, read by position | **183–185** (streaming, `queryEach`) | 212–213 |
| rows-all | the same, the whole result first, read by column name | 255–260 | (no equivalent) |
| insert | 10,000 inserts of 4 parameters in one transaction | **165–167** | 167–169 |
| pipeline | 10 pipelines of 1,000 inserts | 15.6 | 15.0–15.4 |
| copy | `COPY FROM STDIN` of 200,000 rows | 53–64 | 46–57 |

What this shows:

- **rows:** reading rows as they arrive is about 14% faster than libpq, which holds the
  whole result first. If you also hold the whole result and read by column name
  (`rows-all`), it is slower than libpq.
- **insert:** about 1% faster.
- **point, copy:** the same as libpq. Most of the time is the round trip and the
  server; the copy numbers vary more between runs than between the two clients.
- **pipeline:** about 2–4% slower.

To run them: `PG_URL=postgres://user:pass@127.0.0.1:5432/db suraes run` in
`bench/suraes`, and `bench/c/main.c` built against libpq with the same URL plus
`?sslmode=disable`.

## Limits

These are not in 0.1:

- **No TLS.** The connection is never encrypted, and `sslmode` in a URL is ignored. Use
  it on a local machine, a private network, or through a TLS tunnel.
- **One client per task.** A `Client` is one connection; give each task its own. There
  is no connection pool yet.
- No MD5 or Kerberos login, no `COPY … FROM` of binary format, and no replication
  protocol.

## Tests

```sh
suraes test                                                # protocol and parsing; live tests do nothing
PG_URL=postgres://user:pass@127.0.0.1:5432/db suraes test  # and against a server
```

The live tests use temporary tables only and leave the database's own tables alone.

License: Apache 2.0.
