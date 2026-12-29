# neo4j

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/neo4j-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for Neo4j**, and for Memgraph, which speaks the same protocol. Nodes come back as your structs, and a transaction is tried again when that
is safe.

```sh
suraes add neo4j             # or neo4j@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.neo4j

@derive(Record)
struct Person {
    name: String
    born: Int?
}

fun main() -> Result[(), Error] {
    let db = neo4j.connect("neo4j://localhost", user: "neo4j", password: "…")?
    db.run("MERGE (p:Person \{name: $name\}) SET p.born = $born", ["name": .text("Siti"), "born": .int(1990)])?
    let people: [Person] = (db.run("MATCH (p:Person) RETURN p", reads: true)?).records()?
    for p in people {
        print("{p.name}, {p.born ?? 0}")
    }
    db.close()
    ok(())
}
```

One client is enough for all tasks of a program. Inside a Suraes string, the braces of Cypher are written `\{` and `\}`.

| Address | |
|---|---|
| `neo4j://host` | a cluster or a single server: the servers say who takes writes and who reads |
| `bolt://host` | exactly this server; Memgraph needs this one |
| `neo4j+s://…`, `bolt+s://…` | encrypted, with a checked certificate, as in Aura. `roots:` names a PEM file with your own authority |
| `neo4j+ssc://…`, `bolt+ssc://…` | encrypted, with any certificate: no protection from somebody in between |

## What there is

| | |
|---|---|
| `run` | one statement, and its rows |
| `write`, `read` | a transaction: all of it happens, or nothing |
| `each` | gives you the rows one by one, for more than fit into memory |
| `bookmarks`, `see` | what another client has to have seen |

`run` and `each` take `reads: true` for a statement that only reads. In a cluster it then goes to a server that is not busy with writes.

What `run` returns has `rows`, `columns`, `changes` (`["nodes-created": 2]`), `notices` (what Neo4j remarks: a label that does not exist, an index that
is missing) and, for `EXPLAIN` and `PROFILE`, `plan`.

## Rows

`records()` fills your structs: each field from the column of its name. When a row is one node, one relationship or one map, the fields are its
properties, and one that is not there is `nil`. A field can be a struct itself:

```suraes
@derive(Record)
struct Pair {
    a: Person
    friend: String
}

let pairs: [Pair] = (db.run("MATCH (a:Person)-[:KNOWS]->(b) RETURN a, b.name AS friend")?).records()?
```

Without structs there are `row.text("name")`, `int`, `double`, `bool`, `node`, `relationship`, `open` for what is inside a list or a map, and `get` for
the value itself.

## Values

| Cypher | Value |
|---|---|
| `STRING`, `INTEGER`, `FLOAT`, `BOOLEAN`, `null` | `.text("…")`, `.int(5)`, `.double(1.5)`, `.bool(true)`, `.null` |
| `LIST`, `MAP` | `.list([.int(1), .int(2)])`, `.map(["a": .int(1)])` |
| `ZONED DATETIME` | `neo4j.moment(time.now())` |
| `DATE`, `DURATION` | `neo4j.day("2026-12-27") ?? .null`, `.duration(neo4j.Duration(days: 3))` |
| `POINT` | `neo4j.place(longitude: 106.8, latitude: -6.2)` |
| `BYTES`, `VECTOR` | `.bytes(…)`, `.vector(neo4j.Vector(items: numbers))` |

`neo4j.value(x)` turns anything with `@derive(Json)` into a value. So a list of structs goes into the database with one statement:

```suraes
db.run("UNWIND $people AS p CREATE (n:Person) SET n = p", ["people": neo4j.value(people)])?
```

## Transactions

```suraes
db.write { tx ->
    let from = tx.run("MATCH (a:Account \{id: 1\}) SET a.sum = a.sum - 50 RETURN a.sum AS sum")?
    if from.count() == 0 || from.rows[0].int("sum")? < 0 {
        return err(.invalid("not enough"))
    }
    tx.run("MATCH (a:Account \{id: 2\}) SET a.sum = a.sum + 50")
}?
```

An error undoes everything. The function may run more than once, so it should change nothing but the database:

- After a deadlock, or when the server hands its role to another one, all of it is done again, for up to `retry:` seconds (30).
- When the connection is lost before the commit, too: nothing has happened yet.
- When it is lost **during the commit**, nobody knows whether it happened. That is the error `.unsure`, and it is up to you. The same holds for a `run`
  that may write. With `MERGE` in place of `CREATE` it does no harm to do it again.

A client sees what it has written itself, also when the next statement goes to another server.

`e.code()`, `e.isConstraint()` and `e.isTransient()` tell errors apart. A transaction may take `timeout:` seconds (60), then the server stops it.

## What it does not do

- No logins but user and password, or none.
- No compression, and no migrations.
- A node cannot be a parameter. Find it again by an id of your own.

## Tested

The same tests pass on Neo4j 2026.11 and Memgraph 3.15: every type there and back, nodes and paths, transactions that are undone, rows that are not read
to the end, and 16 tasks that run into deadlocks on purpose, without an addition lost. TLS was tried with Memgraph.

Lost connections, a leader that changes and servers that die were tried with a played cluster, which is a part of the tests.

Not tried: a real cluster, and Aura. Its speed is not measured yet.

```sh
NEO4J_URL=neo4j://localhost NEO4J_USER=neo4j NEO4J_PASSWORD=… suraes test     # without it, only the tests that need no server run
```

## Trademarks

This is an independent client for [Neo4j](https://neo4j.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Neo4j, Inc.. Neo4j® and Cypher® are trademarks of Neo4j, Inc.
