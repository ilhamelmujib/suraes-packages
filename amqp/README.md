<h3 align="center">amqp — a RabbitMQ (AMQP 0-9-1) client in pure suraes</h3>

<p align="center">
  Channels, exchanges, queues and bindings; publishing with publisher confirms and returned
  messages; consumers with prefetch and acknowledgements; transactions; heartbeats; TLS.<br>
  On <code>std.net</code> and <code>std.tls</code>: no C library, no OpenSSL.
</p>

## Install

```sh
suraes add amqp               # or amqp@0.1.0
```

It needs suraes 0.4 or later.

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
Not measured yet. The full run against amqp091-go, amqprs, lapin, pika and amqplib
waits for a runtime fix that bounds the memory of a consumer whose messages are
freed on another thread. To measure on your machine, see [bench/](bench/).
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

### Sharing

A `Connection` and its channels can be shared by tasks: methods, publishes and
acknowledgements may come from several tasks at once. A channel runs one method at a time
(the protocol allows one), so give a task that declares and consumes a lot a channel of its
own.

### Not supported

- Reconnecting: a lost connection ends its channels and consumers with an error. Make a new
  connection.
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
- `tests/live_test.sur` runs against RabbitMQ 4: publish and consume, big messages split
  into frames, channel errors (404, 406, and a publish to a missing exchange), exchanges and
  bindings, confirms and nacks, returned messages, prefetch with nack and redelivery,
  reject and recover, transactions, a consumer cancelled by the broker, request/reply,
  eight tasks on one channel, refused logins, and a closed connection.
- `tests/tls_test.sur` checks TLS: certificate checks and large and many messages.

The tests pass without doing anything when no broker answers.

## License

Apache 2.0.
