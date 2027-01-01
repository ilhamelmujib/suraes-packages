# pubsub

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.1" src="https://img.shields.io/badge/pubsub-v0.1.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A message is yours for as long as you work on it:** Google Cloud Pub/Sub with your own structs, sending that groups by itself, order by key, and a stop that loses nothing.

```sh
suraes add pubsub           # or pubsub@0.1.1
```

Needs Suraes 0.7.

```suraes
import pkg.pubsub

@derive(Json)
struct Order {
    id: Int
    total: Double
}

fun main() fails {
    let ps = pubsub.connect()?
    ps.makeTopic("orders")?
    ps.subscribe("billing", "orders")?

    ps.publish("orders", Order(id: 7, total: 12.5))?

    let r = ps.receiver("billing")?
    r.run { o: Order, m ->
        print("{o.id}: {o.total}, message {m.id}")
        ok(())
    }?                                     // until r.stop()
}
```

`connect()` finds who asks as Google's own libraries do: the key file that `GOOGLE_APPLICATION_CREDENTIALS` names, the person who ran `gcloud auth application-default login`, or the account of the computer in Google's cloud.
With `PUBSUB_EMULATOR_HOST` set, it is the emulator.

## Sending

| | |
|---|---|
| `publish(topic, value)` | a struct as JSON; gives the id |
| `publishText`, `publishBytes` | |
| `publishAll(topic, values)` | many, in their order |

`publish` waits until the server has the message. What many tasks send at the same time goes out together: while one request is on its way, the next one fills. So there is nothing to set, no message waits for others, and
none is lost in a buffer when the program ends.

`attributes: ["kind": "paid"]` are for filters. Messages with the same `key:` keep their order, for a subscription with `isOrdered: true`; Google wants one region for that, so give
`connect(endpoint: "europe-west1-pubsub.googleapis.com:443")`.

## Receiving

`run` gives each message to your function, `tasks:` of them at the same time (16).

- **It ends well:** the message is done.
- **It fails**, or the message does not fit the struct: it comes again later, and `onFailure:` is told. With a `failed:` topic, a message that fails too often goes there.
- **It takes long:** the package asks for more time, up to `patience:` (an hour), so that no other program gets the message meanwhile. One that comes twice while you are at it is worked on once.
- **The connection breaks:** it goes on by itself.
- **`stop()`**, from any task: what was begun is finished, what was not goes back at once, and then `run` ends.

Pub/Sub promises that a message comes *at least* once, so let nothing break when one comes again. `isExactlyOnce: true` makes that rare, and is slower.

`pull`, `done` and `again` take messages one time, without a receiver.

## Subscriptions

```suraes
ps.subscribe("billing", "orders",
    filter: "attributes.kind = \"paid\"",
    failed: "orders-failed", tries: 5,
    pause: (1.0, 600.0),                   // seconds before a message that failed comes again
    isOrdered: true)?
```

A subscription that is there already stays as it is. It does not go away when nobody asks for a month, as those of Google do unless told otherwise. `rewind(name, time)` lets the messages since a time come again, as far as the topic
keeps them (`makeTopic(name, keepsFor: 86400.0)`).

The account of Pub/Sub itself has to be allowed to write to the `failed:` topic and to read the subscription; otherwise nothing gets there.

## What was tried

The tests run against Google's emulator (0.8.38), and against a server of our own for broken connections and messages that come twice. **It was not tried with a real Google project**, and `isExactlyOnce` was not tested.
Its speed is not measured yet. Schemas, snapshots and subscriptions that push are not there.

## Trademarks

This is an independent client for [Google Cloud Pub/Sub](https://cloud.google.com/pubsub), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Google. Google Cloud and Google Cloud Pub/Sub are trademarks of Google LLC.
