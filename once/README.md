# once

A phone sends an order, the answer gets lost, and the phone sends it again. With this, the order is placed once, and both get
the same answer.

```sh
suraes add once                 # writes once = "0.1" in suraes.toml
```

```suraes
import pkg.once
import pkg.once.inpostgres

let keys = inpostgres.store(pool)?                              // or inredis.store(redis), or once.memory()
app.use(once.requests(keys, by: { req -> userOf(req) }))
```

The app puts a new random text into the header `Idempotency-Key` for each order, and the **same one when it tries again**:

```suraes
let order = uuid.v4()                                           // made with the order, before the first try
Retry().run { shop.ask("POST", "/orders", body: cart, headers: ["Idempotency-Key": order]) }?
```

| The second request | gets |
|---|---|
| the same key and the same request | the first answer again, with `Idempotent-Replayed: true` |
| while the first one is still at work | 409 |
| the same key, another request | 422 |
| after an answer of 400 to 499 | a run of its own: nothing had been done |
| after a failure, 5xx | see below |

Only `POST` and `PATCH` are looked at, and only with the header; `isNeeded: true` refuses those without it. `by` says who
sends, so that nobody gets somebody else's answer. An answer is kept for a day (`keep:`), without its cookies.

## When nobody knows whether it was done

The handler failed in the middle, or the server lost its power: perhaps the card was charged, perhaps not. By itself the
package then **does not run the request again**. Who asks gets the failure, and a person has to look.

Say `mayRunAgain: true` when a second run does no harm: the handler is one transaction, or it passes the key on to a service
that knows such keys, as Stripe does. Then the key is free after a failure, and `longest: 60` seconds after a crash. A handler
must not take longer than that.

## In one transaction

Work that is only in PostgreSQL can be exact, also over a crash: the key is written in the transaction of the work.

```suraes
let r = pool.transaction { c ->
    inpostgres.run(c, key: "webhook/{id}") { c -> orders.pay(c, order) }
}?
when r {
    .new(paid) -> …          // done now
    .again(paid) -> …        // done before, and this is what it gave
    .other -> …              // the key was used for other work; only with `mark:`
}
```

It fits webhooks, which are sent again by habit, and jobs. Of several at the same moment, one works and the others wait for
it. `inpostgres.install(c)` makes the table, or put `inpostgres.sql()` into a migration.

What goes to another service over a network can never be promised to happen exactly once: there it is this, and a key that the
other side knows.

[`examples/shop.sur`](examples/shop.sur) sends an order three times.
