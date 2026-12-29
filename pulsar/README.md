# pulsar

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/pulsar-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**What a broken connection interrupts is neither lost nor done twice.** A client for Apache Pulsar in its own binary protocol, without Java and without a C library.

```sh
suraes add pulsar           # or pulsar@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.pulsar

@derive(Json)
struct Order {
    id: Int
    total: Double
}

fun main() fails {
    let p = pulsar.connect("pulsar://localhost:6650")?

    let orders = p.producer("orders")?
    orders.send(Order(id: 7, total: 129.0), key: "ann")?

    let c = p.subscribe("orders", "billing", kind: .byKey, fromStart: true)?
    c.work(atOnce: 8, tries: 5) { m ->
        let o: Order = m.json()?
        print("{m.key} pays {o.total}")
    }?
}
```

`pulsar+ssl://` is for TLS, and `login: .token("…")` or `.basic(user:, password:)` says who you are. Several brokers go into one address: `pulsar://a:6650,b:6650`. `orders` is short for `persistent://public/default/orders`.

## Sending

| | |
|---|---|
| `send`, `sendText`, `sendBytes` | wait until Pulsar has stored the message, and return its place |
| `post`, `postText`, `postBytes` | do not wait; `flush()` does, and says what went wrong |
| `remove(key)` | says that a key is gone, for topics that are compacted |

Each takes `key:`, `properties:`, `happenedAt:`, and `after:` for a message that is kept back for some seconds.

Messages travel together when many are on their way, and at once when few are; there is nothing to set. Those with different keys go separately, as a `.byKey` consumer would otherwise get messages of others. A topic without such consumers is faster with `mixesKeys: true`. `packing: .zstd` makes them smaller.

**When the connection breaks**, the producer finds the topic again, asks Pulsar which message was the last to arrive, and sends only what came after that. For this the broker needs `brokerDeduplicationEnabled=true`, or the namespace has it switched on; without it Pulsar cannot tell, and a message may be there twice.

**When the program itself breaks off**, a name and numbers do the same:

```suraes
let s = p.producer("lines", name: "access.log")?
for (i, line) in lines.enumerate() {
    if i > s.last() {
        s.postText(line, number: i)?
    }
}
s.close()?
```

[`examples/lines.sur`](examples/lines.sur) is this as a program: stop it anywhere and start it again.

## Receiving

| `kind:` | |
|---|---|
| `.shared` | each message goes to any one of the consumers, without an order |
| `.byKey` | messages with the same key go to the same one, in order |
| `.failover` | one gets everything in order, and the next takes over when it goes away (Pulsar waits a second for that) |
| `.exclusive` | there may be only one |

`work` gives each message to your function, `atOnce` of them at the same time. When the function fails, the message comes again, after a pause that doubles each time. After `tries` it goes to the topic `orders-billing-DLQ`, with the reason. **The order holds also when something fails:** with `.byKey` only the messages of that key wait. `stop()` ends it, and what was begun is finished.

Or take them yourself:

```suraes
while let m = c.next(timeout: 5.0)? {
    if isReady(m) { c.ack(m) } else { c.again(m, after: 30.0) }
}
```

After a broken connection Pulsar gives out again whatever it does not know to be done. This consumer first tells it what was done meanwhile, and passes over what your program still works on. Pulsar itself writes down only every ten seconds what is done, so a crash of the *server* makes it forget; the consumer remembers the last minute, and nothing comes twice. When *your program* crashes, what it was working on comes again: that has to be so.

`queue:` is how many messages wait here. Take a small number for work that takes long, or they wait here while others are idle.

`c.rewind(.since(time))` goes back, or forward, for the whole subscription: `.earliest`, `.latest`, `.after(id)`, `.since(seconds)`.

## Reading

```suraes
let r = p.read("prices", isCompacted: true)?
while let m = r.next()? {
    print("{m.key}: {m.text()}")
}
```

This needs no subscription and leaves no trace. It ends where the topic ended when it began; with `follows: true` it goes on. `from:` takes the same places as `rewind`, and `id.text()` with `pulsar.idFrom(text)` keep one for later.

## Topics in parts

Producers and consumers use all parts of a partitioned topic. The part of a key is the one that Pulsar's client in Java chooses, so programs in both can send to one topic. Consumers notice within a minute when a topic gets more parts.

## Not there

Transactions, schemas, encryption of messages, OAuth and Kerberos, subscriptions by a pattern of names, the new scalable topics, and the admin API. Messages above the limit of the broker, 5 MB by itself, are an error when sent; large ones that Java sent in chunks are read.

## How it was checked

- `tests/server.sh` runs all tests with a real Pulsar 5.0.2 that wants tokens and deduplicates, over plain connections and TLS.
- **Broken connections:** a proxy cuts all of them 15 times, in the middle of messages, while 60,000 are sent and received by two subscriptions. Each arrives once, and in order.
- **A broken server:** `kill -9` for Pulsar, twice, while 100,000 are on their way. None was missing, none was there twice, and none came twice.
- **With Pulsar's own tools in Java:** their messages with LZ4, Snappy, zlib and zstd, one of 12 MB in chunks, and the parts that they choose for keys; and they read what this package sends with zstd and zlib.
- **Speed**, on a laptop with a lot of other work, client and server on the same machine: 360,000 messages of 100 bytes per second sent, 460,000 received, and 55,000 sent when each has another key.
- **Not tried:** a cluster of several brokers, so redirects between them and the proxy of Pulsar were written after the protocol only; Pulsar versions before 5; hosted offers of Pulsar.

## Trademarks

This is an independent client for [Apache Pulsar](https://pulsar.apache.org/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the Apache Software Foundation. Apache Pulsar is either a registered trademark or a trademark of the Apache Software Foundation in the United States and/or other countries.
