<h3 align="center">nats — a NATS client in pure Suraes</h3>

<p align="center">
  Publish and subscribe, request and reply, headers, reconnecting, JetStream and key-value.<br>
  On <code>std.net</code> and <code>std.tls</code>: no C library, no OpenSSL.
</p>

## Install

```sh
suraes add nats               # or nats@0.3.1
```

nats 0.3 needs Suraes 0.6. With Suraes 0.4 or 0.5, use nats 0.2.1 (the same API); with Suraes 0.3, use nats 0.1.0 (no NKey or `.creds` logins):
`suraes add nats --git https://github.com/ilhamelmujib/suraes-packages.git --tag nats-v0.1.0 --dir nats`.

## Quick start

```suraes
import pkg.nats

fun main() -> Result[(), Error] {
    let nc = nats.connectUrl("nats://127.0.0.1:4222")?

    // publish and subscribe; `*` is one token, `>` is the rest
    let sub = nc.subscribe("greet.*")?
    nc.publish("greet.world", "hello")?
    print((sub.next(2.0)?).text())            // hello

    // request and reply
    let _ = nc.subscribeFn("math.double", { m ->
        let n = m.text().parseInt().ok() ?? 0
        let _ = nc.respond(m, "{n * 2}")
    })?
    print((nc.request("math.double", "21", timeout=1.0)?).text())   // 42

    nc.drain()?                               // flushes, lets the subscribers finish, closes
    ok(())
}
```

More in [examples/](examples/): [pubsub.sur](examples/pubsub.sur), [service.sur](examples/service.sur),
[jetstream.sur](examples/jetstream.sur).

## Benchmarks

Six workloads, the same in Suraes and in the three clients most used: **nats.go**, **async-nats**
(Rust) and **nats-py**, against one `nats-server` 2.15 on the same machine (macOS, Apple silicon,
10 cores). Median of 5 runs, each workload in a process of its own. [bench/](bench/) has the
programs and how to run them; [bench/RESULTS.md](bench/RESULTS.md) the details and what is still behind.

Lower is better except for throughput. **Where Suraes is behind**: connecting and the first round trip
(1.2 ms against 0.5 ms for nats.go) and so the whole short-lived process, and the memory of a subscriber
of 1 KB messages (18 MB against 12 MB for async-nats). `pub-small` against nats.go is a tie (the difference
is inside the run-to-run spread; see [RESULTS.md](bench/RESULTS.md)).

#### Throughput (messages per second, higher is better; median of the rounds)

| Workload | Suraes | nats.go | async-nats | nats-py |
|---|---:|---:|---:|---:|
| pub-small | **16,347,346** | 16,009,862 | 7,211,235 | 1,157,645 |
| pub-1k | **5,833,492** | 4,873,674 | 3,725,671 | 995,966 |
| pubsub-small | **4,790,424** | 4,134,316 | 3,538,420 | 389,612 |
| pubsub-1k | **2,610,184** | 2,326,609 | 2,489,699 | 320,560 |

#### Request/reply, one at a time (microseconds, lower is better)

| Client | p50 | p99 | mean | requests/s |
|---|---:|---:|---:|---:|
| Suraes | 57.0 | 78.2 | 57.8 | 17,305 |
| nats.go | 68.6 | 145.0 | 73.3 | 13,639 |
| async-nats | 65.2 | 103.1 | 67.0 | 14,924 |
| nats-py | 124.8 | 173.3 | 127.3 | 7,850 |

#### CPU per message (microseconds of user + system time per message, lower is better)

| Workload | Suraes | nats.go | async-nats | nats-py |
|---|---:|---:|---:|---:|
| pub-small | 0.05 | 0.07 | 0.25 | 0.92 |
| pub-1k | 0.18 | 0.40 | 0.44 | 1.17 |
| pubsub-small | 0.32 | 0.44 | 0.68 | 2.77 |
| pubsub-1k | 0.70 | 0.95 | 0.70 | 3.60 |
| reqrep | 19.50 | 44.50 | 29.50 | 46.00 |

#### Peak memory (MB, lower is better) and startup

| | Suraes | nats.go | async-nats | nats-py |
|---|---:|---:|---:|---:|
| memory, pub-small | 4.2 | 12.2 | 7.9 | 56.0 |
| memory, pubsub-1k | 18.3 | 19.7 | 11.9 | 36.9 |
| connect + first round trip (ms) | 1.2 | 0.5 | 1.6 | 0.7 |
| whole process, connect to exit (ms) | 14 | 7 | 6 | 68 |


## What it does

