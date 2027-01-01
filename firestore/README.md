# firestore

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.1" src="https://img.shields.io/badge/firestore-v0.1.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Cloud Firestore, the database of Firebase, for programs on a server:** documents as your own structs, transactions that run again when others were faster, and changes as they
happen.

```sh
suraes add firestore           # or firestore@0.1.1
```

Needs Suraes 0.7.

```suraes
import pkg.firestore

@derive(Json)
struct Order {
    customer: String
    total: Int
    paid: Bool = false
    note: String? = nil
}

fun main() fails {
    let db = firestore.connect(project: "shop")?

    db.set("orders/17", Order(customer: "Sari", total: 125000))?
    db.update("orders/17", [.set("paid", .bool(true)), .add("total", .int(5000)), .now("paidAt")])?

    let one: Order? = db.get("orders/17")?
    print(one?.total ?? 0)
    let large: [Order] = db.find("orders", only: .atLeast("total", .int(100000)), sort: [.down("total")], limit: 20)?
    print(large.count)
}
```

A collection is `orders`, or `customers/sari/orders` inside a document. A document is `orders/17`.

## Who the program is

It is found as in Google's own libraries:

1. the key file that `GOOGLE_APPLICATION_CREDENTIALS` names,
2. the person who ran `gcloud auth application-default login`,
3. in Google's cloud (Cloud Run, a virtual machine), the account of the computer.

`connect(account: text)` takes the text of a key file instead. The project comes from `project:`, from `GOOGLE_CLOUD_PROJECT`, or from the account.

For the emulator, set `FIRESTORE_EMULATOR_HOST=localhost:8080`; no account is needed. A program with an account may do everything: the security rules of Firebase are for apps, not
for servers.

## Reading

| | |
|---|---|
| `get(path)` | a document as a struct, or nil |
| `getAll(paths)` | many at once, in the same order |
| `find(collection, only:, sort:, limit:)` | the documents that fit, as structs |
| `doc(path)`, `docs(…)` | the same with their paths and times, as `Doc[Order]` |
| `each(collection, …) { d -> … }` | all of them, 300 at a time, as they were at the beginning |
| `count`, `sum`, `average` | reckoned by Firestore, without sending the documents |
| `collections(path)` | the names of the collections there |

Filters are `equals`, `differs`, `above`, `below`, `atLeast`, `atMost`, `oneOf`, `noneOf`, `has`, `hasAny` and `startsWith`, joined by `all` and `any`:

```suraes
let l: [Order] = db.find("orders", only: .all([.equals("paid", .bool(false)), .startsWith("customer", "Sa")]))?
```

`everywhere: true` looks in all collections with that name, whatever document they are in. Some queries need an index: then the error has the address of the page that makes it.

## Writing

| | |
|---|---|
| `set(path, row)` | the whole document, whatever was there |
| `create(path, row)` | only when there is none: else `isThere()` |
| `add(collection, row)` | with an id by chance; gives the path |
| `merge(path, row)` | only the fields of the struct |
| `update(path, edits)` | single fields: else `isMissing()` |
| `delete(path)` | not the collections in it |
| `batch()` | several writes: all or none |
| `load(rows)` | any number of documents, 500 at a time |

The edits are `set`, `remove`, `add`, `raise`, `lower`, `include` and `exclude` for lists, and `now`. `address.city` is a field inside another, and a name with other signs stands
in backticks: `` `first name` ``.

`update(…, unchanged: doc.updated)` is done only when nobody changed the document since you read it; else the error is `isChanged()`.

## Transactions

```suraes
db.transaction { tx ->
    let item: Item = tx.get("stock/tea")? ?? Item(left: 0)
    if item.left < 2 {
        err(SoldOut())?
    }
    tx.update("stock/tea", [.add("left", .int(-2))])?
    tx.add("sales", Sale(item: "tea", count: 2))?
}?
```

Read first, then write. When the closure fails, nothing is written, and its error comes out. When others were at the same documents, it is run again, so it must do nothing else that
matters. [examples/stock.sur](examples/stock.sur) lets ten people sell the same tea.

## Changes as they happen

```suraes
let orders: Watch[Order] = db.watch("orders", only: .equals("paid", .bool(false)))?
while let changes = orders.next()? {
    for c in changes {
        when c {
            .added(d) -> print("new: {d.path}")
            .changed(d) -> print("now {d.data.total}")
            .gone(path) -> print("done: {path}")
        }
    }
}
```

The first set is what is there already. A batch or a transaction comes as one set, never by halves. When the connection breaks, it goes on where it was, and tells nothing twice.
`orders.close()` ends it, from any task. `db.watch("orders/17")` watches one document.

## Fields

| Field | In Firestore |
|---|---|
| `String`, `Bool`, `Double` | the same |
| `Int` | all 64 bits |
| a list, a struct, `[String: T]` | a list, a map |
| `firestore.Time` | a time. A `String` stays a text, which does not sort among times |
| `firestore.Place`, `Reference`, `Bytes` | a place, another document, bytes |

A time, a reference or bytes also fill a `String`. A field that is nil is not written. Fields that the struct does not have are not looked at.

## When something fails

Many tasks can share one client: it opens a connection for each 90 calls. What does no harm twice is sent again by itself. `create`, and an `update` with `.add`, are not when it is
unknown whether they were done: the error is `UNAVAILABLE` then. `add` to a collection has no such doubt, as its id stays the same.

## What was tried

The tests run against Google's own emulator (1.23.0), and against a small server of ours that breaks connections and refuses. **It was not tried with a real Google project yet**, so
neither were the three ways to an account beyond the exchange of the pass, nor the limits of the real service.

Searching by vectors is missing, and so are the newer pipelines.

## Trademarks

This is an independent client for [Cloud Firestore](https://firebase.google.com/products/firestore), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Google. Firebase and Cloud Firestore are trademarks of Google LLC.
