# payments-webhook

A service that receives payment webhooks from a payment gateway, keeps orders up to date,
and tells other services (warehouse, email, accounting) through NATS JetStream.

Payment webhooks are hard because they arrive late, twice, out of order, or forged, and
money must never be lost or counted twice. This example shows how to handle each case. It
uses the [`web`](../../web), [`postgres`](../../postgres) and [`nats`](../../nats)
packages.

- Needs **suraes 0.4 or newer**, PostgreSQL, and (optionally) NATS with JetStream.
- The gateway is fictional. Its signature format follows
  [Standard Webhooks](https://www.standardwebhooks.com), an open specification used by many
  providers. For a real gateway, adapt `signature.sur` and `payment.decode` to its
  documentation. The pattern stays the same.

## What it shows

- Signature verification over the raw request bytes, in constant time, with a timestamp
  tolerance against replays
- Idempotent receiving: one `webhook_events` row per `webhook-id`, enforced by the database
- An order state machine in pure functions, tested without a database
- A transactional outbox: the order change and its announcement commit together
- A relay from the outbox to NATS JetStream with broker-side dedup, retries with backoff,
  and dead letters
- A durable consumer (`listen`) acting as another service

## How a webhook flows

```
gateway ──POST /webhooks/payments──▶ payments-webhook ──▶ PostgreSQL, one transaction:
          webhook-id, -timestamp,     verify signature     1. webhook_events (unique id)
          -signature                                       2. orders (new status)
          ◀── 200 {"outcome":"paid"}                       3. outbox (news for others)
                                                                  │
                                      relay ◀─────────────────────┘  for update skip locked
                                        │ Nats-Msg-Id = outbox-<id>
                                        ▼
                                 JetStream "PAYMENTS"  ──▶ warehouse, email, accounting…
                                 payments.paid / .refunded / .review / …
```

## Quick start

```sh
docker compose -f ../compose.yaml up -d postgres nats
export PAYMENTS_DATABASE_URL=postgres://postgres@127.0.0.1:5432/postgres
export PAYMENTS_WEBHOOK_SECRET=whsec_c2VjcmV0LWZyb20tdGhlLWdhdGV3YXktZGFzaGJvYXJk
export NATS_URL=nats://127.0.0.1:4222     # without it, changes are only printed

suraes build
./build/payments_webhook order INV-1001 4999     # an order from the shop's checkout: USD 49.99, in cents
./build/payments_webhook &                       # serve: webhook endpoint + relay
./build/payments_webhook listen &                # another service, listening
./build/payments_webhook gateway http://127.0.0.1:8090/webhooks/payments INV-1001 4999
```

`gateway` plays the payment gateway. It sends five signed webhooks, the way a real
gateway does:

```
the payment: payment.succeeded msg_3f2a_1 -> 200 {"outcome":"paid"}
the gateway sends it again: payment.succeeded msg_3f2a_1 -> 200 {"outcome":"duplicate"}
an older attempt, late: payment.failed msg_3f2a_0 -> 200 {"outcome":"ignored: late: the order is paid"}
a forged refund: refund.succeeded msg_3f2a_x -> 401 {"error":"no signature matches"}
the refund: refund.succeeded msg_3f2a_2 -> 200 {"outcome":"refunded"}
```

Then `listen` prints two messages, `payments.paid` and `payments.refunded`. A single event
can also be sent on its own: `gateway URL INV-1001 4999 payment.expired`.

| Command | Purpose |
|---|---|
| `serve` (default) | Webhook endpoint, `GET /orders/:id`, `GET /health`, and a relay (unless `PAYMENTS_RELAY=off`) |
| `relay` | Only the relay. Several can run at once; they never take the same row |
| `migrate` | Updates the tables and exits (a deploy step) |
| `order INV AMOUNT` | A new order waiting for payment |
| `gateway URL INV AMOUNT [TYPE]` | Plays the gateway: the demo scenario, or one event |
| `listen [--name N] [--subject S] [--limit N]` | Durable consumer: prints each message, then acks it |
| `dead` | Lists the dead letters in the outbox |
| `retry [ID]` | Sends dead letters again (all of them without an ID) |

## Project structure

```
payments-webhook/
├── migrations/001_payments.up.sql   # orders, webhook_events, outbox
├── src/
│   ├── main.sur        # subcommands
│   ├── config.sur      # settings from the environment only
│   ├── signature.sur   # Standard Webhooks: sign, verify (pure functions)
│   ├── payment.sur     # rules: which event moves an order where (pure functions)
│   ├── repository.sur  # all the SQL; receive = one transaction
│   ├── outbox.sur      # the outbox queue: claim, sent, failed, dead, revive
│   ├── relay.sur       # outbox -> publisher, with retries and dead letters
│   ├── publisher.sur   # Publisher protocol: NATS, print, in memory (tests)
│   ├── app.sur         # HTTP routes
│   └── gateway.sur     # the fake gateway, for trying it out and for the smoke test
└── tests/
    ├── testkit.sur         # helpers the tests share: fresh schema, signed requests
    ├── signature_test.sur  # the spec's test vector, replay, secret rotation
    ├── payment_test.sur    # every event order, no database
    ├── webhook_test.sur    # PostgreSQL: duplicates, 20 at once, rejections
    └── relay_test.sur      # retries, dead letters, retry; JetStream stores once
```

The layout is flat, like [uptime](../uptime) and [shop-mcp](../shop-mcp). The parts most
likely to be wrong (signatures and status rules) are pure functions tested without a
database.

## How it works

| Pattern | Where | Why |
|---|---|---|
| **Verify the signature over the raw bytes** | `app.receive` | The signature covers the body exactly as it arrived. Decoding the JSON and encoding it again changes whitespace and key order, so the signature would no longer match |
| **Constant-time comparison** | `crypto.equal` | With `==`, the comparison time leaks how many bytes of a guess were right |
| **±5 minute tolerance** | `TOLERANCE` | A recorded request that is sent again is refused even though its signature is intact |
| **Idempotent by `webhook-id`** | `webhook_events` + `on conflict do nothing` | The gateway resends when it does not get a 2xx. The second delivery changes nothing. The database `unique` constraint guards this, not a prior check, so two simultaneous deliveries are safe too (tested with 20 at once) |
| **Status as a state machine** | `payment.decide` | A late event (a failure after the payment succeeded) is ignored and recorded. Money with no clear owner (wrong amount, payment after expiry, paid twice) goes to `review` for a person instead of being guessed at |
| **Lock per order** | `select … for update` | Two different events for one order are applied one after the other, never overwriting each other |
| **Transactional outbox** | `repository.receive` | The order change and its announcement are written in one transaction. An order can't be paid without the warehouse hearing about it, or the reverse |
| **Answer fast, publish later** | the handler never calls NATS | The gateway gets its 200 in milliseconds. If NATS is down, the payment is still accepted and the outbox waits (tried: stop NATS, the webhook still returns 200, the relay publishes once NATS is back) |
| **HTTP statuses that tell the gateway what to do** | `app.receive` | 2xx: don't resend, also for duplicates and ignored events. 401/400: something is wrong, look at it. 5xx: try again later |
| **Dedup at the broker** | `Nats-Msg-Id = outbox-<id>` | If the relay dies after publishing but before marking the row sent, it publishes again. JetStream recognizes the id and keeps one copy (within the *duplicate window*, 2 minutes by default) |
| **Retry, then dead letter** | `relay.sur` | Backoff of 2, 4, 8 … seconds, at most 5 minutes. After 8 failures the row becomes a dead letter and is no longer tried. `dead` lists them, `retry` sends them again |
| **Idempotent consumers too** | `listen` | JetStream is *at-least-once*: a message that is not acked comes again. The `event` field tells one change from another |

### Why a broker here, when helpdesk has none?

[helpdesk](../helpdesk) uses a queue in a PostgreSQL table. Its work (email, thumbnails) is
done by the program itself, so a `jobs` table is enough and no extra server is needed.
Here, the parties that need to know an order is paid are **other services**: warehouse,
email, accounting, analytics. They grow in number without payments-webhook changing. That
is what a broker is for: one publish, many consumers, each with its own read position
(durable consumers). The outbox is still needed, because a broker can't take part in a
database transaction.

## Tests

```sh
suraes test                                   # signatures and rules (no server)
PG_URL=postgres://… NATS_URL=nats://… suraes test   # + PostgreSQL and JetStream
PAYMENTS_DATABASE_URL=postgres://… NATS_URL=nats://… sh smoke.sh
```

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `PAYMENTS_DATABASE_URL` | required | PostgreSQL connection URL |
| `PAYMENTS_WEBHOOK_SECRET` | required | The gateway's signing secret, `whsec_<base64>` |
| `PAYMENTS_ADDR` | `127.0.0.1:8090` | Address of the HTTP server |
| `PAYMENTS_RELAY` | `inline` | `inline`: `serve` also runs a relay; `off`: only `relay` publishes |
| `NATS_URL` | empty | Without it, changes are printed instead of published |

## Next steps

- **HTTPS** in front (Caddy, as in [helpdesk/deploy](../helpdesk/deploy)), and the secret
  from a secret manager.
- **Secret rotation**: during a rotation the gateway sends two signatures and `verify`
  accepts either. To accept the old and new secret on this side at once, try both keys.
- **Reconciliation**: a webhook may never arrive. Run a periodic job that asks the
  gateway's API for the status of old `pending` orders.
- **`/orders/:id`** has no authentication here. Restrict it to the internal network, or
  add a token as in helpdesk.
