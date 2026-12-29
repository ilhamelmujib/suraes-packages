# sqlserver

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/sqlserver-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="works with" src="https://img.shields.io/badge/works%20with-SQL%20Server%202022-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for Microsoft SQL Server:** queries into your structs, bulk loads, transactions and a pool, with no ODBC driver to install. No other package.

```sh
suraes add sqlserver         # or sqlserver@0.1.0
```

Needs Suraes 0.7.

## Asking

```suraes
import pkg.sqlserver

@derive(Record)
struct Book {
    id: Int
    title: String
    price: Double?
}

fun main() -> Result[(), Error] {
    let db = sqlserver.connect("db.example.com", user: "app", password: "secret", database: "shop")?

    let r = db.query("insert book (title, price) output inserted.id values (@p1, @p2)", [.text("The Sea"), .text("12.50")])?
    print("book {r.row(0).int("id")?}")

    let books: [Book] = db.queryAs("select id, title, price from book where price < @p1", [.int(20)])?
    for b in books {
        print("{b.title}: {b.price}")
    }
    ok(())
}
```

A server fresh from its installer, or in a container, has a certificate nobody signed: `connect(…, encryption: .unverified)`, or in a URL

```suraes
let db = sqlserver.connectUrl("sqlserver://app:secret@localhost:1433?database=shop&TrustServerCertificate=true")?
```

| | |
|---|---|
| `query`, `queryRow`, `queryAll` | the rows, the first one, or every result of several statements |
| `queryAs[T]` | the rows as your structs |
| `queryEach` | each row as it arrives; when your closure returns an error, the server stops at once |
| `execute` | how many rows were changed |
| `batch` | a script, cut at its lines with `GO` |

Values are read with `text`, `int`, `double`, `bool`, `bytes`, `get` and `isNull`, by the name of their column or its place (`intAt(0)`). `text` reads every
type: `2026-12-27 10:39:37.550`, `12.50`, `0x00FF`.

## Many rows at once

```suraes
let n = db.insertInto("reading", ["sensor", "at", "value"]) { w ->
    for r in readings {
        w.int(r.sensor)
        w.text(r.at)            // "2026-12-27 10:39": the server reads it as the column's type
        w.double(r.value)
        w.endRow()?
    }
    ok(())
}?
```

The rows go in one stream. All of them arrive, or none. `insertRows` takes them as a list.

## Transactions

```suraes
db.transaction { t ->
    t.execute("update account set amount = amount - 10 where id = 1")?
    t.execute("update account set amount = amount + 10 where id = 2")
}?
```

It commits when the closure returns `ok`, and rolls back otherwise. One inside another undoes only its own part. When the server ends a transaction to let
another one go on, the error says `isDeadlock()`: run it again.

## Several tasks

```suraes
let db = sqlserver.poolUrl(url, size: 8)?
let books: [Book] = db.queryAs("select id, title, price from book")?
db.with { c -> c.insertRows("book", ["title"], rows) }?
```

The next user of a connection finds nothing of the last one: no temporary table, no `set` option, no open transaction.

## Good to know

- Errors are a `SqlServerError`. `.server(m)` has the server's number, text, line and procedure; `code()`, `isDuplicate()` and `isDeadlock()` are for the
  frequent questions.
- `connect(…, timeout: 5.0)`: a statement that says nothing for five seconds is stopped on the server too, and the connection goes on.
- Compare a `varchar` column with `.varchar("…")`. With `.text`, which is `nvarchar`, the server may read the whole table instead of using the index.
- SQL Server goes on with a script after some errors. `batch` returns the first one; put it into a `transaction` to undo the rest.
- `migrate("migrations")` applies `001_create_book.up.sql` and the ones after it once each, every one in a transaction.
- `onQuery` calls you after each statement, `onMessage` with what `print` says.

## Limits

- Only logins of the server itself: no Windows or Microsoft Entra sign-in.
- No named instances (`host\SQLEXPRESS`): give the port.
- `varchar` in Chinese, Japanese or Korean code pages is an error: `cast(… as nvarchar(max))` reads it. `nvarchar` and the UTF-8 collations have no limit.
- `geography`, `geometry` and `hierarchyid` come as their bytes; output parameters of procedures are not returned (`select` them).
- No Always Encrypted, no MARS.

## How it was checked

The tests ran against SQL Server 2022 (16.0.4335) in a container. Values of every type were compared with the text the server writes, the code page of each
collation with the one the server names, and each byte of twelve code pages with the character the server makes of it. Bulk loads, time limits, deadlines
in the middle of rows, transactions and the pool ran there too; answers cut into packets at every place, and a server that sends the client on, were played
by the tests. TLS was tried with a certificate signed by our own authority, with a wrong name, and with an unknown signer.

Not tried: `encryption: .strict` (TDS 8.0) beyond its TLS handshake, since the server in the container refuses it from Microsoft's own client too; Azure SQL;
SQL Server 2019 and older; a load by many clients. The speed was not measured.

## Trademarks

This is an independent client for [Microsoft SQL Server](https://www.microsoft.com/sql-server), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Microsoft. Microsoft, Azure and SQL Server are trademarks of the Microsoft group of companies.