| | |
|---|---|
| `nats.connect(addr, …)`, `nats.connectUrl(url, …)` | `nats://[user:pass@\|token@]host[:port]`, `tls://…`, a comma separated list of servers; `credsFile=`, `nkeySeed=` for NKey logins |
| `nc.publish`, `publishBytes` | reply subject, headers; gathered and written in large pieces |
| `nc.subscribe(subject, queue=, maxMsgs=, pendingMsgs=, pendingBytes=)` | wildcards, queue groups, slow-consumer limits |
| `sub.next(timeout)`, `tryNext()`, `unsubscribe(max=)` | `err(.timeout)`, `err(.closed)` |
| `nc.subscribeFn(subject, handler)` | the handler runs on a task of its own, in order |
| `nc.request(subject, data, timeout=)`, `respond(msg, data)` | one subscription for all replies; no responders is `err(.noResponders)` |
| `nc.flush()`, `drain()`, `close()` | `flush` is a `PING` round trip |
| `nc.isConnected()`, `stats()`, `serverInfo()`, `lastError()`, `newInbox()` | |
| `nc.jetStream()` | `addStream`, `streamInfo`, `deleteStream`, `purgeStream`, `publish` (→ `PubAck`), `addConsumer`, `fetch`, `ack`, `nak`, `term`, `inProgress`, `ackSync` |
| `js.createKeyValue(bucket)` | `put`, `get`, `create`, `update`, `delete`, `purge`, `keys` |

A [`Client`](src/lib.sur) is one connection, safe to use from many tasks. One task reads the
server's messages and hands them to the subscriptions; another writes what publishers have gathered.

### Connecting

```suraes
let nc = nats.connect("10.0.0.5:4222,10.0.0.6:4222", user="app", password=secret, name="billing")?
let nc = nats.connectUrl("tls://token@nats.example.com", tlsRoots="ca.pem")?
let nc = nats.connect("nats.example.com:4222", credsFile="user.creds")?    // a user JWT and its NKey, from nsc
let nc = nats.connect("10.0.0.5:4222", nkeySeed=env.var("NATS_NKEY") ?? "")?  // SU…: a login with an NKey
```

With `credsFile` or `nkeySeed` the client signs the server's nonce with the NKey (ed25519, from
`std.crypto.ed25519`), and sends the user JWT of the `.creds` file, or the public NKey.

`timeout` bounds the connection and its handshake. With `reconnect=true` (the default), a lost
connection is retried over the server list (and the servers the cluster announces) every
`reconnectWait` seconds, `maxReconnects` rounds; the subscriptions are made again, and what was
published meanwhile (up to `reconnectBuffer` bytes) is sent. Every `pingInterval` seconds the client
pings, and drops a connection that does not answer `maxPingsOut` pings.

### Subscriptions

```suraes
let work = nc.subscribe("jobs.>", queue="workers")?         // one worker of the group gets each job
while true {
    let job = work.next(5.0).ok() else { break }             // ends on a timeout or a close
    handle(job)
}
```

A subscription holds at most `pendingMsgs` (65,536) messages and `pendingBytes` (64 MiB) that
nobody has taken; past them, new messages are dropped and counted (`sub.dropped()`), and
`nc.lastError()` says so. A `Msg` has `subject`, `reply`, `data`, `text()`, `headers()`, `header(name)`
and `status` (a header line `NATS/1.0 503` is status 503).

### JetStream

```suraes
let js = nc.jetStream()
let _ = js.addStream("ORDERS", ["orders.>"])?
let ack = js.publish("orders.new", "2 coffees", msgId="o-17")?   // PubAck: stream, seq, duplicate
let _ = js.addConsumer("ORDERS", "billing", filter="orders.>")?
for m in js.fetch("ORDERS", "billing", batch=10, wait=2.0)? {
    process(m)
    js.ack(m)?
}
let kv = js.createKeyValue("settings")?
let _ = kv.put("theme", "dark")?
let entry = kv.get("theme")?                                     // KvEntry? (value, revision)
```

### Not supported

- JetStream push and ordered consumers, `Watch` on a key-value bucket, the object store, and
  the leaf-node and WebSocket listeners of the server.

## Tests

```sh
suraes test        # the tests that need no server always run
NATS_URL=nats://127.0.0.1:4222 NATS_JS_URL=nats://127.0.0.1:4223 suraes test
```

`tests/live_test.sur` runs against a server (default `nats://127.0.0.1:14222`; JetStream tests use
`NATS_JS_URL`, a server started with `-js`) and passes without doing anything when none answers.
`NATS_TOKEN_URL`, `NATS_USER_URL`, `NATS_NKEY_ADDR`, `NATS_JWT_ADDR`, `NATS_TLS_URL` and `NATS_TLS_CERT`
switch on the tests of the logins and of TLS; the file says how to start those servers (the NKey and
JWT ones from `tests/data/nkey.conf` and `jwt.conf`).

## Trademarks

This is an independent client for [NATS](https://nats.io/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the NATS project. NATS is a trademark of The Linux Foundation.

## License

Apache 2.0.
