<h3 align="center">mqtt — an MQTT client in pure Suraes</h3>

<p align="center">
  MQTT 3.1.1 and 5.0 over TCP, TLS and WebSocket: QoS 0, 1 and 2, retained messages, last will,
  shared subscriptions, request and response, reconnecting with session resumption.<br>
  On <code>std.net</code> and <code>std.tls</code>: no C library, no OpenSSL.
</p>

## Install

```sh
suraes add mqtt               # or mqtt@0.2.4
```

mqtt 0.2 needs Suraes 0.4. With Suraes 0.3, use mqtt 0.1.0:
`suraes add mqtt --git https://github.com/ilhamelmujib/suraes-packages.git --tag mqtt-v0.1.0 --dir mqtt`.

## Quick start

```suraes
import pkg.mqtt

fun main() -> Result[(), Error] {
    let c = mqtt.connect("mqtt://127.0.0.1:1883", clientId="demo")?

    // publish and subscribe; `+` is one level, `#` is the rest
    let sub = c.subscribe("greet/+", qos=1)?
    c.publish("greet/world", "hello", qos=1)?
    print((sub.next(2.0)?).text())            // hello

    // a message of QoS 1 or 2 can be waited for
    c.publishWait("greet/again", "acknowledged", qos=2)?

    c.close()                                 // says goodbye to the broker
    ok(())
}
```

More in [examples/](examples/): [pubsub.sur](examples/pubsub.sur), [qos.sur](examples/qos.sur),
[request.sur](examples/request.sur), [session.sur](examples/session.sur),
[websocket.sur](examples/websocket.sur).

## Benchmarks

<!-- bench:start -->
The same workloads in Suraes and in rumqttc (Rust), paho.mqtt.golang (Go), mqtt.js (Node)
and paho-mqtt (Python), MQTT 3.1.1 against one rumqttd broker on the same machine (Apple M5,
macOS, loopback, median of 3 runs, each client in a process of its own). [bench/](bench/)
has the programs and how to run them; [bench/RESULTS.md](bench/RESULTS.md) every table, with
CPU time per message and memory.

Messages per second, higher is better:

| Workload | Suraes | rumqttc | paho.mqtt.golang | mqtt.js | paho-mqtt |
|---|---:|---:|---:|---:|---:|
| publish QoS 0, 16 bytes | **2,438,320** | 799,748 | 108,015 | 1,054,015 | 149,399 |
| publish QoS 0, 1 KB | **1,710,009** | 709,270 | 103,682 | 974,207 | 152,467 |
| publish QoS 1, 16 bytes | **1,687,210** | 633,909 | 83,365 | 258,576 | 21,102 |
| publish QoS 2, 16 bytes | **1,493,908** | 599,813 | 6,347 | 136,792 | 18,035 |
| publish and receive QoS 0, 16 bytes | **1,299,143** | 1,275,762 | 86,381 | 585,768 | 56,311 |
| publish and receive QoS 1, 16 bytes | 797,133 | **838,513** | did not finish | 223,102 | 15,382 |
| publish and receive QoS 1, 1 KB | 679,509 | **691,887** | did not finish | 188,238 | 15,731 |

| Other measures (lower is better) | Suraes | rumqttc | paho.mqtt.golang | mqtt.js | paho-mqtt |
|---|---:|---:|---:|---:|---:|
| round trip QoS 1, p99 (µs) | **52.2** | 56.0 | 93.5 | 61.0 | 106.9 |
| CPU per message, publish QoS 1 (µs) | **0.28** | 2.90 | 33.10 | 4.50 | 49.40 |
| peak memory, publish QoS 0 (MB) | **4.7** | 8.4 | 672.8 | 245.1 | 402.7 |
| connect + first QoS 1 publish acknowledged (ms) | 0.84 | **0.28** | 0.45 | 20.44 | 1.86 |
| 1,000 connections, CPU time (s) | 0.51 | **0.16** | 0.51 | 0.39 | 5.17 |

Where it is behind: rumqttc is 2% to 5% ahead when one client both publishes and receives
at QoS 1, connects and gets its first acknowledgement in a third of the time, and spends a
third of the CPU on 1,000 connections; mqtt.js has the lowest median round trip at QoS 0
(31.5 µs against 35.0). Publishing alone, Suraes is 1.8 to 3.2 times the fastest other
client, at under a third of its CPU per message.
<!-- bench:end -->

## What it does

| | |
|---|---|
| `mqtt.connect(url, …)` | `mqtt://`, `mqtts://`, `ws://`, `wss://`; `user:password@`; a list of brokers separated by commas |
| `c.publish(topic, text, qos=, retain=, props=)`, `publishBytes` | gathered and written in large pieces; QoS 1 and 2 wait in the table of in-flight messages |
| `c.publishWait(…)`, `publishToken(…)` → `Token.wait(timeout)` | wait for `PUBACK` or `PUBCOMP`; a token lets many messages be in flight |
| `c.subscribe(filter, qos=, noLocal=, retainAsPublished=, retainHandling=, …)` | wildcards, `$share/group/filter`, the options of 5.0, slow-consumer limits |
| `sub.next(timeout)`, `tryNext()`, `nextBatch(max, timeout)`, `forEach(timeout, f)`, `unsubscribe()` | `err(.timeout)`, `err(.closed)` |
| `c.subscribeFn(filter, handler, …)` | the handler runs on a task of its own, in order |
| `c.request(topic, text, timeout=)`, `c.respond(msg, text)` | MQTT 5.0 response topic and correlation data; one subscription for all answers |
| `c.flush()`, `close()`, `disconnect(code)`, `abort()`, `reconnect()` | `flush` is a `PINGREQ` round trip plus every acknowledgement |
| `c.messages()` | what no subscription took: the messages of a session the broker kept |
| `c.isConnected()`, `stats()`, `serverInfo()`, `clientId()`, `lastError()` | |

