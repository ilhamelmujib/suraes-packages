<h3 align="center">amqp — a RabbitMQ (AMQP 0-9-1) client in pure Suraes</h3>

<p align="center">
  Channels, exchanges, queues and bindings; publishing with publisher confirms and returned
  messages; consumers with prefetch and acknowledgements; transactions; heartbeats; TLS.<br>
  On <code>std.net</code> and <code>std.tls</code>: no C library, no OpenSSL.
</p>

## Install

```sh
suraes add amqp               # or amqp@0.2.0
```

It needs Suraes 0.6 or later. RabbitMQ 4.4 takes only queues that are `durable` or `exclusive`.

## Quick start

```suraes
import pkg.amqp

fun main() -> Result[(), Error] {
    let c = amqp.connect("amqp://guest:guest@127.0.0.1:5672/")?
    let ch = c.channel()?
    let q = ch.queueDeclare("hello", durable=true)?

    // publish, and wait until the broker has the message
    ch.confirmSelect()?
    ch.publishConfirmed("", q.name, "hi".bytes())?

    // consume, and acknowledge
    let cons = ch.consume(q.name)?
    let d = cons.next(2.0)?
    print(d.text())                        // hi
    d.ack()?

    c.close()
    ok(())
}
```

More in [examples/](examples/): a work queue with confirms, prefetch and two workers
([workqueue.sur](examples/workqueue.sur)), a topic exchange ([pubsub.sur](examples/pubsub.sur)),
and request/reply with direct reply-to ([rpc.sur](examples/rpc.sur)).

## Benchmarks

<!-- bench:start -->
One connection against RabbitMQ 4.4.2 on loopback (Apple M5), median of 3 rounds; CPU is user+sys
per message of the whole process. Full tables, all clients and the method: [bench/RESULTS.md](bench/RESULTS.md).

| workload | Suraes | amqp091-go | amqprs | lapin | pika | amqplib |
|---|---:|---:|---:|---:|---:|---:|
| publish 1M × 16 B, msg/s | **254,938** | 186,785 | 143,890 | 37,855 | 46,846 | 203,016 |
| publish 200k × 1 KB, msg/s | **168,415** | 134,925 | 114,424 | 35,817 | 37,361 | 120,683 |
| confirm 1M × 16 B, msg/s | **183,697** | 110,861 | 116,980 | 33,133 | 95,850 | 123,518 |
| consume 1M × 16 B, msg/s | **205,331** | 142,665 | 164,277 | 143,055 | 111,916 | 152,584 |
| consume-auto 1M × 16 B, msg/s | **239,791** | 154,847 | 201,545 | 155,319 | 160,330 | 156,094 |
| rpc p50 / p99, µs | **262 / 352** | 280 / 415 | 265 / 357 | 303 / 451 | 385 / 888 | 290 / 459 |
| consume CPU, µs/msg | 2.99 | 8.27 | **2.12** | 5.61 | 7.45 | 2.17 |
| publish 16 B CPU, µs/msg | **0.56** | 6.18 | 7.81 | 28.11 | 20.89 | 1.81 |
| peak RSS, publish 16 B, MB | **4.8** | 17.6 | 8.1 | 8.1 | 30.2 | 136.3 |

Suraes has the highest rate in every throughput row and the lowest CPU and memory when publishing,
but it does not win everywhere: when consuming, amqprs (Rust) and amqplib use less CPU per message,
and startup (2.1 ms) and rpc latency are ties with Go and amqprs within noise.
<!-- bench:end -->

## What it does

### Connecting

`amqp.connect(uri)` takes `amqp://user:password@host:port/vhost` (port 5672) or `amqps://…`
(TLS, port 5671). The vhost is escaped: `%2f` for `/`, which is also the default. Options:

- `heartbeat`, `frameMax` and `channelMax`: the lower of these and the broker's limits are
  used. The defaults are 60 s, 128 KiB and 2047.
