# cassandra

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/cassandra-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for Apache Cassandra and ScyllaDB.** Each statement goes straight to a node that holds the row, and rows come back as your structs.

```sh
suraes add cassandra             # or cassandra@0.1.0
```

Needs Suraes 0.7.

```suraes
import std.time
import pkg.cassandra

@derive(Record)
struct Reading {
    at: String
    celsius: Double
}

fun main() -> Result[(), Error] {
    let db = cassandra.connect("10.0.0.1,10.0.0.2", user: "app", password: "…", keyspace: "weather")?
    db.execute("insert into reading (station, at, celsius) values (?, ?, ?)", [.text("Jakarta"), .at(time.now()), .double(31.5)])?
    let last: [Reading] = db.queryAs("select at, celsius from reading where station = ? limit 10", [.text("Jakarta")])?
    for r in last {
        print("{r.at}  {r.celsius}")
    }
    db.close()
    ok(())
}
```

One client is enough for all tasks of a program. It finds the other nodes by itself. Call `close` when you are done with it: its connections stay
open until then.

## What there is

| | |
|---|---|
| `query`, `queryAs`, `queryRow` | all rows, all rows as structs, the first row |
| `each` | gives you each row, page after page, for more rows than fit into memory |
| `page` | one page, and in `next` where the following one starts |
| `execute` | a statement without rows. With `if` in it, the answer is whether it was applied |
| `executeAll` | one statement for many lists of values, many at the same time: the fast way to write a lot |
| `batch` | several statements that take effect together |
| `nodes` | the nodes, and which are connected |
| `timeUuid` | a new `timeuuid` |

Statements with values are prepared once and remembered, so write a `?` for what changes, not the value itself.

## Values

A value is turned into the type of its column. One that does not fit is an error that names the column, before anything is sent.

| Column | Value |
|---|---|
| `text`, `ascii` | `.text("…")` |
| whole numbers, `counter`, `varint` | `.int(5)`; `.text("123456789012345678901234567890")` for more digits |
| `decimal` | `.text("12.50")` |
| `double`, `float` | `.double(1.5)` |
| `boolean`, `blob` | `.bool(true)`, `.bytes(…)` |
| `timestamp` | `.at(time.now())`, `.text("2026-12-27T10:39:37Z")`, or `.int` for milliseconds |
| `date`, `time`, `duration` | `.text("2026-12-27")`, `.text("10:39:37.5")`, `.text("1mo2d3h")` |
| `uuid`, `timeuuid`, `inet` | `.text("…")` |
| `list`, `set`, `tuple` | `.list([.int(1), .int(2)])` |
| `map` | `.map([(.int(1), .text("one"))])`; with texts as keys also `.fields(["a": .int(1)])` |
| user-defined types | `.fields(["city": .text("Bandung")])` |
| `vector<float, n>` | `.vector(numbers)` |

`.null` deletes what is in the column. `.unset` leaves it as it is.

In a struct, a `list`, `set` or `vector` fills a list, a user-defined type fills another struct with `@derive(Record)`, and a `map` fills a list of
structs with the fields `key` and `value`. A `timestamp` fills a `String`, a `Double` (seconds) or an `Int` (milliseconds). Cassandra keeps no empty
lists: one comes back empty, and in a field that can be `nil`, as `nil`.

## When a node fails

- A statement goes to a node that holds the row, and to another one when that node cannot be reached.
- When a node fails **while a statement is on its way**, nobody knows whether it was carried out. A `select` is asked again elsewhere. Anything else
  is an error, unless you say `idempotent: true`, which means that it may run twice without harm: `set a = ?` may, `set n = n + 1` may not.
- A failed node is tried again after half a second, then less and less often, up to every half minute. The list of nodes is read again every minute.

`e.isTimeout()`, `e.isUnavailable()` and `e.code()` tell errors apart.

**Consistency** is `localQuorum` unless you say otherwise, for the client or for one statement: `consistency: .one`.

## Connections

`encryption: .verified` uses TLS and checks the certificates; `roots:` names a PEM file with your own authority. Without it, the password goes over the
network readable.

Nodes in a cloud or in containers often tell addresses that cannot be reached from outside. `translate:` turns them into others:

```suraes
let db = cassandra.connect("db.example.com:9042", translate: some({ a: String -> if a == "10.0.0.7:9042" { "db7.example.com:9042" } else { a } }))?
```

## What it does not do

- Only the nodes of one datacenter are asked: that of the first node, or the one in `datacenter:`.
- No compression, and no logins but user and password.
- In ScyllaDB, tables with tablets (the default for new keyspaces) are not on the ring that the client looks at: statements still arrive, but often over one more node.
- No migrations.

## Tested

The same tests pass on Cassandra 5.0 and ScyllaDB 2026.4: every type there and back, pages, conditions, batches, tables that change under a prepared
statement, and the place of 70 keys on the ring against the server's own. On three nodes of ScyllaDB, the client chose for 30 of 30 rows the node that
the cluster names, and while a node was killed and came back, none of 170,000 statements that may run twice failed. TLS and passwords were tried with ScyllaDB.

Not tried: several datacenters, several nodes of Cassandra, and hosted services such as Astra or Amazon Keyspaces. Its speed is not measured yet.

```sh
CASSANDRA_HOSTS=127.0.0.1:9042 suraes test        # without it, only the tests that need no server run
```

## Trademarks

This is an independent client for [Apache Cassandra](https://cassandra.apache.org/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the Apache Software Foundation. Apache Cassandra is either a registered trademark or a trademark of the Apache Software Foundation in the United States and/or other countries.
