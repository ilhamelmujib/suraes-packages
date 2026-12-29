# dynamodb

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/dynamodb-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for Amazon DynamoDB:** your structs are the items, and conditions, updates and transactions are written in Suraes, not in JSON. No AWS SDK, no other package.

```sh
suraes add dynamodb          # or dynamodb@0.1.0
```

Needs Suraes 0.7.

## Items

```suraes
import pkg.dynamodb
import pkg.dynamodb.change
import pkg.dynamodb.cond as c

@derive(Json)
struct Order {
    customer: String
    at: String
    total: Double
    note: String? = nil
}

fun main() -> Result[(), Error] {
    let db = dynamodb.connect(region: "eu-central-1")?

    db.put("order", Order(customer: "ada", at: "2026-12-27T10:00", total: 12.5))?

    let p: dynamodb.Page[Order] = db.query("order", c.equals("customer", .text("ada")), newest: true, size: 20)?
    for o in p.items {
        print("{o.at}: {o.total}")
    }

    db.update("order", ["customer": .text("ada"), "at": .text("2026-12-27T10:00")], [change.set("note", .text("gift")), change.add("total", 3)])?
    ok(())
}
```

| | |
|---|---|
| `put`, `get`, `delete` | one item |
| `create` | writes it only when there is none with its key, and says whether it did |
| `update`, `updated` | changes fields; `updated` also returns the item |
| `query`, `scan` | one page; `p.next` goes into `after` of the next call |
| `each`, `eachOfAll` | every item, page after page, without holding all of them |
| `count` | how many a query finds |
| `getMany`, `writer` | many items, in as few requests as the server allows |
| `transaction` | up to 100 writes that all happen, or none |
| `createTable`, `state`, `deleteTable`, `tables`, `expireBy` | tables |
| `request` | any other operation, with its JSON |

## Conditions

```suraes
let mine = c.all([c.equals("customer", .text("ada")), c.begins("at", "2026-12")])
let open: dynamodb.Page[Order] = db.query("order", mine, filter: some(c.any([c.lacks("note"), c.above("total", .int(100))])))?
```

A field may be called like one of the server's 573 reserved words, and `address.city` or `lines[0].price` is a place inside an item. What is missing here
can be written in the server's own words: `c.raw("size([title]) > ?", [.int(10)])`.

`only` makes a write depend on the item that is there. When it does not hold, the error says `isRefused()`:

```suraes
let r = db.update("account", ["id": .text("a")], [change.add("amount", -10)], only: some(c.atLeast("amount", .int(10))))
when r {
    ok(_) -> print("paid")
    err(e) -> if e.isRefused() { print("not enough") } else { r? }
}
```

## All or nothing

```suraes
let t = db.transaction()
t.update("account", ["id": .text("a")], [change.add("amount", -10)], only: some(c.atLeast("amount", .int(10))))?
t.update("account", ["id": .text("b")], [change.add("amount", 10)])?
t.run()?
```

`isConflict()` says that another transaction was at the same items: run it again.

## Many

```suraes
let w = db.writer("order")
for o in orders {
    w.put(o)?
}
print("{w.finish()?} written")
```

This is no transaction: after an error, some are written.

## Which account

Without `keys`, the client looks where the tools of AWS look: the environment, `~/.aws/credentials` (with `AWS_PROFILE`), and what ECS, EKS Pod Identity
or a machine of EC2 gives its programs. Those are fetched again before they end.

A server on your own machine: `connect(region: "local", keys: some(Keys(accessKey: "x", secretKey: "x")), endpoint: "http://localhost:8000")`.

## Good to know

- One client for the whole program: tasks share it and its connections.
- A busy server is asked again, up to six times with growing pauses. After a connection that broke, only what cannot count twice is sent again: a `change.add`
  is not.
- `get` and `query` may miss a write of a moment ago. `latest: true` does not, and costs twice as much.
- A `filter` works after the reading: what it leaves out is paid for too. `p.read` says how many items were read.
- A field that is nil is not stored. Lists stay lists, unless `sets: ["tags"]` names them; `bytes: ["photo"]` stores base64 text as bytes.
- Whole numbers and decimals arrive as the digits the server has. A `Double` keeps about 16 of its 38.

## Limits

- No sign-in through IAM Identity Center (`aws sso login`), no `role_arn` in profiles, no roles for service accounts of EKS (IRSA): give the `keys`.
- No Streams, no DAX, no parallel scan; PartiQL, backups and the settings of tables only through `request`.
- Tables are made with payment per request.

## How it was checked

The tests ran against DynamoDB Local, Amazon's own server for development. The signature is compared with two examples that Amazon published, and computed
again from the request as it arrived. A busy server, broken connections and answers that leave a part undone were played by the tests.

The places keys come from in EC2 and ECS were played by a small server.

**Not tried: DynamoDB in AWS itself**, and a real machine or container there. The speed was not measured.

## Trademarks

This is an independent client for [Amazon DynamoDB](https://aws.amazon.com/dynamodb/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Amazon. Amazon Web Services, AWS and Amazon DynamoDB are trademarks of Amazon.com, Inc. or its affiliates.