- `timeout`: for connecting and logging in.
- `name`: shown in RabbitMQ's management UI.
- `properties`: more client properties to send.
- `tlsRoots` (a PEM file) and `tlsInsecure`.

The query options of RabbitMQ's URIs work too: `heartbeat`, `frame_max`, `channel_max`,
`connection_timeout`, `auth_mechanism`, `cacertfile`, `verify=verify_none` and
`server_name_indication`.

The login uses `PLAIN`, or `AMQPLAIN`. A refused login is `AmqpError.auth` (code 403). A
missing vhost is `connectionClosed(530, …)`.

`serverInfo()` gives the broker's properties (`version()`, `capability(name)`) and the
limits in use. `isBlocked()` and `blockedReason()` tell when RabbitMQ has blocked the
publishers because it is low on memory or disk. `updateSecret` replaces an OAuth 2 token
before it expires.

### Channels

A failed method closes its channel, as the protocol says: a queue that is not there, or
arguments that differ from an existing queue's. The error is `AmqpError.channelClosed(code,
text, method)`, with codes such as 404 (not found), 405 (resource locked) and 406
(precondition failed). The connection and its other channels go on.

- **Exchanges:** `exchangeDeclare` (direct, fanout, topic, headers, or a plugin's type;
  durable, auto-delete, internal, passive, arguments), `exchangeDelete`, and
  `exchangeBind`/`exchangeUnbind` (exchange to exchange).
- **Queues:** `queueDeclare` (a server-named queue with `""`; durable, exclusive,
  auto-delete, passive; arguments such as `x-queue-type`, `x-message-ttl`, `x-max-length`
  and `x-dead-letter-exchange`) returns the name, message count and consumer count. Also
  `queueBind`, `queueUnbind`, `queuePurge` and `queueDelete`.
- **Values** in arguments and headers are a `frame.Value`: bool, integers, floats, strings,
  bytes, decimals, timestamps, arrays, nested tables and void. Every type that RabbitMQ sends
  is read.

### Publishing

`publish(exchange, routingKey, body, props=, mandatory=)` does not wait for the broker. The
frames of every channel go into one buffer, and a task of the connection writes it in large
pieces, so many small messages cost few system calls. A publisher that has gathered 256 KiB
writes it itself, so a fast loop cannot outrun the socket. Bodies larger than a frame are
split.

- **Properties** are a `frame.Props`: content type and encoding, headers, delivery mode (2:
  persistent), priority, correlation id, reply-to, expiration, message id, timestamp, type,
  user id and app id.
- **Publisher confirms:** after `confirmSelect(window=n)`, `publish` returns the message's
  number. At most `n` messages wait for their confirm, and `publish` waits for room beyond
  that. `waitConfirms(timeout)` is true when everything was acked, `publishConfirmed` waits
  for one message (`AmqpError.nacked` when the broker refused it), and `unconfirmed()`
  counts the messages still waiting.
- **Returned messages:** a message published with `mandatory` that no queue takes comes
  back through `returns()`.
- **Transactions:** `txSelect`, `txCommit` and `txRollback`.

### Consuming

`consume(queue, autoAck=, exclusive=, tag=, args=)` gives a `Consumer`. Take its messages with
`next(timeout)`, `tryNext()`, `nextBatch(max)` or `forEach`. The reader task hands deliveries
over in batches. `Delivery` has the body, properties, exchange, routing key, delivery tag
and the redelivered flag, plus `ack(multiple=)`, `nack(requeue=)` and `reject(requeue=)`.
The same are on the channel, by delivery tag. Acknowledgements are gathered with what the
connection sends and do not wait.

- `qos(prefetchCount)` limits how many unacknowledged messages the broker sends.
- `get(queue)` takes one message (`nil` when the queue is empty).
- `recover(requeue=)` asks for the unacknowledged messages again.
- `cancel()` stops a consumer: `next` returns the messages already there, then an error.
  When the broker cancels a consumer (its queue was deleted), the consumer ends the same
  way, with the reason.

Direct reply-to works: consume `amq.rabbitmq.reply-to` with `autoAck=true` before publishing
a request that names it in `replyTo`.

### Staying connected

A connection ends when the network or the broker does. `amqp.link` makes the next one, and
publishes and consumes across the gap:

```suraes
let l = amqp.link(["amqp://app:secret@rabbit-1/", "amqp://app:secret@rabbit-2/"]) { ch ->
    let _ = ch.queueDeclare("jobs", durable=true)?      // on every new connection
    ok(())
}?

