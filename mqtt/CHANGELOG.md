# Changelog

## Unreleased

- The task that watched the time limits of waiting calls is gone: they wait with a limit of their own. A program that
  connects, publishes once and closes takes 1 ms less, and `close()` waits for nothing but the broker. Needs Suraes 0.6.
- A login in a URL may have letters outside ASCII as they are: `ü` in the name or the password made the password wrong.
- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.

## 0.2.3

- Runs on Suraes 0.7 too.

## 0.2.2

- Works with Suraes 0.6 too (`suraes = ">=0.4, <0.7"`). No change in the code.

## 0.2.1

- Works with Suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.2.0

Needs Suraes 0.4.

- Base64 (`mqtt/b64`, the WebSocket handshake keys) and the `%xx` decoding of user and password in broker addresses now use `std.base64` and `std.url` (Suraes 0.4) instead of the package's own copies. Same results for valid input (`b64.decode` is now stricter only on malformed text: a length of 4k+1 or non-zero spare bits give nil).

## 0.1.0

The first release: an MQTT client in pure Suraes, on `std.net` and `std.tls`, with no C
library.

- **Protocols**: MQTT 3.1.1 and 5.0, over TCP, TLS (`mqtts://`, system or custom roots,
  `tlsInsecure`) and WebSocket (`ws://`, `wss://`, subprotocol `mqtt`). `connect` takes a URL
  with a login and a list of brokers to try in turn.
- **Connecting**: clean session / clean start, session expiry, keep-alive with `PINGREQ` and
  dead-connection detection, user name and password, a last will (with the properties of 5.0),
  the `CONNACK` of both versions (return and reason codes, reason strings, the broker's limits
  as `ServerInfo`), broker-assigned client ids, maximum packet size, receive maximum, and the
  `AUTH` exchange of enhanced authentication (with a handler; tested against the codec only).
- **Publishing**: QoS 0, 1 and 2 with the full `PUBACK`, `PUBREC`/`PUBREL`/`PUBCOMP`
  flows, retained messages, packet-id management, an in-flight window that blocks a
  publisher for room, duplicate flag on resend, `publishWait` and tokens to wait for an
  acknowledgement, `flush`. Publishes are gathered in a buffer that a task of its own
  writes in large pieces.
- **Subscribing**: wildcards (`+`, `#`), shared subscriptions (`$share/…`), the options of
  5.0 (no local, retain as published, retain handling), subscription identifiers (every
  subscription of a 5.0 client is numbered, so that overlapping filters get one copy
  each), `Sub.next(timeout)`, `tryNext`, `nextBatch`, `forEach`, `subscribeFn` (a callback on
  its own task), `unsubscribe`, slow-consumer limits (`pendingMsgs`, `pendingBytes`; dropped
  messages are counted), and `messages()` for what no subscription took (a kept session).
- **MQTT 5.0 properties**: all of them, as `packet.Props`: topic aliases (`autoAlias`, or by
  hand), message expiry, content type, payload format, response topic and correlation data
  (`request` and `respond`), user properties, reason strings, server keep-alive and
  references, session expiry, authentication method and data.
- **Reconnecting**: with backoff; the session is resumed (unacknowledged QoS 1 and 2
  messages sent again with the duplicate flag, `PUBREL` again), the subscriptions are made
  again when the broker has no session, and publishes made while there is no connection
  wait in an offline buffer (`offlineBuffer`, `offlineMessages`). A refused login is not retried.
- **`abort`**, **`disconnect(code)`**, **`reconnect`**, **`close`**.
- **Benchmarks** against rumqttc, paho.mqtt.golang, mqtt.js and paho-mqtt (MQTT 3.1.1,
  rumqttd): publishing at QoS 0, 1 and 2 is 1.8 to 3.2 times the fastest of them; rumqttc is a
  little ahead when one client publishes and receives at QoS 1, and starts faster. The
  numbers are in the README and `bench/RESULTS.md`.
- **Not supported**: client certificates in TLS (`std.tls` has none yet), WebSocket
  compression, and MQTT-SN or MQTT over QUIC.