A [`Client`](src/lib.sur) is one connection, safe to use from many tasks. One task reads what the
broker sends and hands it to the subscriptions; another writes what publishers have gathered.

### Connecting

```suraes
let c = mqtt.connect("mqtts://alice:secret@broker.example.com", tlsRoots="ca.pem", clientId="billing",
    keepAlive=30, will=Will(topic="status/billing", payload="offline".bytes(), qos=1, retain=true))?
let c = mqtt.connect("wss://broker.example.com/mqtt")?                 // a WebSocket over TLS
let c = mqtt.connect("10.0.0.5:1883,10.0.0.6:1883", version=4)?        // MQTT 3.1.1, two brokers
```

`version=5` (MQTT 5.0) is the default; `version=4` is 3.1.1. `timeout` bounds the connection and
its handshake. `cleanStart=false` asks the broker to resume the client's session (with 5.0 it
also needs `sessionExpiry`); `serverInfo().sessionPresent` says whether it did. `keepAlive`
seconds of silence make the client ping; a broker that does not answer in `pingTimeout` is
taken for dead and the client reconnects.

### QoS and the window

A message of QoS 1 or 2 stays in a table until the broker has acknowledged it (`PUBACK`, or
`PUBREC`, `PUBREL` and `PUBCOMP`), and is sent again, with the duplicate flag, after a reconnect.
At most `inflight` (1,000) are in flight, and never more than the broker's receive maximum;
`publish` waits for room (at most `publishTimeout` seconds, then `err(.timeout)`).
`publishWait` waits for the acknowledgement of one message, `publishToken` returns a token to
wait on later, and `flush` waits for all of them.

### Subscriptions

```suraes
let jobs = c.subscribe("$share/workers/jobs/#", qos=1)?    // one worker of the group gets each job
while true {
    let job = jobs.next(5.0).ok() else { break }            // ends on a timeout or a close
    handle(job)
}
```

A subscription holds at most `pendingMsgs` (65,536) messages and `pendingBytes` (64 MiB) that
nobody has taken; past them, new messages are dropped and counted (`sub.dropped()`), and
`c.lastError()` says so. A `Msg` has `topic`, `payload`, `text()`, `qos`, `retain`, `dup`,
`packetId`, and `props` (MQTT 5.0: `responseTopic()`, `correlationData()`, `userProperty(name)`).

With MQTT 5.0 every subscription is numbered, so a message that matches two of the client's
filters comes once to each. With 3.1.1 the broker may send a copy per matching subscription, and
the client cannot tell them apart: it gives each copy to every subscription that matches.

### MQTT 5.0

The properties are fields of `packet.Props` (`import pkg.mqtt.packet.{Props, Will}`): message expiry,
content type, payload format, response topic, correlation data, user properties, topic alias,
reason strings, session expiry, authentication. `autoAlias=true` makes the client use topic aliases
for the topics it publishes to, as many as the broker allows.

```suraes
var p = Props()
p.contentType = "application/json"
p.messageExpiry = 60
p.userProperties = [("trace-id", "abc123")]
c.publish("orders/new", body, qos=1, props=p)?
let answer = c.request("orders/status", "17", timeout=2.0)?     // response topic and correlation data
```

### Reconnecting

With `reconnect=true` (the default) a lost connection is retried over the broker list, waiting
`reconnectMin` seconds (0.1) and twice as long each time up to `reconnectMax` (30). The messages of
QoS 1 and 2 that were not acknowledged go again; the subscriptions are made again when the
broker has no session for the client; publishes made meanwhile wait in the offline buffer (up to
`offlineBuffer` bytes of QoS 0 and `offlineMessages` of QoS 1 and 2). A login that the broker
refuses is not retried.

### Not supported

- Client certificates in TLS: `std.tls` has none yet.
- WebSocket compression (`permessage-deflate`), MQTT-SN, MQTT over QUIC.
- Enhanced authentication (`AUTH`) is implemented and tested against the codec, not against a
  broker with an authentication method.

## Tests

```sh
suraes test        # the tests that need no broker always run
sh tests/broker/start.sh /tmp/mqtt-broker     # starts Mosquitto with every listener the tests use
MQTT_ADDR=127.0.0.1:18830 MQTT_CA=/tmp/mqtt-broker/ca.pem suraes test
```

`tests/unit_test.sur` checks the bytes of every packet of both versions, properties, topics and
addresses. `live_test.sur`, `live_v5_test.sur` and `live_net_test.sur` (TLS, WebSocket, logins,
and a proxy that cuts and freezes connections to test reconnecting) run against a broker and
pass without doing anything when none answers; [tests/broker/](tests/broker/) says how to start one.

## Trademarks

This is an independent client for [MQTT](https://mqtt.org/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by OASIS. MQTT is an OASIS standard; its name and logo belong to their owner.

## License

Apache 2.0.
