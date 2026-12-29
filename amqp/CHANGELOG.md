# Changelog

## Unreleased

- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.

## 0.2.0

Needs Suraes 0.6.

- **`amqp.link`**: a connection that is made again when it is lost, on one of several addresses.
  `publish` waits for the broker's confirm and sends again across the gap, `consume` goes on with
  the next connection, and `setup` declares what the program needs on each.
- Tested with RabbitMQ 4.4.2, which takes only queues that are `durable` or `exclusive`.

## 0.1.3

- Runs on Suraes 0.7 too.

## 0.1.2

- Works with Suraes 0.6 too (`suraes = ">=0.4, <0.7"`). No change in the code.

## 0.1.1

- Works with Suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.1.0

The first release: an AMQP 0-9-1 client for RabbitMQ in pure Suraes, on `std.net` and
`std.tls`, with no C library.

- **Connecting**:
  - `amqp://` and `amqps://` URIs, with RabbitMQ's query options;
  - `PLAIN` and `AMQPLAIN` logins;
  - the negotiated heartbeat, frame size and channel limit;
  - client properties and a connection name;
  - TLS with system or custom roots, or `tlsInsecure`;
  - the broker's properties and capabilities (`serverInfo`);
  - blocked connections (`isBlocked`, `blockedReason`);
  - `updateSecret`.

  A refused login, a missing vhost and a connection closed by the broker are errors with
  their reply codes.
- **Channels**: open and close, `channel.flow`, and channel errors. A failed method closes
  the channel with the broker's code, text and method; the connection goes on.
- **Exchanges and queues**: declare (passive, durable, auto-delete, internal, exclusive,
  arguments), delete, bind and unbind (queue to exchange and exchange to exchange), purge,
  and server-named queues. Field tables take every value type RabbitMQ sends.
- **Publishing**:
  - publish with all the basic properties and `mandatory`; bodies are split into frames;
  - the frames of all channels are gathered in one buffer that a task writes in large pieces;
  - publisher confirms: a window of unconfirmed messages, `waitConfirms`,
    `publishConfirmed`, and nacks;
  - returned messages (`returns()`);
  - transactions.
- **Consuming**:
  - consumers with `next(timeout)`, `tryNext`, `nextBatch` and `forEach`, fed in batches by
    the reader task;
  - `qos` (prefetch); ack, nack and reject, by delivery or by tag, with `multiple`;
  - `basic.get`, `recover`, and `cancel`;
  - consumers cancelled by the broker end with the reason;
  - direct reply-to.
- **Heartbeats**: sent when the connection is quiet, and a broker silent for two intervals
  ends the connection.
- **Tests**: the codec, and live tests against RabbitMQ 4.4 (plain and TLS).
- **Examples**: a work queue, a topic exchange, and request/reply.
- **Benchmarks** against amqp091-go, amqprs, lapin, pika and amqplib (`bench/`).