l.publish("", "jobs", job, props=Props(deliveryMode=2, messageId=id))?    // the broker has it now

l.consume("jobs", prefetch=20) { d ->
    if work(d) { Verdict.done } else { Verdict.drop }
}?
```

- `publish` returns when the broker has confirmed the message. If the connection goes before that,
  it is sent again on the next one, for up to `timeout` seconds (30). Nobody can know whether a
  message arrived whose confirm was lost, so it **may come twice**: a `messageId` tells.
- `consume` runs until the link is closed, one message at a time; start it in several tasks for more.
  The handler answers `.done`, `.again` (it comes back at once) or `.drop` (to the dead-letter
  exchange, if the queue has one). A message whose connection is lost before the answer comes again.
- The first connection is made at once, and a wrong password or a failing `setup` is an error there.
  Later ones are tried after 0.1 seconds, then longer each time, up to 10, by turns over the
  addresses. `std.log` tells when a connection is lost and when it is back.
- `close(grace=10.0)` lets the handlers finish the message they are at.
- `connection()` gives the connection of the moment for everything else; its channels end with it.

A `Connection` made with `amqp.connect` stays as it is: when it is lost, its channels and consumers
end with an error.

### Sharing

A `Connection` and its channels can be shared by tasks: methods, publishes and
acknowledgements may come from several tasks at once. A channel runs one method at a time
(the protocol allows one), so give a task that declares and consumes a lot a channel of its
own.

### Not supported

- Client certificates in TLS and the `EXTERNAL` mechanism: `std.tls` has no client
  certificates yet.
- AMQP 1.0, and RabbitMQ streams through their own protocol. Stream queues can be used over
  AMQP 0-9-1 with `x-queue-type=stream` and `x-stream-offset`.
- `nowait` methods. Every method waits for its reply.

The public channel type is `AmqpChannel`, not `Channel`, so that it does not clash with
`std.task.Channel` in programs that import both.

## Tests

```sh
suraes test        # the tests that need no broker always run
docker run -d --name rabbit -p 35672:5672 rabbitmq:4     # then:
AMQP_URL=amqp://guest:guest@127.0.0.1:35672/ suraes test
sh tests/broker/start-tls.sh /tmp/amqp-tls               # and TLS:
AMQPS_URL=amqps://guest:guest@localhost:35671/ AMQP_CA=/tmp/amqp-tls/ca.pem suraes test
```

- `tests/frame_test.sur` checks the codec: field tables of every type, properties, frames and
  bits.
- `tests/live_test.sur` runs against RabbitMQ 4 (last 4.4.2): publish and consume, big messages split
  into frames, channel errors (404, 406, and a publish to a missing exchange), exchanges and
  bindings, confirms and nacks, returned messages, prefetch with nack and redelivery,
  reject and recover, transactions, a consumer cancelled by the broker, request/reply,
  eight tasks on one channel, refused logins, and a closed connection.
- `tests/link_test.sur` cuts the line between a link and the broker while four tasks publish and three
  consume: all 600 messages arrive. Also a broker that is away, mistakes in the setup, a queue
  deleted under its consumer, and closing. By hand: RabbitMQ stopped for six seconds under a
  running link, 7,348 messages published and as many received.
- `tests/tls_test.sur` checks TLS: certificate checks and large and many messages.

The tests pass without doing anything when no broker answers.

## Trademarks

This is an independent client for [RabbitMQ](https://www.rabbitmq.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Broadcom. RabbitMQ is a trademark of Broadcom, Inc. in the U.S. and other countries.

## License

Apache 2.0.
