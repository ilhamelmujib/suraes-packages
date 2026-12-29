# surrealdb

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/surrealdb-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Your structs are the records, and a broken connection never does anything twice:** SurrealDB with transactions that are tried again when that is safe, relations, and live queries that say when they missed something.

```sh
suraes add surrealdb           # or surrealdb@0.1.0
```

Needs Suraes 0.7, and SurrealDB 3 or 4.

```suraes
import pkg.surrealdb
import pkg.surrealdb.{Id, Moment}

@derive(Json, Record)
struct Person {
    name: String
    age: Int
    born: Moment?
    friend: Id?
}

fun main() fails {
    let db = surrealdb.connect("ws://localhost:8000", namespace: "shop", database: "main", login: .root(user: "root", password: "secret"))?

    let ann = db.create("person", Person(name: "Ann", age: 30, born: nil, friend: nil))?
    db.save(surrealdb.id("person", "bo"), Person(name: "Bo", age: 17, born: nil, friend: some(ann)))?

    let adults: [Person] = db.query("SELECT * FROM person WHERE age >= $n", ["n": .int(18)])?
    for p in adults {
        print("{p.name}, {p.age}")
    }
    db.close()
}
```

One `Database` is enough for all tasks of a program. All go over one connection, which is opened again when it breaks.

`login:` is `.root`, `.namespace`, `.database`, `.token`, or `.person("account", ["name": …])` for people who are records themselves.

## Records

| | |
|---|---|
| `create(table, record)` | a new one, and its id |
| `insert(table, records)` | many, all of them or none |
| `save(id, record)` | keeps it as this one, new or not |
| `change(id, fields)` | only these fields |
| `get(id)`, `remove(id)` | |
| `relate(ann, "wrote", book)` | for queries such as `$ann->wrote->book` |

**Types stay what they are.** An `Id` is a link and a `Moment` is a datetime in the database, where plain text would be neither. A field that is `nil` is `NONE`, which `option<…>` wants, and never `NULL`, which it refuses. `surrealdb.id("person", 7)` and `surrealdb.id("person", "7")` are two records, as they are for SurrealDB.

A field `startedAt` also reads `started_at`. When you write, the name is that of the field; `@json("started_at")` gives it another.

`surrealdb.parse("person:7")` reads an id from outside, such as the address of a page. It is `nil` for anything that is no simple id.

## Queries

| | |
|---|---|
| `query`, `first` | records as structs |
| `value` | anything else: `RETURN count(person)` |
| `values` | what each of several statements gave |
| `each(text) { p -> … }` | one after another while the server still reads, for more than fits in memory |

Values go beside the text as `$names`, never into it: `.int`, `.text`, `.double`, `.bool`, `.id`, `.moment`, `.decimal("19.90")`, `.bytes`, `.uuid`, `.duration`, `.list`, `.map`, `.table`. Whatever a query gives can be sent back as it is, also places and ranges.

When one of several statements fails, the error is the one that caused it, with its number.

## Transactions

```suraes
db.transaction { t ->
    let a: Account = t.get(from)? ?? return err(.invalid("no account"))
    t.change(from, ["left": a.left - 10])?
    t.create("payment", Payment(from: from, amount: 10)).map { _ -> () }
}?
```

All of it happens, or nothing. It runs again when somebody else changed the same records meanwhile, so it should do nothing else than work with `t`.

**`once` is for what must not happen twice:**

```suraes
let isNew = db.once("order/{id}") { t ->
    t.values("UPDATE stock:tea SET n -= 3").map { _ -> () }
}?
```

A lost answer, a second start, or two programs at the same time: it is done one time. The names are kept in a table of its own, `_suraes_once`.

[`examples/shop.sur`](examples/shop.sur) sells the last three tickets to five buyers.

## Live queries

```suraes
let changes = db.live("LIVE SELECT * FROM person WHERE age > $n", ["n": .int(17)])?
while let some(c) = changes.next()? {
    when c.kind {
        .gap -> reload()                       // the connection was away
        .deleted -> forget(c.id)
        _ -> show(c.record()?)
    }
}
```

After a broken connection, a live query begins again by itself. SurrealDB does not repeat what happened meanwhile, so you get a `.gap`: read again what you show.

## Good to know

- Reading is done again when an answer is lost. `create`, `insert`, `relate`, and queries that change something are **not**: you get an error `.connect`. `save`, `change` and `remove` do the same twice, so they are sent again.
- `e.isTaken()` says that the id, or the value of a unique index, is there already.
- SurrealDB 3 gets slow with many records in one transaction: there, `insert` 1000 at a time. Version 4 takes 50 000 at once in a second.
- `Decimal` in a struct is written as text. For a field of the type `decimal`, use a query with `.decimal("19.90")`.

## How it was checked

**With the real SurrealDB** 4.0.2, 3.3.5 and 3.0.5: `sh tests/server.sh` does it again.

- A connection that was cut before and after each step of `once`, ten ways in all: the change was made exactly once each time.
- Eight tasks that count with one record at the same time: none of 160 steps was lost.
- 21 odd ids, such as `` a`b ``, an empty one, and `7` as text, are the same for the server and for you.
- 1000 changes through a live query, in order; and a live query whose connection was cut.
- An encrypted connection, with a certificate of our own.

**Not tried:** SurrealDB Cloud, and a cluster of several servers.

## Trademarks

This is an independent client for [SurrealDB](https://surrealdb.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by SurrealDB Ltd. SurrealDB is a trademark of SurrealDB Ltd.
