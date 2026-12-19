# Changelog

## 0.2.1

- Works with suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.2.0

Needs suraes 0.4.

- **NKey and `.creds` logins.** `connect` and `connectUrl` take `credsFile` (a user JWT and
  its NKey seed, as `nsc` writes them) and `nkeySeed` (`SU…`, a login with an NKey): the
  client signs the server's nonce with ed25519. Checked against keys and signatures made
  by Go's `nkeys`, and against nats-server 2.15 with an NKey user and with an operator,
  an account and a user JWT. Needs suraes 0.4 (`std.crypto.ed25519`).
- **Base64 and `%xx` escapes come from the standard library.** JetStream message bodies
  are read with `std.base64` and the login of a `nats://` URL with `url.percentDecode`;
  the package's own copies are gone. Nothing changes for callers.

## 0.1.0

The first release: a NATS client in pure suraes, on `std.net` and `std.tls`, with no C
library.

- **Core**: `connect` and `connectUrl` (`nats://`, `tls://`, several servers), the
  `INFO`/`CONNECT` handshake, user and password or token logins, TLS (`secure`,
  `tlsRoots`, `tlsInsecure`; a server that wants TLS upgrades a plain connection and the
  client follows), `PING`/`PONG` keepalive that drops a dead connection.
- **Publishing**: `publish`, `publishBytes`, reply subjects, headers (`HPUB`), the
  server's payload limit. Publishes are gathered in a buffer that a task of its own
  writes in large pieces.
- **Subscribing**: wildcards, queue groups, `Sub.next(timeout)`, `tryNext`,
  `subscribeFn` (a callback on its own task), `unsubscribe(max)`, auto-unsubscribe
  `maxMsgs`, slow-consumer limits (`pendingMsgs`, `pendingBytes`; dropped messages are
  counted).
- **Request and reply** over one subscription for all replies; `503` no-responders
  becomes `NatsError.noResponders`.
- **`flush`** (a `PING` round trip), **`drain`**, **`close`**.
- **Reconnecting**: the client connects again to any server of its list (and the ones
  the cluster announces), resubscribes (with the remaining count of an auto-unsubscribe),
  and sends the publishes that waited in a buffer (`reconnectBuffer`).
- **JetStream**: streams (`addStream`, `streamInfo`, `deleteStream`, `purgeStream`),
  acknowledged publishes (`PubAck`, `Nats-Msg-Id` de-duplication), durable pull
  consumers (`addConsumer`, `fetch`, `ack`, `ackSync`, `nak`, `term`, `inProgress`),
  and key-value buckets (`put`, `get`, `create`, `update`, `delete`, `purge`, `keys`).
- **Faster than nats.go, async-nats and nats-py** on the workloads of `bench/` that it
  was measured on; see the README.
- **Not supported**: NKEY and JWT (`.creds`) logins (`std.crypto` has no ed25519),
  ordered/push consumers, object store, JetStream `Watch`, and the leaf-node and
  websocket transports of the server.
