# tenant

Many customers in one database, and none sees another's rows, also when a query forgets to ask for its own.

```sh
suraes add tenant               # writes tenant = "0.1" in suraes.toml
```

Each table with rows of customers has a column that says whose they are. PostgreSQL does the rest, with its row rules:

```suraes
import pkg.tenant

let shops = tenant.open(pool, itself: "shop", shared: ["plan"])
shops.guard()?                                              // after the migrations, at each start

shops.within(7) { c ->
    c.query("select title from article")                    // only those of shop 7
    c.execute("insert into article (title) values ('Tea')") // belongs to shop 7 by itself
}?
```

- **`within(id)`** is a transaction in which only the rows of this tenant are there, to read, change and remove. It cannot give a
  row to another one. `enter(c, id)` does it for a transaction that is open already.
- **`guard()`** writes the rules for every table that has the column `tenant_id` (or `column:`), also for tables that a later
  migration adds. It leaves those that are there. For a project where only migrations change the database, `sql()` gives its SQL.
- **A table without the column** cannot be reached from `within` at all, so one that somebody forgot fails at the first query
  and shows nothing. Name those for everybody in `shared`, to read only. `itself` is the table with the tenants: each reads
  its own row.
- **`acrossAllTenants`** sees everything: for signing in, before it is known whose person it is, and for work on all of them.

The user of the pool makes a role, `app_tenant`, which `within` changes to; it must be allowed to.

## A test that finds holes

```suraes
@test fun noTenantSeesAnother() {
    assertEq(pool.with { c -> shops.faults(c) }.unwrap(), [])
    assertEq(pool.with { c -> shops.looseKeys(c) }.unwrap(), [])
}
```

`faults` names tables without a rule, views and tables that every tenant can reach, and rules of your own that open more.
`looseKeys` names foreign keys by which a row may hang under one of another tenant, since PostgreSQL checks keys without the
rules. A key of both columns closes that: `foreign key (tenant_id, article_id) references article (tenant_id, id)`.

What it does not hide: that a value is taken in a column that is `unique` over all tenants. And it is for queries that you wrote:
somebody who can run SQL of their own in `within` can leave it.

## Whose is this request?

From the token of the person who is signed in, or from the name of the server:

```suraes
let name = tenant.nameIn(req.header("host") ?? "", under: "example.com")      // "acme" for acme.example.com
```

When a customer picks a name, `tenant.isName(name)` refuses what people would take for yours: `www`, `login`, `support`.

[`examples/shops.sur`](examples/shops.sur) has two shops and a query that forgets to ask.
