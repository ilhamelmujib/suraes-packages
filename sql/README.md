# sql

**SQL files that become typed functions, checked before the program runs,** as with sqlc and Room. You write SQL; a column that does not exist, a
parameter that is not used, or a NULL you did not expect is an error at your desk. PostgreSQL itself does the checking.

```sh
suraes add sql         # or sql@0.1.0
```

Needs Suraes 0.7 and a PostgreSQL to check against, such as the one you develop with.

## Quick start

The queries, `queries/todos.sql`:

```sql
-- What an owner still has to do.
-- openTodos(owner) -> many
select id, title, due_at from todo where owner = :owner and not done
```

The step that writes the functions, `tools/queries.sur`:

```suraes
import pkg.sql

fun main() {
    sql.generate("postgres://postgres@127.0.0.1:5432/postgres").unwrap()     // queries/ → src/queries.sur
}
```

Run `suraes run tools/queries.sur`, again after a query or a migration changes, and keep `src/queries.sur` in Git. Then:

```suraes
import queries

for t in queries.openTodos(db, 7)? {
    print("{t.id} {t.title} {t.dueAt ?? "any time"}")
}
```

`db` is a `Client` of [postgres](../postgres), also in a transaction. With a wrong name in the SQL, nothing is written:

```
queries/todos.sql:2: openTodos: column "titel" does not exist
```

## The line above a query

`-- name(parameters) -> result`. In the SQL a parameter is `:name`; `name?` in the line lets it be `nil`.

| Result | The function gives |
|---|---|
| `-> many` | a list |
| `-> one` | the first row; `PgError.noRows` when there is none |
| `-> maybe` | the first row or `nil` |
| `-> count` | how many rows were changed |
| nothing | nothing |

- A row is a struct named after the query (`OpenTodosRow`), or as you say: `-> many Todo`. Two queries may give the same struct when their columns
  are the same.
- **A struct of your own:** `-- import pkg.shop_api.{Todo}` in the file, and `-> many Todo` fills it. A field that no column gives, or one that
  cannot hold NULL where the column can, does not compile.
- A single column without a struct is the value itself: `-> many` of an `id` gives `[Int]`.
- `due_at` becomes `dueAt`.
- Comments right above the line become the documentation of the function.

SQL that several queries share is a part, and `{todo}` puts it in:

```sql
-- part todo
id, title, due_at

-- todoOf(id) -> maybe Todo
select {todo} from todo where id = :id
```

## NULL

A column that the table declares `not null` is never `nil`; any other may be. The far side of a `left join` may be `nil` too, and where it is not
clear, a column counts as one that may. PostgreSQL does not say it for what is computed, so you do, in the name:

```sql
select count(*) as "waiting!", lower(name) as "name?" from …
```

`!` is never `nil` and `?` may be. A NULL that comes in spite of a `!` is a `PgError`, not a wrong value.

## Types

| PostgreSQL | Suraes |
|---|---|
| `smallint`, `integer`, `bigint` | `Int` |
| `real`, `double precision` | `Double` |
| `boolean` | `Bool` |
| `bytea` | `[UInt8]` |
| lists of whole numbers and of text, as parameters (`id = any(:ids)`) | `[Int]`, `[String]` |
| pgvector's `vector`, as a parameter | `[Double]` |
| all others: `text`, `uuid`, dates, `json`, `numeric`, enums, … | `String`, as PostgreSQL writes it |

When PostgreSQL picks another type for a parameter than you want, say it: `:seconds::int`.

## What the step does to the server

It makes a database of its own (`sql_check_…`), runs `migrations/` in it, asks about each query without running it, and drops the database. Your
databases are not touched. The user must be allowed to create a database, and what a migration does to the whole server, such as `create role`,
stays. When the step is killed halfway, the empty `sql_check_…` database stays too.

For a folder of queries in each part of a program, open once:

```suraes
let checker = sql.open(url, migrations: "migrations")?
checker.write("src/accounts", out: "src/accounts/repository.sur")?
checker.write("src/orders", out: "src/orders/repository.sur")?
checker.close()
```

## Limits

- PostgreSQL only; SQLite is meant to come next.
- A query is fixed. One that is put together while the program runs is still a call of `postgres`.
- A slice of an array with names (`a[x:y]`) reads as a parameter: write `a[x : y]`.

[`examples/helpdesk`](../examples/helpdesk) has all its SQL this way.
