<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-root-dark.svg?v=10">
  <img alt="suraes packages" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-root-light.svg?v=10" width="100%">
</picture>
</p>

<p align="center">
  <img alt="written in pure suraes" src="https://img.shields.io/badge/written%20in-pure%20suraes-c9a45c?style=flat-square">
  <img alt="no C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="TLS 1.3" src="https://img.shields.io/badge/TLS-1.3-0e1512?style=flat-square">
  <a href="LICENSE"><img alt="license Apache 2.0" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

<p align="center">
  The twenty-eight official packages of <a href="https://github.com/ilhamelmujib/suraes">suraes</a>: databases, messaging, storage,<br>
  the web and AI, written in suraes with no C library and no OpenSSL,<br>
  most of them measured against the best libraries of C, Go and Rust.
</p>

## Packages

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-postgres.svg?v=3" width="48" align="left" alt="">
      <h3><a href="postgres/">postgres</a></h3>
      PostgreSQL: rows into your structs, transactions, migrations, pools, pipelines,
      COPY, LISTEN/NOTIFY, TLS 1.3 with SCRAM.
      <br><br>
      <b>Up to 1.9× faster than libpq</b>, and faster than the clients of C, Rust, Go,
      JavaScript and Python in every workload on Linux.
      <br><br>
      <code>v0.5.0</code> · <a href="postgres/#benchmarks">benchmarks</a> · <a href="postgres/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-mysql.svg?v=3" width="48" align="left" alt="">
      <h3><a href="mysql/">mysql</a></h3>
      MySQL: prepared statements, rows into your structs, transactions, migrations, pools,
      pipelines, LOAD DATA, TLS 1.2/1.3, caching_sha2 and native logins, unix sockets.
      <br><br>
      <b>Up to 4.6× faster than libmysqlclient and the clients of Rust, Go, JavaScript
      and Python</b> where the client is the cost; level where the server is.
      <br><br>
      <code>v0.5.0</code> · <a href="mysql/#benchmarks">benchmarks</a> · <a href="mysql/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-redis.svg?v=3" width="48" align="left" alt="">
      <h3><a href="redis/">redis</a></h3>
      Redis: every data type, pools, pipelines, transactions, publish/subscribe, Lua
      scripts, scans, TLS and unix sockets.
      <br><br>
      <b>At least 1.3× faster than the clients of C, Rust and Go</b>, in every
      workload on Linux.
      <br><br>
      <code>v0.3.2</code> · <a href="redis/#benchmarks">benchmarks</a> · <a href="redis/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-sqlite.svg?v=3" width="48" align="left" alt="">
      <h3><a href="sqlite/">sqlite</a></h3>
      SQLite: rows into your structs, prepared statements, transactions, migrations, a pool for
      tasks, functions in suraes. Loads the system's <code>libsqlite3</code> at run time: no
      header, no linking.
      <br><br>
      <b>Level with rusqlite</b>, and 2–4.5× ahead of the Go, JavaScript and Python clients
      on scans.
      <br><br>
      <code>v0.4.0</code> · <a href="sqlite/#benchmarks">benchmarks</a> · <a href="sqlite/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-mcp.svg?v=3" width="48" align="left" alt="">
      <h3><a href="mcp/">mcp</a></h3>
      The Model Context Protocol: a server (stdio and HTTP) and a client, for both eras
      of the protocol, tools, resources, prompts, progress, cancellation.
      <br><br>
      <b>More calls a second than the official SDKs of Rust, Go, TypeScript and Python</b>
      in every workload measured on macOS.
      <br><br>
      <code>v0.3.1</code> · <a href="mcp/#benchmarks">benchmarks</a> · <a href="mcp/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-web.svg?v=3" width="48" align="left" alt="">
      <h3><a href="web/">web</a></h3>
      A web framework: routes with parameters, middleware, JSON into your structs, forms and
      uploads, cookies, static files and server-sent events, on its own HTTP/1.1 server.
      <br><br>
      <b>Level with actix-web and axum in requests a second</b>, with half the idle memory of
      actix-web and a 0.47 MB binary.
      <br><br>
      <code>v0.4.0</code> · <a href="web/#benchmarks">benchmarks</a> · <a href="web/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-websocket.svg?v=3" width="48" align="left" alt="">
      <h3><a href="websocket/">websocket</a></h3>
      WebSocket (RFC 6455): a client for <code>ws://</code> and <code>wss://</code>, and the server
      side on its own or behind <a href="web/">web</a>; pings, fragments, the close handshake,
      the right close code for a peer that breaks the protocol.
      <br><br>
      Benchmarks and the Autobahn test suite are still to come.
      <br><br>
      <code>v0.2.2</code> · <a href="websocket/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-mongodb.svg?v=3" width="48" align="left" alt="">
      <h3><a href="mongodb/">mongodb</a></h3>
      MongoDB: BSON, typed documents, cursors, bulk writes, aggregation, indexes, sessions and
      transactions, retryable writes, pools, SCRAM logins, TLS.
      <br><br>
      <b>Faster than the official Go and Rust drivers on inserts, lookups and BSON</b>, with about
      3× less CPU per operation; behind them on start-up with a password login and on decoding
      into nested structs.
      <br><br>
      <code>v0.4.0</code> · <a href="mongodb/#benchmarks">benchmarks</a> · <a href="mongodb/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-yaml.svg?v=3" width="48" align="left" alt="">
      <h3><a href="yaml/">yaml</a></h3>
      YAML 1.2: documents as values or as your <code>@derive(Json)</code> structs, every scalar
      style, anchors and aliases, tags, several documents in one text, and an emitter.
      <br><br>
      <b>Passes all 402 cases of the yaml-test-suite</b>, and stops alias bombs and deep nesting
      at set limits.
      <br><br>
      <code>v0.1.0</code> · <a href="yaml/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-nats.svg?v=3" width="48" align="left" alt="">
      <h3><a href="nats/">nats</a></h3>
      NATS, with JetStream and key-value: wildcards, queue groups, headers; request/reply that knows when no one answers; JetStream streams, pull consumers, key-value buckets.
      <br><br>
      <b>Faster than nats.go, async-nats and nats-py</b> at publishing and at request/reply; slower to connect.
      <br><br>
      <code>v0.3.0</code> · <a href="nats/#benchmarks">benchmarks</a> · <a href="nats/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-mqtt.svg?v=3" width="48" align="left" alt="">
      <h3><a href="mqtt/">mqtt</a></h3>
      MQTT 3.1.1 and 5.0, over TCP, TLS and WebSocket: retained messages and last will; shared subscriptions, request/response, topic aliases; backoff on reconnect, and an offline buffer.
      <br><br>
      <b>QoS 0, 1 and 2</b>, sessions that resume, and a client that reconnects by itself.
      <br><br>
      <code>v0.2.2</code> · <a href="mqtt/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-amqp.svg?v=3" width="48" align="left" alt="">
      <h3><a href="amqp/">amqp</a></h3>
      RabbitMQ, AMQP 0-9-1, over TCP or TLS: publisher confirms and returned messages; consumers with prefetch and acknowledgements; exchanges, queues, bindings, transactions.
      <br><br>
      <b>The highest rate in every throughput row</b> against amqp091-go, amqprs, lapin, pika and amqplib; amqprs and amqplib use less CPU when consuming.
      <br><br>
      <code>v0.1.2</code> · <a href="amqp/#benchmarks">benchmarks</a> · <a href="amqp/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-grpc.svg?v=3" width="48" align="left" alt="">
      <h3><a href="grpc/">grpc</a></h3>
      gRPC over HTTP/2, with code from <code>.proto</code> files: unary and streaming calls, deadlines, metadata; status codes and gzip, checked against grpc-go; HTTP/2 flow control and HPACK, no C library.
      <br><br>
      <b>Servers level with tonic and ahead of grpc-go</b>; the unary client faster than both, server streams slower than tonic.
      <br><br>
      <code>v0.1.2</code> · <a href="grpc/#benchmarks">benchmarks</a> · <a href="grpc/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-s3.svg?v=3" width="48" align="left" alt="">
      <h3><a href="s3/">s3</a></h3>
      AWS S3, MinIO, R2, B2, Ceph: objects, buckets, listings, conditional requests; multipart uploads and downloads in parallel parts; presigned URLs, retries, a keep-alive pool.
      <br><br>
      <b>1.7× the 4 KB GETs a second</b> of the fastest other SDK (Go, Rust); the Rust SDK downloads a large file to disk faster.
      <br><br>
      <code>v0.2.2</code> · <a href="s3/#benchmarks">benchmarks</a> · <a href="s3/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-smtp.svg?v=3" width="48" align="left" alt="">
      <h3><a href="smtp/">smtp</a></h3>
      Any SMTP server, over STARTTLS or TLS: HTML, attachments, inline images, non-ASCII headers; PLAIN, LOGIN, CRAM-MD5 and XOAUTH2 logins; pipelining, chunking, and a pool for many tasks.
      <br><br>
      <b>About twice the messages a second</b> of lettre, net/smtp, go-mail, nodemailer and smtplib; behind lettre at encoding an attachment.
      <br><br>
      <code>v0.2.2</code> · <a href="smtp/#benchmarks">benchmarks</a> · <a href="smtp/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-jwt.svg?v=3" width="48" align="left" alt="">
      <h3><a href="jwt/">jwt</a></h3>
      JSON Web Tokens, HS, RS, PS256/384/512 and ES256/384: an allow-list of algorithms per verifier; <code>none</code> refused; <code>exp</code>, <code>nbf</code>, <code>iss</code>, <code>aud</code> and more checked by default; keys from PEM, DER and JWK; a JWKS client that caches.
      <br><br>
      <b>HS256 signing and RS256 verification at Go’s level</b>, behind Rust; RSA and ECDSA signing slower than the other libraries.
      <br><br>
      <code>v0.1.3</code> · <a href="jwt/#benchmarks">benchmarks</a> · <a href="jwt/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-image.svg?v=3" width="48" align="left" alt="">
      <h3><a href="image/">image</a></h3>
      Images, PNG, JPEG, GIF, BMP and PPM: every file of PngSuite read as libpng reads it; four resize filters, crops, flips, turns; <code>toTensor</code> for <code>std.ai</code>; limits for hostile files.
      <br><br>
      <b>The same JPEG pixels as libjpeg-turbo</b>, bit for bit, and resizes within 1 of Pillow’s.
      <br><br>
      <code>v0.1.3</code> · <a href="image/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-openai.svg?v=3" width="48" align="left" alt="">
      <h3><a href="openai/">openai</a></h3>
      OpenAI and compatible servers (vLLM, llama.cpp, Ollama): streaming that can be cancelled; a tool-calling loop; <code>chatJson[T]</code> into your structs; retries that follow <code>Retry-After</code>, a keep-alive pool.
      <br><br>
      <b>Chat, streaming, tool calls, structured output and embeddings</b> for OpenAI’s API and the servers that speak it.
      <br><br>
      <code>v0.2.2</code> · <a href="openai/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-hf.svg?v=3" width="48" align="left" alt="">
      <h3><a href="hf/">hf</a></h3>
      The Hugging Face Hub, in Python’s own cache: resumable downloads, parallel parts for big files; SHA-256 checks of every large file; snapshots with allow and ignore patterns.
      <br><br>
      <b>A 61-file snapshot in 14 ms</b> from a local Hub (Python 193 ms, Rust 31–39 ms); on huggingface.co level with Python or about 14% behind.
      <br><br>
      <code>v0.2.2</code> · <a href="hf/#benchmarks">benchmarks</a> · <a href="hf/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-kafka.svg?v=3" width="48" align="left" alt="">
      <h3><a href="kafka/">kafka</a></h3>
      Apache Kafka: a batching producer with acks, idempotence and gzip/snappy/lz4; consumers alone or in a group with commits; topic admin; TLS, SASL PLAIN and SCRAM.
      <br><br>
      <b>Faster than franz-go and librdkafka at producing small records</b>, with lower latency and 6 MB of memory against 43–158 MB; franz-go consumes 1.2–1.7× faster.
      <br><br>
      <code>v0.2.0</code> · <a href="kafka/#benchmarks">benchmarks</a> · <a href="kafka/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-oauth.svg?v=3" width="48" align="left" alt="">
      <h3><a href="oauth/">oauth</a></h3>
      OAuth 2.0 and OpenID Connect clients: the code flow with PKCE, client credentials, refresh tokens that renew once however many tasks ask, the device flow, revocation and introspection; discovery, a key cache that follows rotation, and ID token validation.
      <br><br>
      <b>RS256 ID tokens checked 9% faster than go-oidc</b> and 3.5× faster than the Rust <code>openidconnect</code> crate; ES256 is 8× slower than go-oidc.
      <br><br>
      <code>v0.1.0</code> · <a href="oauth/#benchmarks">benchmarks</a> · <a href="oauth/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-otel.svg?v=3" width="48" align="left" alt="">
      <h3><a href="otel/">otel</a></h3>
      OpenTelemetry: traces and metrics, W3C trace context, samplers, a batch processor that never blocks; OTLP over HTTP in protobuf with retries, Prometheus text, log correlation, and a server span per request.
      <br><br>
      <b>Faster than the Go SDK</b> at an unsampled span (3×), counters, histograms and OTLP export, and level with the Rust SDK at an unsampled span; the Rust SDK is faster at everything else.
      <br><br>
      <code>v0.1.0</code> · <a href="otel/#benchmarks">benchmarks</a> · <a href="otel/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-clickhouse.svg?v=3" width="48" align="left" alt="">
      <h3><a href="clickhouse/">clickhouse</a></h3>
      ClickHouse over the native TCP protocol: columnar blocks in and out, every common type from <code>Int256</code> to nested <code>Map</code> and <code>Tuple</code>, LZ4 with CityHash checksums, query parameters, a pool for tasks, TLS.
      <br><br>
      <b>Faster than ch-go at round trips and at two of four scans</b>, with 30–40% of its memory on every scan; ch-go inserts 3–27% faster, and klickhouse answers <code>SELECT 1</code> 6% faster.
      <br><br>
      <code>v0.1.0</code> · <a href="clickhouse/#benchmarks">benchmarks</a> · <a href="clickhouse/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-anthropic.svg?v=3" width="48" align="left" alt="">
      <h3><a href="anthropic/">anthropic</a></h3>
      The Claude API: messages with streaming, tools and a tool loop, <code>messageJson[T]</code> into your structs, adaptive thinking, prompt caching, citations, server-side fallbacks; token counting, models and message batches; retries that follow <code>x-should-retry</code>.
      <br><br>
      <b>Faster than every official SDK at single requests and the first token</b>, with 6 MB of memory; the Rust SDK parses streams and batch results 2.5–2.7× faster.
      <br><br>
      <code>v0.1.0</code> · <a href="anthropic/#benchmarks">benchmarks</a> · <a href="anthropic/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-jobs.svg?v=3" width="48" align="left" alt="">
      <h3><a href="jobs/">jobs</a></h3>
      Background jobs in PostgreSQL: retries with backoff, delays and priorities, unique jobs, periodic jobs with cron schedules, and jobs inserted inside your own transaction; LISTEN/NOTIFY wakes an idle runner at once.
      <br><br>
      <b>Faster than River and apalis-postgres on every workload</b>: 1.2–3× River's throughput and a third of its start latency; apalis uses half the memory and less CPU on bulk inserts.
      <br><br>
      <code>v0.1.0</code> · <a href="jobs/#benchmarks">benchmarks</a> · <a href="jobs/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-pgvector.svg?v=3" width="48" align="left" alt="">
      <h3><a href="pgvector/">pgvector</a></h3>
      Vector search in PostgreSQL: vector, halfvec, sparsevec and bit types in pgvector's binary form, distance helpers, HNSW and IVFFlat indexes, binary COPY for bulk loads, and reciprocal rank fusion for hybrid search.
      <br><br>
      <b>Ahead of pgvector-go and pgvector-rust on COPY, reads and nearest-neighbor search</b>, with the lowest search latency and memory on one connection; their vector codecs are 2.6–5× faster.
      <br><br>
      <code>v0.1.0</code> · <a href="pgvector/#benchmarks">benchmarks</a> · <a href="pgvector/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-cache.svg?v=3" width="48" align="left" alt="">
      <h3><a href="cache/">cache</a></h3>
      An in-memory cache with a size limit, shared by tasks: quick_cache's CLOCK-Pro policy over sharded tables, entries that expire, any key with a hash.
      <br><br>
      <b>Hit ratio level with quick_cache's, above otter's and moka's</b>; ahead of quick_cache from 8 tasks and of otter in one task and on writes, behind quick_cache in one task and otter's lock-free reads from 8.
      <br><br>
      <code>v0.1.0</code> · <a href="cache/#benchmarks">benchmarks</a> · <a href="cache/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-templates.svg?v=3" width="48" align="left" alt="">
      <h3><a href="templates/">templates</a></h3>
      HTML templates compiled to suraes functions: expressions checked by the compiler, HTML escaping, layouts, includes, loops with an empty case, and whitespace control.
      <br><br>
      <b>5.5× as fast as templ and up to 27× as fast as html/template</b>, with a tenth of their memory; sailfish and askama are 2–7× faster.
      <br><br>
      <code>v0.1.0</code> · <a href="templates/#benchmarks">benchmarks</a> · <a href="templates/CHANGELOG.md">changes</a>
    </td>
  </tr>
</table>

## Install

Add a package to your project, then import it:

```sh
suraes add postgres
suraes add mysql
suraes add redis
suraes add sqlite
suraes add mcp
suraes add mongodb
suraes add web
suraes add websocket
suraes add yaml
```

`suraes add` picks the newest release that works with your suraes (`suraes add redis@0.3.0`
picks one), and pins it in `suraes.toml`. Adding by name needs suraes 0.4; with suraes 0.3,
give the source of a release made for it: `suraes add redis --git https://github.com/ilhamelmujib/suraes-packages.git --tag redis-v0.2.1 --dir redis`
(each package's CHANGELOG says which suraes it needs).

```suraes
import pkg.postgres
import pkg.mysql
import pkg.redis
import pkg.sqlite
import pkg.mcp
import pkg.mongodb
import pkg.web
import pkg.websocket
import pkg.yaml
```

## Why packages

The standard library holds what nearly every program needs; anything named after a
product (Redis, Postgres, S3) is a package here: a library a project adds when it needs
it, written and checked by the suraes project to the same rules as the standard library.

## Rules every package follows

- **Layout:** `suraes.toml` (with the suraes versions it was checked with:
  `suraes = ">=0.4, <0.5"`; a package for suraes 0.3 writes `>=0.3`, since 0.3 reads no bound),
  `src/lib.sur`, `tests/`, `examples/`, `README.md` (starting with its `suraes add` line),
  `CHANGELOG.md`.
- **Names:** after what the package talks to (`redis`); public names are lowerCamelCase,
  as in the standard library.
- **Errors:** failures of the environment (network, server, input) are `Result` with the
  package's own error enum; only a caller's bug panics. A library never prints.
- **Resources:** connections close themselves; every network call has a timeout with a
  default. Tests end with no leaks.
- **No global state:** a client is a value you create.
- **Docs:** every public item has a doc comment.
- **Pure suraes first:** a protocol is written in suraes; a C library only when
  rewriting it makes no sense, and then loaded from the system.
- **Dependencies:** the standard library and other official packages only.
- **Versions:** semver per package, tags `<name>-v<version>` (`redis-v0.2.0`); `0.x`
  until the API has had a real user. A patch release never breaks code; a change that
  does needs a new minor version and a `### Breaking` entry in the package's CHANGELOG,
  with how to move. When a new suraes minor comes out, every package is tested with it
  (suraes's own CI runs them with each `-dev` build) and released again with its bound
  raised.

`sh .ci/check.sh [package…]` runs the checks the CI runs: formatting, tests (live tests
read a server's address from the environment, as `REDIS_ADDR` and `PG_URL`), the README's `suraes
add` line, and every example built from a new project that adds the package.

`python3 assets/make_assets.py` redraws the banners and charts in `assets/`;
`python3 assets/make_glyph_icons.py` the icons of the packages without a brand mark of their own.

## License

Apache 2.0 (`LICENSE`).

<sub>PostgreSQL is a trademark of the PostgreSQL Community Association, MySQL a trademark
of Oracle and/or its affiliates, Redis a trademark of Redis Ltd., SQLite a trademark of Hipp, Wyrick & Company, Inc., and
MongoDB a trademark of MongoDB, Inc. These packages are not made, endorsed or supported by them; the
logos are shown only to say what each package talks to. The suraes logo belongs to the
suraes project.</sub>


<h1 align="center">web</h1>

<h3 align="center">A web framework in pure suraes.</h3>

<p align="center">
  Routes with parameters, middleware, JSON into your structs, forms and uploads, cookies,
  static files and server-sent events, on its own HTTP/1.1 server. No C libraries.
</p>

<p align="center">
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#guide">Guide</a> ·
  <a href="#what-it-does">Features</a> ·
  <a href="bench/">Run the benchmarks</a>
</p>

## Benchmarks

`pkg.web` against actix-web and axum (Rust) and Fiber (Go), each with its default number of
worker threads, all answering the same four routes with the same bytes (checked before
anything is timed). `wrk -t4` on the same machine, keep-alive, loopback; every server gets a
10 s warm-up, then 3 rounds of 10 s taken in turns. macOS 26 on an Apple M5 (4 performance
and 6 efficiency cores); suraes `main` after 0.3.0 (its scheduler fix is in the next release).

<!-- bench:start -->
Requests per second (median of 3 rounds of 10 s; higher is better):

| Workload | suraes<br><sub>pkg.web</sub> | Rust<br><sub>actix-web</sub> | Rust<br><sub>axum</sub> | Go<br><sub>Fiber</sub> |
|---|---|---|---|---|
| plaintext: `GET /plaintext` | 184k | **185k** | 183k | 181k |
| json: a struct as JSON | **173k** | 172k | 170k | 165k |
| param: `GET /users/:id` | **165k** | 165k | 164k | 160k |
| post-echo: JSON in, JSON out | 160k | **160k** | 160k | 157k |
| pipelined: 16 requests per write | 2.33M | **2.38M** | 1.34M | 1.08M |
| conn512: 512 connections | 165k | 165k | **167k** | 164k |

Latency, 99th percentile (ms; lower is better):

| Workload | suraes<br><sub>pkg.web</sub> | Rust<br><sub>actix-web</sub> | Rust<br><sub>axum</sub> | Go<br><sub>Fiber</sub> |
|---|---|---|---|---|
| plaintext: `GET /plaintext` | 0.84 | 0.80 | **0.77** | 0.93 |
| json: a struct as JSON | 0.95 | 0.88 | **0.84** | 1.05 |
| param: `GET /users/:id` | 1.01 | 0.88 | **0.85** | 1.09 |
| post-echo: JSON in, JSON out | 1.26 | **0.92** | 0.99 | 1.17 |
| pipelined: 16 requests per write | 14.01 | 11.31 | **3.34** | 5.88 |
| conn512: 512 connections | 3.64 | 3.31 | **3.20** | 3.21 |

Server CPU per request (µs, user and system time of all its threads; lower is better):

| Workload | suraes<br><sub>pkg.web</sub> | Rust<br><sub>actix-web</sub> | Rust<br><sub>axum</sub> | Go<br><sub>Fiber</sub> |
|---|---|---|---|---|
| plaintext: `GET /plaintext` | 25.7 | **22.0** | 24.9 | 27.3 |
| json: a struct as JSON | 27.8 | **22.6** | 26.0 | 29.1 |
| param: `GET /users/:id` | 29.5 | **23.8** | 27.1 | 30.5 |
| post-echo: JSON in, JSON out | 32.2 | **25.3** | 28.3 | 31.4 |
| pipelined: 16 requests per write | 2.6 | **2.6** | 5.2 | 3.9 |
| conn512: 512 connections | 28.4 | **24.0** | 27.2 | 29.3 |

| | suraes<br><sub>pkg.web</sub> | Rust<br><sub>actix-web</sub> | Rust<br><sub>axum</sub> | Go<br><sub>Fiber</sub> |
|---|---|---|---|---|
| binary (MB) | 0.47 | 3.34 | 0.96 | 10.76 |
| start to first answer (ms) | 12.8 | 11.7 | 11.8 | 13.1 |
| memory idle / 512 connections (MB) | 7.5 / 22.5 | 4.7 / 15.0 | 2.3 / 15.7 | 12.2 / 23.0 |
<!-- bench:end -->

What these say, plainly:

- **Requests per second** are a tie: all four are within 1–2% of each other on every workload
  but pipelining, closer than the spread between rounds. With 16 requests per write, suraes and
  actix-web serve about 2.3–2.4M a second, against 1.3M for axum and 1.1M for Fiber.
- **Latency**: suraes has the lowest average on four of six workloads. At the 99th percentile
  actix-web and axum are ahead by 0.05–0.3 ms, and pipelined by more (14 ms against 3–11 ms).
- **CPU**: suraes uses 10–25% more CPU per request than actix-web, and about as much as axum and
  Fiber. Most of the difference is time in the kernel.
- **Size**: the smallest binary (0.45 MB). Memory sits between the Rust servers and Fiber.

The gaps in p99 and CPU are being worked on; these numbers will change with them.

## Install

```sh
suraes add web               # or web@0.4.0
```

web 0.4 needs suraes 0.6. With suraes 0.5, use web 0.3.0: `suraes add web@0.3.0`.

## Quick start

```suraes
import pkg.web

@derive(Json)
struct Note {
    title: String
    done: Bool = false
}

fun main() -> Result[(), Error] {
    var app = web.App()
    app.get("/") { req -> ok(web.text("hello")) }
    app.get("/hello/:name") { req -> ok(web.text("hello, {req.param("name")}")) }
    app.post("/notes") { req ->
        let note: Note = req.json()?
        ok(web.json(note, status=201))
    }
    app.listen("127.0.0.1:8080")
}
```

```sh
curl localhost:8080/hello/ana                         # hello, ana
curl -X POST localhost:8080/notes -d '{"title": "x"}'  # {"title":"x","done":false}
```

[`examples/notes.sur`](examples/notes.sur) is a whole JSON API (list, add, read, change,
delete) with shared state, a logger, CORS and static files;
[`examples/events.sur`](examples/events.sur) streams server-sent events to a page.

## Guide

### Routes

`app.get`, `post`, `put`, `patch`, `delete` and `any` take a pattern and a handler. A
part of a pattern that starts with `:` matches one part of the path, and `*name` at the
end matches the rest of it. `req.param("id")` gives the value, decoded (`%20` is a space).

```suraes
app.get("/users/:id") { req -> ok(web.text("user {req.param("id")}")) }
app.get("/files/*path") { req -> ok(web.text(req.param("path"))) }  // /files/a/b.txt → a/b.txt
```

A pattern without parameters is found at once; the others are tried in the order they
were added. `HEAD` is answered by the `GET` route (without the body). A path that some
route has, but not for the request's method, gets `405 Method Not Allowed` with an
`Allow` header, and `OPTIONS` gets `204` with the same header.

### Handlers and errors

A handler is a `(Request) -> Result[Response, Error]`, so `?` works in it. An error
becomes a response:

| The error | The response |
|---|---|
| `err(req.fail(404, "no note 7"))` | `404`, the message as text |
| a body that `req.json()` cannot decode | `400`, with where JSON went wrong |
| a body that is not UTF-8 (`req.text()`) | `400` |
| any other error (`db.query(…)?`) | `500 Internal Server Error`, without the message (`app.debug = true` sends it) |

`app.onError = some({ req, status, message -> web.json(["error": message], status=status) })`
makes all of them, and the 404 and 405 of the router, as you like.

### Requests

| | |
|---|---|
| `req.method`, `req.path`, `req.rawQuery`, `req.body` | as sent |
| `req.param("id")` | a route parameter |
| `req.query("page")` | a query parameter, decoded, or `nil`; `req.queries()` all of them in order |
| `req.header("content-type")` | any case, or `nil`; `req.headers()` all of them (lowercase names), read from the request when first asked |
| `req.cookie("session")` | or `nil` |
| `req.ip()` | the client's IP address; behind a proxy, see [Behind a proxy](#behind-a-proxy) |
| `req.remoteAddr()` | the other end of the connection, `host:port` |
| `req.text()` | the body as text |
| `req.json()` | the body decoded into the type asked for (`let n: Note = req.json()?`) |
| `req.form()` | the fields of an `application/x-www-form-urlencoded` body |
| `req.multipart()` | the parts of a `multipart/form-data` body: fields and files (`name`, `filename`, `contentType`, `data`) |
| `req.set(k, v)`, `req.get(k)` | values that middleware passes on to handlers |

### Responses

`web.text(s)`, `web.html(s)`, `web.json(value)` (anything `Json`: a struct with
`@derive(Json)`, a list, a map), `web.bytes(b, contentType=…)`, `web.redirect(url)`,
`web.status(204)`, `web.file(req, path)` and `web.events { … }`, each with `status=`.
A response is a value: `.header(name, value)`, `.withStatus(code)` and
`.cookie(web.Cookie(name=…, value=…, maxAge=3600))` give a changed copy.

### Middleware

A middleware gets the request and `next`, the rest of the chain; it answers by itself,
or calls `next.run(req)` and may change the response. They run in the order of
`app.use`, before the router, so they see the requests no route takes too.

```suraes
app.use(web.logger { line ->                       // GET /notes 200 41µs
    print(line)
    io.flush()                                      // (import std.io) at once, not at exit
})
app.use(web.cors(origins=["https://app.example"]))  // and its preflight requests
app.use(web.requestId())    // X-Request-Id: the client's, or a new UUID v7
app.use(web.accessLog())    // a std.log event for each request, with the id
app.use { req, next ->
    let some(token) = req.header("authorization") else {
        return ok(web.text("sign in first", status=401))
    }
    req.set("user", userOf(token))
    next.run(req)
}
```

### More than one app

`app.mount("/api", api)` adds the routes of `api` under `/api`; `api`'s middleware runs
for them only, after the app's.

### Static files

`app.files("/assets", "public", maxAge=3600)` serves the files under `public/`: their
media type from the extension, an entity tag (`If-None-Match` gets `304`), byte ranges
(`Range` gets `206`), and a folder's `index.html`. A path that would leave the folder
(`..`, also encoded) is not found. `web.file(req, "public/index.html")` sends one file,
for a single-page application.

### Server-sent events

```suraes
app.get("/ticks") { req -> ok(web.events { s ->
    while s.connected() {
        if !s.send("tick", event="time", id="1") { break }
        time.sleep(1.0)
    }
}) }
```

The stream stays open while the function runs; `send` returns false once the client has
gone away.

### Serving

`app.listen("0.0.0.0:8080")` serves until the process ends. To stop it, bind first:

```suraes
let server = app.bind("127.0.0.1:0")?   // port 0: a free one
print(server.address)
scope {
    spawn app.serve(server)
    …
    server.stop()
}
```

A unix socket path (`/run/app.sock`) is an address too, for a proxy in front. Settings:
`app.maxBody` (10 MB; `413` above it), `app.maxHead` (64 KB; `431`), `app.idleTimeout`
(60 s a connection may wait for its next request).

### Behind a proxy

`req.ip()` is the address of the connection, which a client cannot fake. Behind a
reverse proxy (Caddy, nginx, a load balancer) that is the proxy, so tell the app which
proxies to believe:

```suraes
app.trustedProxies = ["10.0.0.0/8"]          // or "loopback", "private", "::1", "fd00::/8"
app.get("/") { req -> ok(web.text("hello {req.ip()}")) }
```

For a request from a trusted proxy, `req.ip()` reads `X-Forwarded-For` from the right,
skipping your proxies, and returns the first address that is not one of them. Whatever a
client puts in the header itself sits to the left of what your proxies added, so it
cannot pass for the client's address. Requests that do not come from a trusted proxy keep
the connection's address, header or not. `web.request(…, remoteAddr="203.0.113.7:5000")`
sets the address in tests.

Each connection is served by a lightweight task (a pool of 256, and more when they are
busy), so a handler may block on a database or a file without holding up the others.
Requests that arrive together on a connection (pipelining) are answered together.

## What it does

- HTTP/1.1 and 1.0: keep-alive, pipelining, bodies with a length or in chunks,
  `Expect: 100-continue`, `HEAD`, `Date`; a request with both `Content-Length` and
  `Transfer-Encoding`, or with two `Content-Length` headers, is refused (no request
  smuggling); response headers with CR, LF or NUL are not sent (no response splitting).
- Routing with `:params` and `*rest`, `405` with `Allow`, automatic `OPTIONS`, mounted apps.
- Middleware; `logger`, `accessLog` (`std.log` events), `requestId` and `cors` built in.
- Bodies: text, JSON into any `Json` type, forms, multipart uploads.
- Cookies (read, and set with every attribute), redirects, files with entity tags and
  ranges, server-sent events.
- Tests without a socket: `app.handle(web.request("GET", "/notes?page=2"))` returns the
  response, through the middleware and the router.

Not in 0.1.0: TLS (put the app behind a proxy such as Caddy or nginx, or a load
balancer), HTTP/2, WebSocket (a `websocket` package is planned), compression.

## Requirements

suraes 0.4 or later (web 0.1.0 works with suraes 0.3); macOS, Linux.


<h3 align="center">kafka — a Kafka client in pure suraes</h3>

<p align="center">
  Produce with batching, compression and idempotence; consume alone or in a group; create and list topics.<br>
  On <code>std.net</code> and <code>std.tls</code>: no C library, no librdkafka.
</p>

## Install

```sh
suraes add kafka               # or kafka@0.2.0
```

Needs suraes 0.6 and a broker of Kafka 2.1 or later (checked on 3.9).

## Quick start

```suraes
import pkg.kafka

fun main() -> Result[(), Error] {
    let c = kafka.connect("127.0.0.1:9092").mapErr({ e -> Error.msg(e.message()) })?
    let p = c.producer().mapErr({ e -> Error.msg(e.message()) })?
    let ack = p.sendText("greetings", "hello", key="ana").mapErr({ e -> Error.msg(e.message()) })?
    print("partition {ack.partition}, offset {ack.offset}")
    p.close().mapErr({ e -> Error.msg(e.message()) })?

    let cfg = kafka.ConsumerConfig(group="demo", topics=["greetings"], autoOffsetReset="earliest")
    let cons = c.consumer(cfg).mapErr({ e -> Error.msg(e.message()) })?
    for r in cons.poll(5.0).mapErr({ e -> Error.msg(e.message()) })? {
        print(r.keyText(), r.text())
    }
    cons.close()
    c.close()
    ok(())
}
```

More in [examples/](examples/): [produce.sur](examples/produce.sur), [group.sur](examples/group.sur),
[admin.sur](examples/admin.sur).

## What it does

| | |
|---|---|
| Cluster | several bootstrap addresses; metadata cache; leader moves, `NOT_LEADER`, lost connections and coordinator moves are retried after a refresh |
| Producer | batches per partition, `linger`, a sender task per broker with 5 requests in flight, `acks` 0/1/all, idempotence (producer id, sequences, in-order retries), keys hashed with the Java client's murmur2 (same partitions), sticky or round-robin without a key, headers, gzip / snappy / lz4, `send` (waits) and `produce` (returns), `flush`, backpressure |
| Consumer | fetch task per broker, `assign`, `seek`, `position`, `pause`; groups with `range` or `roundRobin` assignor, heartbeats, static membership, auto and manual commit, `autoOffsetReset`; records point into the response until `value()` is called |
| Admin | create / delete / list / describe topics, brokers, offset at a time |
| Security | TLS (system roots or a PEM file), SASL PLAIN, SCRAM-SHA-256, SCRAM-SHA-512 |

**Not done** (they are errors or absent, never faked): transactions and exactly-once; zstd (a
batch in zstd is an error on read, and `compression="zstd"` is refused); cooperative-sticky
rebalancing (rebalances are eager); incremental fetch sessions; reading from follower
replicas; `read_committed` isolation (aborted records are returned; control records are
skipped); re-authentication when a broker sets a session lifetime (the connection is made
again); OAUTHBEARER and GSSAPI; ACL and config APIs; message formats older than v2 (Kafka
0.11). Without idempotence (`acks` 0 or 1), a retry with several requests in flight can
put records of one partition out of order, as in the Java client; set `maxInFlight=1` to keep the order.

Logging is `std.log` (`SURAES_LOG=debug`).

## Errors

Every call that can fail returns `Result[_, kafka.KafkaError]`, an enum you can match:

```
when e {
    .broker(code, what) -> print("the broker said", kafka.errName(code), what)   // kafka.ERR_… are the codes
    .timeout(_) -> print("too slow")
    .connect(_) -> print("cannot reach the cluster")
    else -> print(e.message())
}
```

The cases are `.connect`, `.io`, `.protocol`, `.broker(code, what)`, `.timeout`, `.closed`,
`.unsupported`, `.auth` and `.config` (all but `.broker` carry a text). Without a `when`:
`e.message()`, `e.isRetriable()`, `e.isTimeout()` and `e.isBroker(kafka.ERR_TOPIC_ALREADY_EXISTS)`.
A record header is a plain struct, `kafka.Header(key="trace", value=id)`; `kafka.headerText(key, "text")`
is the shortcut for text values.

## Benchmarks

Eight workloads, the same in suraes, **franz-go** 1.22 and **librdkafka** (confluent-kafka-go
2.16, so cgo), against one Kafka 3.9 broker in docker on the same machine (macOS, Apple silicon,
10 cores). Median of 5 runs, each in a process of its own; [bench/](bench/) has the programs and
settings.

| workload | suraes | franz-go | librdkafka |
|---|---:|---:|---:|
| produce 2M × 16 B, acks=1 (records/s) | **7.07 M** | 6.79 M | 3.48 M |
| produce 2M × 16 B, acks=all, idempotent | **6.93 M** | 6.79 M | 3.45 M |
| produce 300k × 1 KiB, acks=1 | 597 k | **608 k** | 604 k |
| produce 300k × 1 KiB, acks=all, idempotent | 645 k | **679 k** | 562 k |
| consume 2M × 16 B | 11.2 M | **18.9 M** | 0.13 M ¹ |
| consume 300k × 1 KiB | 1.23 M | **1.47 M** | 0.41 M ¹ |
| end-to-end latency p50 / p99 (µs) | **183 / 246** | 208 / 281 | 193 / 400 |
| start-up: connect, metadata, close (ms) | 5 | **3** | 75 |

¹ confluent-kafka-go calls into C once per message; the number is the binding's, not librdkafka's.

suraes is ahead on small produce (by 4 to 2 %, within the run-to-run spread of franz-go's
best rounds), on latency, and on memory (6 MB against 43 to 158 MB for produce). It ties on
1 KiB produce, where the broker and CRC-32C are the limit; **franz-go is faster at reading** (1.2 to
1.7 times), at CPU per record at 1 KiB (suraes uses about 1.7 times as much), and at
start-up. The checksum is in suraes code (about 1.3 GB/s; the others use the processor's
instruction). Details in [bench/RESULTS.md](bench/RESULTS.md).

## Tests

`suraes test` needs a broker (`KAFKA_ADDR`, default `127.0.0.1:19092`; without one the live tests pass
by doing nothing). TLS, SASL and a 3-broker cluster (leader moves while producing and consuming)
are tested when `KAFKA_TLS_ADDR`, `KAFKA_SASL_ADDR`, `KAFKA_SASL_TLS_ADDR` or `KAFKA_CLUSTER_ADDR` are
set; see the header of each file in [tests/](tests/).


<h3 align="center">otel — OpenTelemetry in pure suraes</h3>

<p align="center">
  Traces and metrics, W3C trace context, samplers, a batch processor that never blocks the program;<br>
  OTLP over HTTP in protobuf, Prometheus text, and trace ids in your logs. On <code>std</code>: no C library.
</p>

## Install

```sh
suraes add otel               # or otel@0.1.0
```

otel 0.1 needs suraes 0.6.

## Quick start

```suraes
import pkg.otel

fun main() -> Result[(), Error] {
    // traces and metrics to an OpenTelemetry Collector: $OTEL_EXPORTER_OTLP_ENDPOINT, or http://localhost:4318
    let tel = otel.start(service="shop", version="1.4.0")
    let tracer = tel.tracer("shop")
    let orders = tel.meter("shop").counter("shop.orders", unit="1")

    let span = tracer.start("checkout", kind=otel.SpanKind.server)
    span.setText("customer.tier", "gold")
    span.setInt("cart.items", 3)

    let pay = tracer.start("charge card", parent=span.ctx, kind=otel.SpanKind.client)   // a child span
    pay.addEvent("3ds.challenge")
    pay.end()

    orders.add(1, [otel.text("status", "paid")])
    span.setStatus(otel.StatusCode.ok)
    span.end()

    let _ = tel.shutdown()      // exports what is still waiting, and ends the exporting tasks
    ok(())
}
```

More in [examples/](examples/): [tracing.sur](examples/tracing.sur) (spans printed to the console,
log lines with trace ids), [server.sur](examples/server.sur) (an HTTP server with a span per request
and `/metrics`), [metrics.sur](examples/metrics.sur) (metrics for Prometheus), and
[web/web_otel.sur](examples/web/web_otel.sur) (a middleware for the [`web`](../web/) package).

## Benchmarks

Eight workloads, the same in suraes, the **OpenTelemetry Go SDK** 1.48.0 and the **OpenTelemetry
Rust SDK** 0.33.1 (macOS, Apple silicon, 10 cores; median of 5 runs, each workload in a process of its
own, default settings of each SDK). [bench/](bench/) has the programs and how to run them;
`run.py` holds a lock so that timed runs do not overlap. The machine was shared with other
work, which moves single runs by a factor of two: all three SDKs ran in the same quiet minutes,
workload by workload, and the runs of one SDK are within 10% of each other.

**Where suraes is behind**: the Rust SDK is faster at everything that makes a recorded span or touches a counter
(by 5× at a span that is sampled, 2× at a counter with attributes, 2× at a histogram, 5× at a counter
with none), and the Go SDK is 3× faster when 8 threads add to one series.

#### Cost of one operation (nanoseconds, lower is better)

| Workload | suraes | otel-go | otel-rust |
|---|---:|---:|---:|
| span, sampling off (start, 3 attributes, end) | **39.6** | 125.3 | 40.8 |
| span, sampling on (default batch queue) | 587.3 | 576.3 | **104.5** |
| span, on, 8 threads | 444.5 | 502.0 | **187.8** |
| counter add, no attributes | 17.4 | 32.0 | **3.3** |
| counter add, 3 attributes | 110.6 | 283.6 | **51.1** |
| counter add, 3 attributes, 8 threads, one series | 668.3 | **232.8** | 322.0 |
| histogram record, 2 attributes | 99.9 | 233.7 | **46.4** |

#### Exporting 200,000 spans (five attributes and an event each) as OTLP over HTTP, 512 per request

| | suraes | otel-go | otel-rust |
|---|---:|---:|---:|
| spans per second, creating, encoding and sending (higher is better) | 916,607 | 574,460 | **1,164,911** |
| bytes sent per span | **240.3** | 247.9 | 247.9 |
| peak memory, MB (the whole queue is held) | **98** | 204 | 215 |
| CPU seconds, user + system | 0.29 | 0.75 | **0.19** |

#### Peak memory, MB (lower is better)

| | suraes | otel-go | otel-rust |
|---|---:|---:|---:|
| span, sampling off | **2.1** | 23.5 | 2.8 |
| span, sampling on | 9.3 | 23.4 | **3.6** |
| counter add, 3 attributes | **1.6** | 23.6 | 2.1 |
| histogram record, 2 attributes | **1.6** | 23.4 | 2.1 |

Notes on reading them. A span that is not sampled costs the same as in Rust and a third of Go:
three atomic adds for the ids, the sampler, and methods that return at once: no span record is made.
`span, on, 8 threads` drops most of its spans in every SDK that has the default queue of 2,048
(suraes 914,000 of 1,000,000, Go 569,000, Rust 326): a producer that makes spans faster than
one exporter task takes them loses the rest, which is what that queue is for; the numbers are
the cost of making them. The bytes per span differ because suraes writes no span flags and no
dropped counts that are zero.

## What it does

| | |
|---|---|
| `otel.start(service=, otlp=, sampler=, batch=, metricInterval=)` | tracing and metrics to OTLP, set up from the environment too; returns a `Telemetry` (`tracer(name)`, `meter(name)`, `prometheus()`, `flush()`, `shutdown()`) |
| `TracerProvider.make(resource, processors, sampler=)` | the pieces by hand; `provider.tracer(name, version)`, `forceFlush`, `shutdown` |
| `tracer.start(name, parent=, kind=, attrs=, links=, startNs=)` | a `Span`; `parent` is a `SpanContext` (`span.ctx`, or `otel.extract(headers)`); `nil` starts a trace |
| `span.setText`, `setInt`, `setDouble`, `setBool`, `setAttr`, `setAttrs` | no allocation on a span that is not recording; guard a costly list with `span.isRecording()` |
| `span.addEvent`, `recordError`, `setStatus`, `updateName`, `addLink`, `end`, `endAt` | `ok` is final; `error` carries a message; at most 128 attributes, events and links per span |
| `Sampler.alwaysOn`, `.alwaysOff`, `.ratio(0.1)`, `.following(root)`, `.parentBased(…)`, `Sampler.fromEnv()` | `ratio` decides by the trace id as the Go and Rust SDKs do; `following` is parent-based with the usual cases |
| `BatchProcessor.start(exporter, resource, BatchConfig(maxQueue=, maxBatch=, delay=, exportTimeout=))` | 2048 / 512 / 5 s / 30 s; `dropped()`, `exported()`, `failed()`, `flush`, `shutdown` |
| `otel.otlpTraces(OtlpConfig(…))`, `otel.otlpMetrics(…)` | `endpoint`, `headers`, `timeout`, `gzip`, `insecure`, `roots`, `retry=Retry(initial, max, maxElapsed)` |
| `otel.consoleExporter()`, `InMemoryExporter`, `SpanExporter(export=, close=)` | print spans, keep them for a test, or send them your way |
| `MeterProvider.make(resource)`, `provider.meter(name)`, `provider.addReader(exporter, interval)` | `collect()` gives the values of every instrument |
| `meter.counter`, `upDownCounter`, `gauge`, `histogram(bounds=)` | `add(n, attrs)`, `addDouble`, `set`, `record`; `double=true` for numbers; 2,000 series each, then an `otel.metric.overflow` series |
| `meter.observableGauge(name) { … }`, `observableCounter`, `observableUpDownCounter` | the callback returns `[Observation(value, attrs)]` at each collection |
| `otel.prometheus(provider)`, `otel.metricsResponse(provider)` | the text format 0.0.4: `_total`, unit suffixes, cumulative `_bucket{le=…}`, `target_info` |
| `otel.inject(ctx, &headers)`, `otel.extract(headers)`, `otel.parseTraceparent(s)` | `traceparent` and `tracestate`, with the names in any case |
| `otel.logger(span)`, `otel.loggerFor(ctx)` | a `std.log` logger whose lines carry `trace_id`, `span_id` and `trace_flags` |
| `ServerInstruments.make(tracer, meters)`, `inst.begin(method, route, headers)`, `call.finish(status)` | a server span and the request metrics, for any HTTP server; `otel.traced(inst, handler)` wraps a `std.http` handler |

### Tracing

```suraes
let res = otel.Resource.service("shop", version="1.4.0", namespace="prod")
let batch = otel.BatchProcessor.start(otel.otlpTraces(otel.OtlpConfig(endpoint="https://collector.example.com:4318",
    headers=["authorization": "Bearer {token}"], gzip=true)), res)
let provider = otel.TracerProvider.make(res, [batch.asProcessor()], sampler=otel.Sampler.following(otel.Sampler.ratio(0.1)))
let tracer = provider.tracer("shop", "1.4.0")
```

There is no "current span": a span's context is passed on, to a child (`parent=span.ctx`), to
another task (a `Span` is a small value that tasks share) or to another service (`inject`).
`span.end()` hands the span to the processors; the first `end` counts. A span that was not sampled
still has valid ids, so a trace that is not kept still continues into the services it calls.

**The batch processor** keeps a queue of at most `maxQueue` spans and exports when `maxBatch` are waiting or
every `delay` seconds, from a task of its own. A span that ends when the queue is full is dropped and counted,
never waited for. `flush(timeout)` and `shutdown(timeout)` wake the task at once; `shutdown` hands the last batch
an export deadline of `timeout`, so a collector that is down delays the end of the program by that much and no
more. A processor, or a `Telemetry`, whose last reference goes away shuts down by itself: forgetting
`shutdown` loses nothing, and does not leave tasks behind (suraes reports those as leaks).

### Propagation

```suraes
// serving: the context of the caller
let parent = otel.extract(req.headers)                      // SpanContext?
let span = tracer.start("GET /orders", parent=parent, kind=otel.SpanKind.server)

// calling: the context of this span
var headers: [String: String] = ["accept": "application/json"]
otel.inject(span.ctx, &headers)                             // traceparent, and tracestate when there is one
```

`traceparent` is read strictly: lower case only, exact lengths and separators, no all-zero ids, not version
`ff`, a later version may be longer; anything else gives `nil` (a new trace) and never a half-read context.
`tracestate` is kept when it is valid (32 members, key and value syntax, no repeated key) and dropped when
it is not; `traceStateSet` and `traceStateRemove` edit it.

### Metrics

```suraes
let m = provider.meter("shop")
let latency = m.histogram("shop.checkout.duration", unit="s", bounds=[0.01, 0.05, 0.1, 0.5, 1.0, 5.0])
latency.record(0.042, [otel.text("route", "/checkout")])
m.observableGauge("shop.queue.length", unit="1") { [otel.Observation(Double(queue.count))] }
```

Cumulative temporality only. The default histogram bounds (0 to 10,000) are those of the other SDKs;
pick your own when the unit is seconds. Series are found by their attributes, whatever the order they are given in.

### Prometheus and `/metrics`

```suraes
http.serve("0.0.0.0:9464", { req ->
    if req.path == "/metrics" { return otel.metricsResponse(provider) }
    …
})
```

`otel.prometheus(provider)` is the text; names get `_total` (counters) and `_seconds`, `_bytes`, `_milliseconds` from
the unit, dots become underscores, label values are escaped, and the resource is a `target_info` line.

### Logs

`std.log` has no hook for fields from outside, so correlation is a logger that carries them:

```suraes
let log = otel.logger(span)
log.info().str("order", "o-17").msg("placed")
// {"level":"info","time":"…","trace_id":"4bf92f3577b34da6a3ce929d0e4736ff","span_id":"00f067aa0ba902b7","trace_flags":"01","order":"o-17","msg":"placed"}
```

### With the `web` package

[examples/web/web_otel.sur](examples/web/web_otel.sur) is a middleware of about ten lines: it starts a server span from the
incoming `traceparent`, runs the rest of the chain, and finishes the span with the response's status and the route (known
only after routing, so it is rebuilt from `req.params`), and a route that answers `/metrics`. The `web` package is not
changed, and `otel` does not depend on it: `inst.begin(method, route, headers)` takes plain values, so the same lines serve
any other server. For `std.http` there is `otel.traced(inst, handler, route=)`.

### The environment

`OTEL_SERVICE_NAME`, `OTEL_RESOURCE_ATTRIBUTES`, `OTEL_TRACES_SAMPLER`, `OTEL_TRACES_SAMPLER_ARG`,
`OTEL_EXPORTER_OTLP_ENDPOINT` (and `…_TRACES_ENDPOINT`, `…_METRICS_ENDPOINT`, used as they are), `OTEL_EXPORTER_OTLP_HEADERS`,
`OTEL_EXPORTER_OTLP_TIMEOUT` (milliseconds), `OTEL_SDK_DISABLED`, `OTEL_TRACES_EXPORTER=none`, `OTEL_METRICS_EXPORTER=none`.
`otel.start` reads all of them; the lower-level calls read the ones that name what they build.

### Retries

An export that fails with 429, 502, 503, 504 or a network error is tried again after `initial` seconds (1), doubled up to `max` (30),
with a random spread of half to one and a half, or after the server's `Retry-After`; it gives up after `maxElapsed` (60) seconds or
at the deadline of the export. Any other status (400, 401, 404, and 500 too, as the OTLP specification says) is not retried.
Closing the exporter ends a wait at once.

### Not supported

- Logs export (OTLP logs): log correlation only. Exemplars, exponential histograms, delta temporality, views
  (renaming and dropping instruments, other bounds per instrument).
- OTLP over gRPC and the JSON encoding; only HTTP with protobuf. No persistent connections: each export is one request,
  so exporting to an `https` endpoint pays a TLS handshake each time (batches of 512 make it small).
- Baggage, other propagators than W3C Trace Context (B3, Jaeger), the `tracestate` consistent-probability sampling
  (`th` and `rv`), span flags in OTLP (the remote bit), and an implicit current span.
- Reading the partial-success part of an export response: a `200` is a success.
- Time has the resolution of `time.now()` (a `Double` of seconds since 1970): about 240 ns.

## Tests

```sh
suraes test        # 86 tests; the live ones pass without doing anything when no collector is set
OTEL_COLLECTOR_ADDR=127.0.0.1:4318 OTEL_COLLECTOR_OUT=/path/to/out suraes test
```

The unit tests check the protobuf encoding byte for byte against the reference implementation
([tests/data/golden.py](tests/data/golden.py) makes the expected bytes with `opentelemetry-proto`), the
`traceparent` and `tracestate` rules, the samplers, the batch processor (size-triggered and timed export, queue
bound, drops, `flush` and `shutdown` time, a stuck exporter), the instruments, the Prometheus text, the retries
against a scripted server, and the server helpers. `tests/live_test.sur` sends spans and metrics to a real
OpenTelemetry Collector and reads what its `file` exporter wrote (`traces.json` and `metrics.json` in
`OTEL_COLLECTOR_OUT`): attributes of every type, events, links, status, kinds, scope, resource, histogram buckets,
cumulative sums.

```yaml
# collector.yaml for otel/opentelemetry-collector-contrib
receivers: { otlp: { protocols: { http: { endpoint: 0.0.0.0:4318 } } } }
exporters: { file/traces: { path: /out/traces.json }, file/metrics: { path: /out/metrics.json } }
service: { pipelines: { traces: { receivers: [otlp], exporters: [file/traces] }, metrics: { receivers: [otlp], exporters: [file/metrics] } } }
```

## License

Apache 2.0.


# oauth

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/oauth-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="specs" src="https://img.shields.io/badge/RFC-6749%20%C2%B7%207636%20%C2%B7%208628%20%C2%B7%207009%20%C2%B7%207662-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**OAuth 2.0 and OpenID Connect for suraes, the client side: the authorization code flow with
PKCE, client credentials, refresh tokens, the device flow, revocation and introspection;
discovery, a key cache that follows key rotation, and ID token validation.** Pure suraes on
`std` and the [`jwt`](../jwt/) package: no OpenSSL, no C library. State, nonce and PKCE are on
by default, `alg: none` is not accepted anywhere, and every address must be `https`.

The package is called `oauth`, not `oidc`, because most of it is plain OAuth 2.0 (GitHub and
other providers without ID tokens work with explicit endpoints), and OpenID Connect is the
layer you get when you give it an `issuer`.

## Install

```sh
suraes add oauth                # or oauth@0.1.0
```

It needs suraes 0.6 and brings the `jwt` package with it (ID tokens are checked by
`jwt`'s verifier).

## Quick start: sign in with a provider

```suraes
import pkg.oauth
import pkg.web

fun main() -> Result[(), Error] {
    // reads https://idp.example/.well-known/openid-configuration, checks that it is that issuer's
    let client = oauth.connect("https://idp.example", "my-client-id", clientSecret="…",
        redirectUri="https://app.example/callback", scopes=["openid", "profile", "email"])?

    var app = web.App()
    app.get("/login") { req ->
        let login = client.authRequest()?          // state, nonce, PKCE verifier: new every time
        save(req, login)                           // on the server, tied to this browser
        ok(web.redirect(login.url))
    }
    app.get("/callback") { req ->
        let login = take(req)                      // the one saved for this browser, once
        // state, error, iss, code → tokens (with the verifier), the ID token checked
        let token = client.finishLogin(login, req.rawQuery)?
        let me = token.id ?? return err(req.fail(400, "no ID token"))
        ok(web.text("hello {me.string("name")} ({me.subject})"))
    }
    app.listen("127.0.0.1:8080")
}
```

[`examples/web_login`](examples/web_login/src/main.sur) is the whole thing with the `web` package:
the pending logins keyed by a cookie, a session cookie after the login (a new id, never one the
browser brought), a logout that is a `POST`. It runs by itself against the package's fake
provider when no issuer is set, and signs in. The other examples:
[`client_credentials.sur`](examples/client_credentials.sur) (a service calling an API, four
tasks, one token request), [`device_flow.sur`](examples/device_flow.sur) (a command-line tool
that shows a code) and [`refresh_and_userinfo.sur`](examples/refresh_and_userinfo.sur).

## What it does

| | | |
|---|---|---|
| Authorization code with PKCE | `client.authRequest(options)` → `AuthRequest{url, state, nonce, verifier}`; `client.callbackCode(req, query)`; `client.exchange(code, verifier=…, nonce=…)`; `client.finishLogin(req, query)` does both | RFC 6749 §4.1, RFC 7636, RFC 9207 |
| Client credentials | `client.clientCredentials(scopes=…, extra=[("audience", …)])` | RFC 6749 §4.4 |
| Refresh | `client.refresh(refreshToken)`; keeps the old refresh token when the server sends none | RFC 6749 §6 |
| A token that renews itself | `oauth.refreshing(client, token)` and `oauth.serviceAccount(client)` → `TokenSource`: `token()`, `headers()`, `request(method, url)` (renews once on a `401`) | one refresh in flight |
| Device flow | `client.deviceAuthorize()` → `DeviceAuth`; `client.pollDevice(auth)` (interval, `slow_down`, expiry) or `pollOnce` | RFC 8628 |
| Revocation, introspection | `client.revoke(token, hint=…)`, `client.introspect(token, hint=…)` → `Introspection` | RFC 7009, RFC 7662 |
| Client authentication | `AuthMethod.basic` (default with a secret), `.post`, `.privateKeyJwt` (with `clientKey`), `.none` (public client) | RFC 6749 §2.3, RFC 7523 |
| Discovery | `oauth.discover(issuer)` → `Provider` (endpoints, algorithms, advertised PKCE and auth methods); `oauth.connect(issuer, clientId, …)` does that and makes the client; `discover(issuer, oauthMetadata=true)` reads RFC 8414 | OIDC Discovery 1.0, RFC 8414 |
| ID tokens | `client.verifyIdToken(raw, nonce=…, accessToken=…, maxAge=…)` → `IdToken`; done for you by `exchange` and `finishLogin`, which put the result in `token.id` | OIDC Core §3.1.3.7 |
| Userinfo | `client.userInfo(accessToken, subject=idToken.subject)` | OIDC Core §5.3 |
| Logout | `client.logoutUrl(idTokenHint=…, postLogoutRedirect=…)` | RP-Initiated Logout |
| Resource server helpers | `oauth.bearerFromHeader(header)`, `oauth.challengeParam(wwwAuthenticate, "error")` | RFC 6750 |
| Plain OAuth 2.0 | fill `Endpoints(authorization=…, token=…)` yourself; `oauth.githubEndpoints()` is one | |
| Presets (data only) | `googleIssuer()`, `appleIssuer()`, `gitlabIssuer()`, `microsoftIssuer(tenant)`, `keycloakIssuer(base, realm)`, `oktaIssuer(domain)`, `auth0Issuer(domain)` | addresses, nothing else |

### The pieces

```suraes
var cfg = oauth.Config(clientId="…", clientSecret="…", redirectUri="https://app.example/cb",
    scopes=["openid", "email"], endpoints=oauth.Endpoints(issuer=…, authorization=…, token=…, jwks=…))
cfg.authMethod = some(oauth.AuthMethod.post)      // default: basic with a secret, none without
cfg.leeway = 60                                   // seconds of clock difference for ID tokens
cfg.idTokenAlgs = [jwt.Alg.rs256, jwt.Alg.es256]  // default: what the provider says it uses, else RS256
cfg.jwksTtl = 3600.0                              // keep the keys this long
cfg.jwksMinRefresh = 60.0                         // refetch for an unknown kid at most this often
let client = oauth.newClient(cfg)?                // checks the configuration; no network yet
```

- A `Token` has `accessToken`, `tokenType`, `refreshToken`, `idToken` (the raw text), `id` (the
  **checked** `IdToken`, or nil), `scopes`, `expiresAt` (0 when the server gave no `expires_in`),
  `extra` (the other members of the answer). `token.isExpired(leeway=10)`,
  `token.authorization()` (`Bearer …`), `token.headers()`, `token.redacted()`.
- An `AuthRequest` is `Json`: store it as text if you like. It holds the PKCE verifier and
  the nonce, so keep it on the server, not in a cookie the browser can read.
- A `form_post` callback is the same: pass the body of the POST to `finishLogin` instead of the
  query string.
- `AuthOptions` has `scopes`, `pkce`, `nonce`, `prompt`, `loginHint`, `maxAge`, `acrValues`,
  `idTokenHint` and `extra` (`access_type=offline`, `hd=…`); `extra` cannot replace `state`,
  `redirect_uri`, `nonce`, `scope`, `client_id`, `response_type` or the PKCE parameters.

## Errors

Every call that can fail returns `Result[…, OAuthError]`. `?` in a `main` that returns
`Result[(), Error]` passes it on.

| | |
|---|---|
| the server's, one case for each code | `invalidRequest`, `invalidClient`, `invalidGrant`, `unauthorizedClient`, `unsupportedGrantType`, `invalidScope`, `accessDenied`, `unsupportedResponseType`, `serverError`, `temporarilyUnavailable`, `authorizationPending`, `slowDown`, `expiredToken`, `invalidToken`, `insufficientScope`, `unsupportedTokenType`; any other code is `other(code, details)` (`login_required`, …). The details are a `ServerError`: HTTP status, `error_description`, `error_uri`, `WWW-Authenticate` |
| transport | `transport(message)`, `timeout(message)`, `badResponse(message)` (not JSON, no `access_token`, too large, a redirect) |
| the callback | `stateMismatch`, `badCallback`, `issuerMismatch` |
| validation | `invalidIdToken(jwt.JwtError)` (signature, `iss`, `aud`, `exp`, unknown `kid`, …), `idTokenClaim(message)` (`azp`, `at_hash`, `auth_time`, no `sub`), `nonceMismatch` |
| yours | `config(message)`, `discovery(message)`, `noRefreshToken` |

`e.kind()` names the case (`"invalidGrant"`), `e.code()` is the RFC code (`"invalid_grant"`),
`e.details()` the server's details, `e.isRetryable()` (transport, timeout, `server_error`,
`temporarily_unavailable`, `slow_down`), `e.needsNewLogin()` (`invalid_grant`, `invalid_client`:
send the user through the login again), `e.message()` (starts with `oauth:`, never holds a
token, a code or a secret).

## Security

What the package checks, so you do not have to remember to:

- **`state`**: 32 random bytes, a new one for every request, compared in constant time; a callback
  without one, with two, or with another is refused before anything is sent to the server.
  The login can be finished once only if you take the `AuthRequest` out of your store when you
  use it (the example does).
- **`nonce`** (OpenID Connect): 32 random bytes, must be in the ID token and equal; when a nonce was
  sent, a token answer without an ID token is refused.
- **PKCE** `S256` on by default, a 256-bit verifier that is sent only to the token endpoint.
- **ID tokens**: the algorithm must be one the client lists (asymmetric only: `none`, `HS*` and
  anything a discovery document adds are never accepted; the `jwt` verifier binds each key to its
  own algorithm family, so a public key cannot be passed off as an HMAC secret), `iss` exactly the
  issuer, `aud` contains the client id, `azp` is the client when present and required when there are
  several audiences, `exp`/`nbf`/`iat` with a leeway, `iat`, `sub` and `exp` required, `at_hash`
  when the token has one, `auth_time` when you ask for `maxAge`.
- **Keys**: fetched from `jwks_uri` once, kept for the TTL, refetched when a token names a `kid`
  the copy does not have, but at most once per `jwksMinRefresh` (so invented `kid`s cost the
  server one request a minute, not one a token); tasks that find the copy stale together make
  one request; when the server is down the old copy is used. A key set over 1 MiB, or with no usable
  key, is refused.
- **Addresses**: every endpoint, the issuer, `jwks_uri` and the redirect URI must be `https`
  (`http` only for `localhost`, `127.0.0.0/8`, `::1`), without a user name; a redirect URI has no
  fragment and no `*`. Endpoints found by discovery are checked the same way, and the document's
  `issuer` must be exactly the string you asked for.
- **Redirect URI**: the one in `Config` is sent in both requests, byte for byte (servers
  compare exactly); `client.matchesRedirect(url)` checks an incoming callback URL against it.
- **No redirect is followed** by the package's own HTTP client. `std.http` follows them and
  forwards every header, the `Authorization` with the client secret included, to wherever the
  `Location` says, even to plain `http`. Here a `3xx` from a token endpoint is a `badResponse`.
- **Limits**: answers are read up to 1 MiB (`maxBody`), within a total timeout; header names and values
  with line breaks are refused.
- **Secrets are not logged**: the package prints nothing; error messages hold no token, code,
  verifier or secret, and not the body of an answer; `Token.redacted()` is the printable form.
  The client secret goes in the `Authorization` header (form-encoded first, RFC 6749 §2.3.1), not in
  the URL.
- **`iss` of the callback** (RFC 9207) is checked when present, and required when the server says it
  sends it (`oauth.connect` and `fromProvider` read that from the metadata).
- **Userinfo** with `subject=` refuses an answer about another user than the ID token's.

What it does not do for you:

- Put the `AuthRequest` where only this browser can finish it (a server-side table keyed by a
  random cookie, as the example does): that is what makes the `state` mean something.
- Cookies, CSRF on your own forms, XSS, session lifetime, storing refresh tokens safely.
- Choose which issuers are acceptable. Discovery fetches `issuer/.well-known/…`; do not pass it an
  address a user typed (server-side request forgery). For a multi-tenant app list the issuers you accept.
- The `common` and `organizations` endpoints of Microsoft: their ID tokens carry the issuer of the
  user's own tenant, which does not match the document. Name one tenant, or check `iss` yourself.
- `std.crypto` side channels: see the [`jwt`](../jwt/#security-notes) notes. Verification touches
  public data only.

## Benchmarks

ID token validation with the key set cached, tokens a second (one thread / four threads, best of
three 2-second rounds; Apple M5, macOS 26; higher is better). [bench/](bench/) has the programs.

<!-- bench:start -->

| Token | suraes `oauth` | go-oidc 3.14 (Go) | `openidconnect` 4.1 (Rust) |
|---|---:|---:|---:|
| RS256, 1 thread | **38,388** | 35,193 | 11,096 |
| RS256, 4 threads | **85,247** | 74,899 | 24,478 |
| ES256, 1 thread | 3,362 | **25,600** | 9,656 |
| ES256, 4 threads | 5,302 | **61,177** | 24,587 |

<!-- bench:end -->

Where suraes does not win: **ES256**, by a wide margin (8× behind go-oidc, 3× behind the Rust
crate). ID tokens that matter most in practice are RS256 (what most providers sign with), where
it is ahead; for ES256 the time is in `std.crypto.ec`'s signature verification (the `jwt`
package measures the same: ES256 verification 3,988 a second in its own table), and the ECDSA
code of Go has assembly for P-256. The validation around the signature costs about 2 µs of the
23 µs of an RS256 token. Other differences in what each does: go-oidc leaves the nonce to the
caller and openidconnect does not fetch or cache keys (here the key cache is part of the
number, and the key set was fetched once). The RS256 lead is `std.crypto.rsa.verifier`'s, not
anything in this package.

## Limits

- The server side (being an authorization server) is not here, only the fake one for tests.
- Not supported: the implicit and hybrid flows, the resource owner password grant (removed in OAuth
  2.1), JWE (encrypted ID tokens and userinfo), signed userinfo and introspection answers
  (`application/jwt`), `request` objects and PAR, DPoP and mTLS-bound tokens, dynamic client
  registration, back-channel and front-channel logout, ID tokens signed with the client secret
  (`HS*`), `EdDSA` and `ES512` (`jwt` does not have them).
- `private_key_jwt` signs with RS*, PS* and ES256/384; the assertion's `aud` is the token endpoint
  (`assertionAudience` changes it).
- The HTTP client is HTTP/1.1, one connection for each request (no keep-alive, no proxy from the
  environment). Token endpoints are called a few times an hour per user, so this does not show.
- A server that sends a `Content-Type` of `text/plain` with a JSON body is read as JSON; one that
  sends HTML with a `200` is a `badResponse`.

## Testing

`suraes test` runs 58 tests against a fake authorization server (`pkg.oauth.fakeprovider`: discovery,
JWKS, authorize, token, userinfo, revocation, introspection and the device flow on a local socket,
ID tokens signed with a key it makes, checking PKCE, the redirect URI, the single use of a code and
the client's credentials). They cover every flow; every client authentication method; each error
code; the callback (forged, repeated, missing and doubled `state`, an error, a mixed-up `iss`);
every way an ID token can be wrong (`iss`, `aud`, `azp`, `exp`, `nbf`, `iat`, missing claims, nonce,
`at_hash`, `max_age`, a bad signature, `alg: none`, an HS256 token, a flipped signature
character, garbage); keys fetched once, a rotation followed with one new fetch, ten invented `kid`s
costing no fetch, eight tasks sharing one key fetch, twelve sharing one refresh; the HTTP client against
malformed, oversized and chunked answers and a redirect; and the checks on addresses.

`tests/live_test.sur` runs 4 more against a real server when `OAUTH_LIVE_ISSUER` names one, and
does nothing without it:

```sh
docker run -d --name suraes-oauth-mock -p 127.0.0.1:18480:8080 \
    -e JSON_CONFIG='{"interactiveLogin":false}' ghcr.io/navikt/mock-oauth2-server:2.1.10
OAUTH_LIVE_ISSUER=http://localhost:18480/default suraes test tests/live_test.sur
```

The fake server is public so a program that logs in with this package can test itself without
a network: `import pkg.oauth.fakeprovider`, `fakeprovider.withFake({ f -> … })`, `f.setSpec(IdSpec(…))`
to make its next ID tokens wrong in one way, `f.setBehavior(Behavior(…))`. It checks what a
real server checks and listens on 127.0.0.1 only.

## License

Apache 2.0, like suraes.


<h3 align="center">clickhouse — a ClickHouse client in pure suraes</h3>

<p align="center">
  The native TCP protocol: columnar blocks in and out, LZ4, query parameters, a pool for tasks, TLS.<br>
  On <code>std.net</code> and <code>std.tls</code>: no C library, no HTTP.
</p>

## Install

```sh
suraes add clickhouse               # or clickhouse@0.1.0
```

Needs suraes 0.6. Checked on ClickHouse 26.12.

## Quick start

```suraes
import pkg.clickhouse
import pkg.clickhouse.{Options, Block, Column}

fun main() -> Result[(), Error] {
    let db = clickhouse.connect(Options(addr="127.0.0.1:9000", password="secret"))?
    db.exec("CREATE TABLE IF NOT EXISTS hits (id UInt64, url String) ENGINE = MergeTree ORDER BY id")?
    db.insert("hits", Block.of([
        Column.ofInts("id", [1, 2]),
        Column.ofStrings("url", ["/", "/about"]),
    ]))?
    let b = db.query("SELECT id, url FROM hits WHERE id > \{min:UInt64\}", params=["min": "0"])?
    for i in 0..<b.rows {
        print("{b.columns[0].intAt(i)} {b.columns[1].stringAt(i)}")
    }
    db.close()
    ok(())
}
```

More in [examples/](examples/): [query.sur](examples/query.sur) (types, parameters),
[stream.sur](examples/stream.sur) (a million rows in and out, LZ4), [pool.sur](examples/pool.sur)
(tasks sharing connections).

## What it does

| | |
|---|---|
| Protocol | the native protocol of `clickhouse-client` (revision 54460; port 9000, or 9440 with TLS); settings per query or per connection; server-side parameters (`\{name:Type\}`, sent apart from the SQL); progress and profile counts in `Conn.summary`; server logs and profile events read and dropped; cancel |
| Results | `query` gathers the blocks; `stream` hands each block over as it arrives, and cancels the query when the callback returns an error |
| Columns | one flat list per column, as ClickHouse sends them: numbers in one `[Int]` or `[Double]` (copied in one piece), strings in one byte buffer with their ends; `intAt`, `doubleAt`, `stringAt`, `bytesOf`, `arrayAt`, `isNull`; `value(i)` gives any type as a `Value`, `text(i)` as the server's `toString` would |
| Types | `Int8`…`Int256`, `UInt8`…`UInt256`, `Float32/64`, `Bool`, `Decimal(P, S)` (up to 256 bits), `String`, `FixedString`, `UUID`, `IPv4`, `IPv6`, `Date`, `Date32`, `DateTime`, `DateTime64` with time zones, `Enum8/16`, `Nullable`, `LowCardinality`, `Array`, `Map`, `Tuple` (named or not, nested to any depth), `Nothing`, `SimpleAggregateFunction` |
| Inserts | `insert` (a block), `insertStream` (blocks from a function, one `INSERT`); columns matched by name and converted to the table's types: `ofInts` into any integer, date or decimal column, `ofStrings` into strings, enums, UUIDs, IP addresses, decimals and wide integers |
| Compression | LZ4 with ClickHouse's CityHash128 checksum on every frame (`Options(compress=true)`), in suraes |
| Pool | `connect` gives a `Client` that tasks share: a free connection per call, up to `size`; a broken or old one is replaced; `with` runs several calls on one connection |
| Security | TLS through `std.tls` (the system's roots, a PEM file, or no check), password login |

**Not done** (errors, named, or absent; never faked): the `JSON`, `Variant`, `Dynamic` and
`Object` types and sparse columns (reading one is an error and closes the connection, as the
rest of the answer is still on it; a pool opens another); ZSTD; global LowCardinality
dictionaries; external tables; the totals and extremes of `WITH TOTALS` (read and dropped);
the HTTP interface.

**Known issue in suraes 0.6.0.** A `stream` callback that binds columns of the block
(`let tags = b.columns[4]`) and then indexes into them can keep every block alive until the
query ends. Do the work in a function of your own and call it from the callback, as
[stream.sur](examples/stream.sur) does. The compiler bug is reported.

## Errors

Every call that can fail returns `Result[_, clickhouse.ChError]`, an enum you can match:

```
when e {
    .server(code, name, message) -> print("the server said {name} ({code}): {message}")
    .timeout(_) -> print("too slow")
    .connect(_) -> print("cannot reach the server")
    else -> print(e.message())
}
```

The cases are `.connect`, `.io`, `.protocol`, `.server(code, name, message)`, `.timeout`,
`.closed`, `.unsupported` and `.invalid` (all but `.server` carry a text). `e.code()` is the
server's code (`60` UNKNOWN_TABLE, `62` SYNTAX_ERROR, `516` AUTHENTICATION_FAILED, …) or 0;
`e.isFatal()` says whether the connection may be gone, and `Conn.isBroken()` says for sure. A
server exception leaves the connection usable.

## Benchmarks

Ten workloads, the same in suraes, **ch-go** 0.76.0 (Go, the columnar client under clickhouse-go
v2) and **klickhouse** 0.17.0 (Rust, native protocol), against one ClickHouse 26.12 server in
Docker on the same machine (macOS, Apple M5, 10 cores). Median of 5 runs, each in a process of its
own; [bench/](bench/) has the programs, the settings and the raw results. klickhouse always
compresses and has no ping, so it runs only some of them.

| Workload (seconds, lower is better) | suraes | ch-go | klickhouse |
|---|---:|---:|---:|
| ping round trips (20,000) | **3.699** | 4.123 |  |
| `SELECT 1` round trips (10,000) | 5.247 | 5.673 | **4.954** |
| scan 10M `UInt64` | **0.344** | 0.397 |  |
| scan 10M `UInt64`, LZ4 | 0.212 | **0.197** | 0.215 |
| scan 1M rows of 5 mixed columns | 0.187 | **0.184** |  |
| scan 1M mixed rows, LZ4 | **0.099** | 0.132 | 0.256 |
| insert 10M `UInt64` (10 blocks) | 0.351 | **0.335** |  |
| insert 10M `UInt64`, LZ4 | 0.307 | **0.242** | 0.296 |
| insert 1M mixed rows (10 blocks) | 0.199 | **0.193** |  |
| insert 1M mixed rows, LZ4 | 0.145 | **0.115** | 0.232 |

| Peak memory, MB (lower is better) | suraes | ch-go | klickhouse |
|---|---:|---:|---:|
| ping round trips (20,000) | **2.4** | 13.0 |  |
| `SELECT 1` round trips (10,000) | **2.7** | 19.8 | 4.0 |
| scan 10M `UInt64` | **4.0** | 13.7 |  |
| scan 10M `UInt64`, LZ4 | **4.1** | 14.8 | 8.1 |
| scan 1M rows of 5 mixed columns | **7.7** | 20.8 |  |
| scan 1M mixed rows, LZ4 | **9.5** | 23.1 | 44.3 |
| insert 10M `UInt64` (10 blocks) | 170.6 | **90.9** |  |
| insert 10M `UInt64`, LZ4 | 202.3 | **106.7** | 542.4 |
| insert 1M mixed rows (10 blocks) | **131.6** | 183.9 |  |
| insert 1M mixed rows, LZ4 | **156.3** | 197.0 | 396.7 |

| CPU seconds, user + system (lower is better) | suraes | ch-go | klickhouse |
|---|---:|---:|---:|
| ping round trips (20,000) | **0.14** | 0.47 |  |
| `SELECT 1` round trips (10,000) | **0.43** | 1.37 | 0.85 |
| scan 10M `UInt64` | **0.05** | 0.09 |  |
| scan 10M `UInt64`, LZ4 | 0.11 | **0.10** | 0.20 |
| scan 1M rows of 5 mixed columns | **0.06** | 0.11 |  |
| scan 1M mixed rows, LZ4 | **0.07** | 0.12 | 0.35 |
| insert 10M `UInt64` (10 blocks) | 0.04 | **0.03** |  |
| insert 10M `UInt64`, LZ4 | 0.25 | **0.21** | 0.31 |
| insert 1M mixed rows (10 blocks) | **0.13** | 0.19 |  |
| insert 1M mixed rows, LZ4 | **0.22** | 0.24 | 0.34 |

suraes is ahead on round trips (ping, and `SELECT 1` against ch-go), on uncompressed `UInt64`
scans and on mixed LZ4 scans; it uses the least memory on every scan (30 to 40% of ch-go's)
and the least CPU on three of the four. **klickhouse is faster at `SELECT 1`** (by 6%). **ch-go is faster at
inserting**: 3 to 5% faster uncompressed, 26 to 27% faster with LZ4, and suraes holds
about twice ch-go's memory when inserting 10M `UInt64`. ch-go is also 8% faster at the LZ4
`UInt64` scan. The machine was shared with other work during the runs; the spread between
rounds is in [bench/results.json](bench/results.json). Workloads with 16 tasks on a pool were
too noisy to report this time.

## Tests

`suraes test` runs the offline tests (CityHash128 and LZ4 against reference vectors, types,
the reader and every column type through a socket). The live tests need a server:
`CLICKHOUSE_ADDR=127.0.0.1:19000 CLICKHOUSE_PASSWORD=… suraes test`; without `CLICKHOUSE_ADDR`
they pass by doing nothing. They insert 29 column types and compare them with the server's own
`toString`. The TLS test also needs `CLICKHOUSE_TLS_ADDR` (the server's port 9440) and
`CLICKHOUSE_TLS_CA` (a PEM file of the certificate it trusts); see the header of
[tests/live_test.sur](tests/live_test.sur).


# jobs

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/jobs-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-PostgreSQL-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Background jobs in PostgreSQL.** Your program inserts a job (an email to send, a report to
build) and returns at once. A runner, in the same process or another, works it: with
retries and backoff, delays and priorities, unique jobs, periodic jobs, and a job inserted
inside your own transaction that exists only if that transaction commits. There is no
broker to run: the queue is a table in the database you already have, on the
[`postgres`](../postgres/) package.

## Benchmarks

The same workloads in suraes, in [River](https://riverqueue.com) 0.51 (Go, pgx) and in
[apalis-postgres](https://github.com/geofmureithi/apalis) 1.3 (Rust, sqlx, tokio), against one
PostgreSQL 18 in Docker on the same machine (Apple M5, macOS, loopback, best of 3 runs, each
client in a process of its own). Each client runs its library's recommended settings with
100 workers. [bench/](bench/) has the programs and how to run them;
[bench/RESULTS.md](bench/RESULTS.md) has every table.

| Workload | suraes jobs | River (Go) | apalis-postgres (Rust) |
|---|---:|---:|---:|
| insert one job at a time (jobs/s) | **3,863** | 1,283 | 1,116 |
| insert one job at a time from 16 tasks (jobs/s) | **15,736** | 7,325 | 3,530 |
| insert 100,000 jobs in batches of 1,000 (jobs/s) | **188,178** | 114,062 | 98,710 |
| work 50,000 waiting jobs, 100 at a time (jobs/s) | **49,699** | 42,083 | 6,771 |
| 4 tasks insert 40,000 jobs while 100 workers work them (jobs/s) | **4,964** | 2,967 | 2,132 |
| insert to start on an idle runner, p50 (µs, lower is better) | **694** | 2,188 | 2,832 |
| insert to start on an idle runner, p99 (µs, lower is better) | **2,335** | 28,416 | 7,306 |
| client CPU per job, work (µs, lower is better) | **7.8** | 21.6 | 17.4 |
| peak memory, work (MB) | 22 | 39 | **11** |

Where it is behind: apalis-postgres uses half the memory, 10–11 MB against 22–24 MB while
working jobs, and 10 MB against 38 MB when 16 tasks insert at once (River: 25 MB). For bulk
inserts apalis spends 0.5 µs of client CPU per job against 1.1 µs here, though it inserts
half as many jobs per second. suraes is ahead on every throughput and latency row, and in
client CPU on every other workload.

Why: one statement writes a finished batch and takes the next, where River and apalis
complete and fetch in separate statements. And a process announces new jobs (`pg_notify`)
from one insert at a time, since Postgres makes transactions that notify commit one after
another; the inserts that overlap it get one announcement after them. River instead limits
how often it notifies and polls in between, which is where its p99 comes from.

## Install

```sh
suraes add jobs                    # or jobs@0.1.0
```

jobs 0.1 needs suraes 0.6 and PostgreSQL 12 or newer.

## Quick start

```suraes
import pkg.jobs
import pkg.jobs.workers.{Workers}

@derive(Json)
struct Welcome {
    email: String
}

fun main() -> Result[(), Error] {
    let q = jobs.connect("postgres://app:secret@127.0.0.1:5432/app")?
    q.migrate()?                                       // makes the table, once

    // anywhere in your program
    let _ = q.insertValue("email.welcome", Welcome(email="ana@example.com"))?

    // the worker process
    var w = Workers()
    w.addTyped[Welcome]("email.welcome", { args, job ->
        sendWelcome(args.email)?                       // err(...) runs it again later
        ok(())
    })
    let r = jobs.start(q, w, queues=["default": 20])?  // 20 jobs at once
    // ... until the program should end
    let _ = r.stop()                                   // lets running jobs finish
    ok(())
}
```

[examples/](examples/) has a worker process, every kind of insert, the outbox pattern,
periodic jobs, looking after the queue, and testing with `runAvailable`.

## What it does

| | |
|---|---|
| Connect | `jobs.connect(url, poolSize=)`; `jobs.withPool(pool)` to share a `postgres.Pool`; `q.migrate()`, or `schema.schemaSql()` for your own migrations; `q.db()` the pool; `q.close()` |
| Insert | `q.insert(kind, argsJson, opts)`, `q.insertValue(kind, value, opts)`, `q.insertMany([NewJob])`, and `q.insertTx(c, …)` / `q.insertManyTx(c, …)` inside your transaction → `Inserted` (`id`, `duplicate`) |
| Options | `InsertOpts(queue=, priority=, maxAttempts=, delay=, at=, uniqueKey=, tags=, meta=)` |
| Work | `Workers`: `add(kind, { job -> … })`, `addTyped[A](kind, { args, job -> … })`, `addOutcome(kind, …)` → `Outcome.done` / `.snooze(seconds)` / `.cancel(why)` / `.discard(why)`; `jobs.start(q, workers, queues=, opts=, periodic=)` → `Runner` (`stop`, `waitIdle`, `count`, `busy`, `error`); `runAvailable(q, workers, queue=)` |
| A job | `Job`: `id`, `kind`, `queue`, `args`, `argsAs[T]()`, `attempt`, `maxAttempts`, `lastAttempt()`, `priority`, `createdAt` |
| Periodic | `Periodic(name=, kind=, args=, every=, cron=, opts=, runOnStart=)`; cron in UTC: `0 3 * * *`, `*/15 9-17 * * 1-5`, `@daily` |
| Look after | `q.get(id)`, `q.list(state=, queue=, kind=, limit=, beforeId=)`, `q.counts()`, `q.cancel(id)`, `q.retry(id)`, `q.delete(id)` |
| Runner options | `Options(pollInterval=, listen=, rescueAfter=, keepCompleted=, keepFailed=, maintenanceInterval=, maintenance=, name=)` |
| Errors | `JobsError`: `.db(PgError)`, `.invalid(String)` |

## Guides

### How a job runs

A job is a row of `suraes_jobs` and moves through these states:

```
available ──► running ──► completed
    ▲            │  └───► retryable ──► running again
    └── snooze ──┘  └───► discarded (out of attempts) / cancelled
```

A job is due when its `scheduled_at` has come. Each queue of a runner has a producer task
with a connection of its own. The producer takes as many due jobs as its queue has idle
workers (`FOR UPDATE SKIP LOCKED`, so two runners never take the same job) and hands them to
worker tasks. It writes what became of the finished jobs in the same statement that takes
the next ones: a busy queue costs one round trip per batch, and batches grow with the load
by themselves.

An idle runner hears of a new job through LISTEN/NOTIFY and starts it within a round trip.
It also looks every `pollInterval` (1 s), which is how scheduled jobs and retries are found.
Postgres commits one transaction that notifies at a time, so within a process one insert at
a time announces. The inserts that overlap it leave the announcement to it, and it sends one
more after they have committed.

### Failures, retries, outcomes

`err(e)` fails the attempt. The job runs again after attempt⁴ seconds, give or take 10% (1 s,
16 s, 81 s, …), until `maxAttempts` (25) is used up; then it is `discarded`. A panic in the
worker fails the attempt the same way, and so does a kind with no worker (a newer deployment
may have it). Each error is added to the job's `errors` with its time and attempt.

A worker added with `addOutcome` can also return `Outcome.snooze(seconds)` (run again later;
the attempt does not count), `.cancel(why)` or `.discard(why)`. `addTyped` discards a job
whose arguments do not fit the type, since running it again would not help.

### Inside your transaction

```suraes
q.db().transaction { c ->
    let order = (c.queryRow("INSERT INTO orders (total) VALUES ($1) RETURNING id", [Value.int(total)])?).intAt(0)?
    let _ = q.insertTx(c, "email.receipt", "{{\"order\": {order}}}").mapErr { e -> PgError.decode(e.message()) }?
    ok(order)
}?
```

The job is in the table if and only if the transaction commits, so no receipt goes out for
an order that was rolled back, and no order is left without its receipt. Runners hear of the
job at the commit.

### Unique jobs

With `uniqueKey`, a second insert of the same key, made while the first job waits, runs or
waits for a retry, does not insert anything: it returns the first job's id with
`duplicate=true`. Once that job has finished, the key is free again. To have at most one
job per period, put the period in the key: `uniqueKey="report:{day}"`.

### Periodic jobs

Pass `periodic=[Periodic(…)]` to `start`. The runner that holds the upkeep lock inserts each
periodic job when its time comes (its next time is kept in `suraes_jobs_periodic`), so it is
inserted once per time however many runners there are. Cron schedules have five fields and
are in UTC.

### Upkeep

One runner at a time (a `pg_try_advisory_xact_lock`) does the upkeep. A job still `running`
after `rescueAfter` (an hour), because its runner died or it hangs, is put back as retryable.
Completed jobs are deleted after `keepCompleted` (a day; 0 deletes them as they complete) and
cancelled and discarded ones after `keepFailed` (a week). Periodic jobs are inserted here
too.

### Connections

Each queue's producer borrows a connection of the pool for each round (one statement
finishes a batch and takes the next) and gives it back while the queue waits; the upkeep
borrows one now and then. The listener keeps a connection of its own, outside the pool,
opened with the pool's settings (`pool.connect()`), since a LISTEN stays with its connection.
Size the pool (`poolSize`, 20 by default) for one connection per busy queue plus your own
inserts.

### Testing

`runAvailable(q, workers, queue=)` works the due jobs of a queue in the calling task, one
after another, and returns how many it ran. It needs no runner, so a test can insert, run,
then look at the result.

## Tests

`suraes test` runs the cron tests on their own. With `PG_URL` set
(`postgres://user:pass@host:5432/db`) it also runs the queue tests against that server; they
drop and remake the tables.


# cache

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/cache-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-nothing-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**An in-memory cache with a size limit, shared by tasks.** Keep the results of slow
work (a query, an HTTP call, a rendered page) and get them back in nanoseconds. When the
cache is full, the entry least likely to be read again goes: the policy is
[quick_cache](https://github.com/arthurprs/quick-cache)'s CLOCK-Pro variant, which keeps
entries read again over ones read once, so a scan of new keys does not push out the ones in
use. Entries can expire after a time.

```sh
suraes add cache                # or cache@0.1.0
```

## Quick start

```suraes
import pkg.cache

fun main() {
    let squares = cache.create[Int, Int](capacity=10_000)
    squares.set(3, 9)
    print(squares.get(3))                          // some(9)
    print(squares.get(4))                          // nil
    let n = squares.getOrSet(12) { 12 * 12 }       // computed once, then kept
    print(n)                                       // 144
}
```

A `Cache` is a class: pass it to tasks and every one of them can read and write it at once.

## What it does

| | |
|---|---|
| `cache.create[K, V](capacity=, ttl=, stats=, shards=)` | a cache of at most about `capacity` entries |
| `get(key) -> V?` | the value, counting the read (it keeps the entry in the cache) |
| `peek(key) -> V?`, `contains(key)` | the same without counting a read |
| `set(key, value)` | adds or replaces; when the shard is full, another entry is evicted |
| `getOrSet(key) { … }` | the value, computed and added on a miss |
| `remove(key) -> V?`, `clear()` | takes entries out |
| `count()`, `capacity()` | how many entries there are, and the most there can be |
| `stats()` | evictions; hits, misses and `hitRatio()` with `stats=true` |

## Benchmarks

The same workloads with [otter](https://github.com/maypok86/otter) v2.4.0 (Go, Caffeine's
W-TinyLFU with lock-free reads), [quick_cache](https://github.com/arthurprs/quick-cache)
0.6.24 (Rust, the policy this package copies) and [moka](https://github.com/moka-rs/moka)
0.12.16 (Rust, sync), each with its defaults and a size limit, `Int` keys and values, Zipf
(s = 0.99) keys, on one machine (Apple M5, macOS, best of 3 runs, each in a process of its
own; 8 tasks are 8 threads in Go and Rust). [bench/](bench/) has the programs and how to run
them; [bench/RESULTS.md](bench/RESULTS.md) has every table.

| Workload | suraes | otter (Go) | quick_cache (Rust) | moka (Rust) |
|---|---:|---:|---:|---:|
| read, 1 task (M ops/s) | 64.2 | 54.0 | **174.0** | 15.0 |
| read, 8 tasks (M ops/s) | 72.1 | **201.3** | 64.5 | 6.4 |
| 75% read, 25% write, 8 tasks (M ops/s) | 55.3 | **62.4** | 51.8 | 6.2 |
| write with eviction, 1 task (M ops/s) | 27.9 | 8.2 | **63.8** | 3.2 |
| hit ratio, 10,000 entries (%) | **64.92** | 63.58 | 64.89 | 63.95 |
| hit ratio, 100,000 entries (%) | 79.01 | 78.11 | **79.04** | 78.83 |
| CPU per operation, 8 tasks with writes (ns) | **63.8** | 118.0 | 135.2 | 1,234.0 |
| peak memory, 1,000,000 entries (MB) | 82 | 136 | **62** | 246 |

Where it is behind: quick_cache is 2.7 times as fast in one task (5.5 ns a read against 16)
and 2.3 times as fast at writes, and it needs less memory (62 MB against 82 for a million
entries). Each operation here takes a shard's `Mutex` and calls a method of the shard, which
costs more than its read lock and inlined table. otter reads 2.8 times as fast from 8 tasks
(201 M a second against 72) and is 11% ahead with writes. Its reads take no lock, so tasks
that read the same hot keys never wait for each other, while here they wait for that key's
shard. suraes is ahead of otter in one task, on every write and replay row, and in memory.
It is ahead of quick_cache from 8 tasks, and of moka on every row. Its hit ratio is level
with quick_cache's (0.03 points either way) and above otter's and moka's.

## Guides

### Keys

`Int`, `String`, `Char` and `Bool` are keys already. Another type is a key when it implements
`cache.Key`: `==` (structs have it) and a `hash()` that is equal for equal keys. Combine the
hashes of a struct's fields with `cache.mix`:

```suraes
struct Tile: cache.Key {
    zoom: Int
    x: Int
    y: Int
    fun hash() -> Int = cache.mix(cache.mix(zoom.hash(), x.hash()), y.hash())
}

let tiles = cache.create[Tile, [UInt8]](capacity=1000)
```

### Capacity and shards

The keys are split over shards by their hash, each with its own lock, so tasks that use
different keys seldom wait for each other. A cache has 64 shards, fewer when it is small (each
holds at least 32 entries), and the capacity is rounded up to a multiple of their number:
`capacity()` says what it became. Each shard evicts on its own when it is full, so the cache
may evict while it holds slightly less than its capacity. `shards=` sets the number (a power
of two).

### Which entries stay

A new key enters the cold ring. A read only marks an entry (up to twice), which costs no
reordering. When a shard is full, its clock hand goes round the cold ring: an entry read since
the hand last passed is promoted to the hot ring, one that was not is evicted, and its hash is
kept as a ghost. A key set again while its ghost is still there goes straight to hot. The hot
ring holds most of the entries (97%), and its hand evicts what has not been read for a full
turn. This is quick_cache's policy; on a Zipf workload it keeps as many hits as theirs, and a
few more than Caffeine's W-TinyLFU in otter and moka (see the benchmarks).

### Expiry

`ttl=` gives every entry that many seconds after it was set (a set again starts them again).
An expired entry is never returned. It is removed when it is read, or when the clock hand
reaches it, so until then it takes room and `count()` includes it. With a TTL, each operation
reads the clock once.

### Missing values

`getOrSet` computes a missing value without holding a lock, so slow work does not block the
other keys of its shard. Two tasks that miss the same key at once may then both compute it;
the value set last stays. When computing twice is not acceptable, use a `Mutex` around that
work.

### Statistics

`stats()` always counts evictions. Counting hits and misses means a write to the shard on
every read, which slows down tasks that read the same keys at once, so it is off unless the
cache is made with `stats=true`.

## Tests

`suraes test` runs the cache tests; they need nothing else.


# templates

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/templates-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-nothing-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**HTML templates compiled to suraes functions.** Write pages as HTML files with
`{{ expression }}` and `{% if %}`, `{% for %}`, `{% include %}` and `{% call %}` tags, where
the expressions are suraes. One step turns every template into a function of a module of
your program, so the compiler checks the templates along with your code (a field that does
not exist is a compile error, not a blank in the page), and a render only writes bytes: no
parsing, no lookups by name. Text is escaped for HTML unless you say it is safe. The design
is that of [askama](https://github.com/askama-rs/askama) and
[sailfish](https://github.com/rust-sailfish/sailfish) in Rust and
[templ](https://github.com/a-h/templ) in Go.

```sh
suraes add templates                # or templates@0.1.0
```

## Quick start

A template, `templates/hello.html`:

```html
{% params name: String, items: [String] %}
<h1>Hello {{ name }}</h1>
<ul>
{% for x in items %}
  <li>{{ x }}</li>
{% endfor %}
</ul>
```

A tool that turns the templates into code, `tools/views.sur` (it is
[examples/generate.sur](examples/generate.sur)):

```suraes
import pkg.templates

fun main() {
    templates.generate().unwrap()     // templates/ → src/views.sur
}
```

Run `suraes run tools/views.sur` once, and again after a template changes. Then use the
templates in the program:

```suraes
import views

fun main() {
    print(views.hello("Ada", ["tea", "<cake>"]))
}
```

```html
<h1>Hello Ada</h1>
<ul>
  <li>tea</li>
  <li>&lt;cake&gt;</li>
</ul>
```

## What it does

| | |
|---|---|
| `templates.generate(dir=, out=, runtime=)` | every template in `dir` (default `templates`) to one module, `out` (default `src/views.sur`); returns how many, or the file and line of a mistake |
| `views.page(…) -> String` | renders `page.html` with its parameters |
| `views.pageTo(&out, …)` | renders it into a `[UInt8]` buffer: several templates into one response, or a buffer used again |
| `templates.compileTemplate(name, source)` | the code of one template, as a string |
| `templates.escape(s)` | `s` escaped for HTML text or an attribute value |
| `templates.safe(s) -> Html` | markup written as it is |
| `Render` | the protocol of what `{{ … }}` writes: implement it for a type of your own |

## Benchmarks

The same three pages with [templ](https://github.com/a-h/templ) v0.3.1118 and html/template
(Go 1.27), and [askama](https://github.com/askama-rs/askama) 0.14.0 and
[sailfish](https://github.com/rust-sailfish/sailfish) 0.9.1 (Rust), on one machine (Apple
M5, macOS, best of 5 runs, each in a process of its own, one thread). A render ends with the
page as a string, and every engine made the same bytes (apart from how each one escapes
quotes). [bench/](bench/) has the programs and how to run them;
[bench/RESULTS.md](bench/RESULTS.md) has every table.

| Time per render (lower is better) | suraes | templ (Go) | html/template (Go) | askama (Rust) | sailfish (Rust) |
|---|---:|---:|---:|---:|---:|
| bigtable: 100 × 100 numbers, 130 KB | 94.8 µs | 520.7 µs | 2,583 µs | 31.8 µs | **13.9 µs** |
| teams: a small page, 239 B | 174 ns | 981 ns | 3,421 ns | 83 ns | **43 ns** |
| escape: 100 items full of `&<>"'`, 10 KB | 11.8 µs | 15.8 µs | 70.7 µs | 4.2 µs | **3.6 µs** |
| peak memory (MB) | 2.0 | 18.7 | 22.6 | 2.1 | **1.8** |
| binary size (MB) | **0.2** | 8.8 | 8.8 | 0.4 | 0.4 |

Where it is behind: both Rust engines. sailfish renders the big table 6.8 times as fast,
the small page 4 times, and escapes 3.3 times as fast; askama is 2–3 times as fast on each.
This package already copies their design (code generated ahead of time, escaping eight bytes
at a time, numbers written two digits at a time, a buffer that starts at the size of the
last render), so the difference is in the machine code. Every addition in the inner loops
is checked for overflow, the small helpers are calls instead of inlined code, and copying a
few bytes of markup goes through a general copy loop. Those are compiler matters, and they
are being worked on there. suraes is ahead of both Go engines on every page: 5.5 times as
fast as templ on the table and the small page and a third faster at escaping, and 6 to 27
times as fast as html/template, with a tenth of their memory.

## Guides

### Syntax

| | |
|---|---|
| `{{ expr }}` | the value of a suraes expression, escaped: strings and characters escaped, numbers and booleans as they are, an `Html` unescaped, any `Render` |
| `{{ expr \| safe }}` | a string written without escaping |
| `{% params a: T, b: U = x %}` | the parameters of the template's function, with defaults; first in the file, once |
| `{% import module.{Name} %}` | an import for the generated module (the types of the parameters) |
| `{% if c %}`, `{% elif c %}`, `{% else %}`, `{% endif %}` | a condition |
| `{% for x in list %}`, `{% else %}`, `{% endfor %}` | a loop; the `else` part is written when the list is empty. Any suraes `for` works: `for (i, x) in xs.enumerate()` |
| `{% let x = expr %}` | a value to use below |
| `{% include other(args) %}` | another template, written here |
| `{% call layout(args) %}…{% endcall %}` | another template that gets the part in between as `content` |
| `{% raw %}…{% endraw %}` | text written as it is, tags included |
| `{# … #}` | a comment, left out of the page |

A template's function is named after its path in `templates/`, in camel case:
`index.html` is `index`, `emails/welcome-back.html` is `emailsWelcomeBack`, and a name that
starts with a digit gets a `t` before it (`404.html` is `t404`).

### Generating

`templates.generate()` writes the module only when its text changed, so a build that
follows does not redo work for nothing. Run it after editing a template: the generated module
is a file of the program, checked in with it, so a fresh copy of the project builds without
the tool. The lines of the generated code end in comments naming their template and line,
so a compile error in an expression leads back to it. A test that runs `generate` to
another file and compares it with `src/views.sur` catches a template changed without
running the tool ([tests/render_test.sur](tests/render_test.sur) does this).

`runtime=` is how the generated module imports this package: `pkg.templates` in a project
that added it.

### Escaping

`{{ x }}` escapes `&`, `<`, `>`, `"` and `'` (as `&amp;`, `&lt;`, `&gt;`, `&#34;` and
`&#39;`), which makes text safe inside an element and inside a quoted attribute value. It
does not make text safe inside `<script>`, `<style>`, an unquoted attribute, or a URL that a
user chose (`href="{{ url }}"` can still be `javascript:`): check those values yourself.

An `Html` is written as it is: `templates.safe(s)` makes one, and a layout receives its
`content` as one. Use it only on markup your program made, never on text from a user.

A type is written by `{{ … }}` when it implements `Render`:

```suraes
import pkg.templates
import pkg.templates.{Render}

struct Money: Render {
    cents: Int

    fun renderTo(inout out: [UInt8]) {
        templates.put(&out, self.cents / 100)
        templates.putSafe(&out, ".")
        if self.cents % 100 < 10 {
            templates.putSafe(&out, "0")
        }
        templates.put(&out, self.cents % 100)
    }
}
```

`templates.put(&out, x)` writes `x` as `{{ x }}` does, escaped, and `templates.putSafe` as
`{{ x | safe }}` does.

### Layouts and parts

A layout is a template with a `content: templates.Html` parameter:

```html
{# templates/layout.html #}
{% params title: String, content: templates.Html %}
<!doctype html>
<html>
<head><title>{{ title }}</title></head>
<body>{{ content }}</body>
</html>
```

```html
{# templates/index.html #}
{% params user: User %}
{% import model.{User} %}
{% call layout(title="Home") %}
<h1>Welcome, {{ user.name }}</h1>
{% include userCard(user) %}
{% endcall %}
```

`include` writes another template into the same buffer; `call` renders its body first and
passes it as `content`.

### Whitespace

A line that holds only a block tag (`{% … %}`, and a comment) is left out of the page with
its line break, so templates can be indented freely. `{%-` and `{{-` remove the whitespace
before a tag (line breaks included), and `-%}` and `-}}` the whitespace after it.

### With the web package

```suraes
import pkg.web
import views

fun main() -> Result[(), Error] {
    var app = web.App()
    app.get("/hello/:name") { req -> ok(web.html(views.hello(req.param("name"), []))) }
    app.listen("127.0.0.1:8080")
}
```

### Errors

`generate` stops at the first mistake and returns its file, line and what is wrong: a tag
left open (`{% if %}` without `{% endif %}`), an `else` outside an `if` or `for`, an unknown
tag, `params` that is not the first tag. Mistakes inside expressions are found by the
compiler when the program builds, at the line of the generated module, whose comment names
the template line.

## Examples

- [examples/generate.sur](examples/generate.sur): the tool that turns templates into code.
- [examples/compile.sur](examples/compile.sur): the code of a template, and an error.
- [examples/render.sur](examples/render.sur): escaping, `Html`, and a `Render` type of your own.

## Tests

`suraes test` runs the tests; they need nothing else. The templates of the tests are in
[tests/templates/](tests/templates/).


# pgvector

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/pgvector-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-PostgreSQL%20%2B%20pgvector-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Vectors in PostgreSQL.** Keep embeddings next to the rows they describe and find the
nearest with [pgvector](https://github.com/pgvector/pgvector): `vector`, `halfvec`,
`sparsevec` and bit vectors, in pgvector's binary form both ways, on the
[`postgres`](../postgres/) package. HNSW and IVFFlat indexes, search tuning (`ef_search`,
iterative scans), bulk loading with binary COPY, and reciprocal rank fusion for hybrid
search (vectors and full-text together).

## Benchmarks

The same workloads with [pgvector-go](https://github.com/pgvector/pgvector-go) 0.4.1 on pgx
v5.13 (Go) and [pgvector-rust](https://github.com/pgvector/pgvector-rust) 0.4.2 on
tokio-postgres 0.7.19 (Rust), each in pgvector's binary form both ways, against one
PostgreSQL 18 with pgvector 1.0 in Docker on the same machine (Apple M5, macOS, loopback,
best of 3 runs, each client in a process of its own). [bench/](bench/) has the programs and
how to run them; [bench/RESULTS.md](bench/RESULTS.md) has every table, with latencies.

| Workload | suraes | Go | Rust |
|---|---:|---:|---:|
| insert a 1536-d vector, one at a time (rows/s) | 4,399 | **4,403** | 4,098 |
| insert a 1536-d vector from 16 tasks (rows/s) | 18,487 | 18,119 | **19,903** |
| COPY 50,000 rows of 768-d vectors (rows/s) | **91,624** | 90,016 | 80,782 |
| read 50,000 rows of 768-d vectors (rows/s) | **97,689** | 90,826 | 89,084 |
| nearest 10 of 100,000 (HNSW, cosine), one at a time (queries/s) | **1,360** | 1,327 | 1,314 |
| nearest 10 of 100,000 from 16 tasks (queries/s) | **7,544** | 7,368 | 6,789 |
| search p99, one at a time (µs, lower is better) | **1,008** | 1,037 | 1,045 |
| encode a 1536-d vector, no server (vectors/s) | 342,466 | **1,311,046** | 906,331 |
| decode a 1536-d vector, no server (vectors/s) | 339,859 | 361,801 | **1,699,813** |
| peak memory, read (MB) | **5** | 19 | 7 |

Where it is behind: the vector codecs. Encoding a 1536-dimension vector takes 2.9 µs here
against 0.8 µs in Go and 1.1 µs in Rust, and decoding 2.9 µs against 0.6 µs in Rust (Go's
is level): a loop of suraes is slower per number than theirs, even with the float
conversion done with integers. On the wire this is a few µs in a round trip of hundreds,
so it hardly shows, but 16 tasks inserting at once are 7% behind Rust (19,903 rows/s) with a
higher p99 (3.8 ms against 2.8), and Go is level on single inserts (0.1%). In client CPU,
Rust is lower on 16-task inserts and searches, and Go and Rust spend far less on single
inserts (28–38 µs against 206) and on the read (10–13 µs a row against 35): the `postgres`
package looks for a reply for up to 200 µs before it sleeps, which buys latency with CPU.
Rust needs 8 MB with 16 tasks against 27–30 MB here. suraes is ahead on COPY, the read and
every search row, and in memory for one connection.

## Install

```sh
suraes add pgvector                # or pgvector@0.1.0
```

pgvector 0.1 needs suraes 0.6 and PostgreSQL with the pgvector extension (0.7 or newer for
`halfvec`, `sparsevec` and bit indexes; 0.8 for iterative scans).

## Quick start

```suraes
import pkg.postgres
import pkg.pgvector
import pkg.pgvector.{Vector, Distance}

fun main() -> Result[(), Error] {
    let db = postgres.poolUrl("postgres://app:secret@127.0.0.1:5432/app")?
    db.with { c -> pgvector.createExtension(c) }?      // needs the right to create it
    pgvector.register(db)?                              // vectors in binary from now on

    db.batch("CREATE TABLE IF NOT EXISTS items (id bigserial PRIMARY KEY, embedding vector(3))")?
    db.execute("INSERT INTO items (embedding) VALUES ($1)", [Vector.of([1.0, 2.0, 3.0]).value()])?
    db.with { c -> pgvector.createIndex(c, "items", "embedding", Distance.l2) }?

    let q = Vector.of([1.0, 2.0, 2.5])
    let rows = db.with { c ->
        c.query("SELECT id, embedding FROM items ORDER BY embedding <-> $1 LIMIT 5", [q.value()])
    }?
    for i in 0..<rows.count {
        let v = pgvector.vectorAt(rows.row(i), 1)?
        print("{rows.row(i).intAt(0)?}: {v.toList()} at {v.l2Distance(q)}")
    }
    ok(())
}
```

More in [examples/](examples/): [search.sur](examples/search.sur) (an index and a search),
[hybrid.sur](examples/hybrid.sur) (vectors and full-text merged by rank fusion),
[load.sur](examples/load.sur) (100,000 vectors by COPY, then the index),
[quantize.sur](examples/quantize.sur) (bit vectors searched first, re-ranked by the full
vectors).

## What it does

| | |
|---|---|
| Types | `Vector` (`vector`), `HalfVector` (`halfvec`, 16-bit floats), `SparseVector` (`sparsevec`), `Bit` (`bit`, for binary quantization) |
| Parameters | `v.value()`: a `postgres.Value` in pgvector's binary form; `$1::vector` where the statement does not say the type |
| Results | `pgvector.vectorAt(row, k)`, `vector(row, "column")`, `optionalVectorAt`, `halfVectorAt`, `sparseVectorAt`, `bitAt`: binary or text, whichever came |
| Registering | `pgvector.register(pool)` / `registerClient(c)`: looks up the types' OIDs (`to_regtype`) and asks for their values in binary |
| COPY | `c.copyRows(table, columns) { w -> … pgvector.write(w, v) … }`: binary COPY after `register`, text before |
| Indexes | `createIndex(c, table, column, Distance.cosine, index=hnsw(m, efConstruction))` or `ivfflat(lists)`; `indexSql` for a migration file |
| Search | `Distance.l2 / cosine / innerProduct / l1 / hamming / jaccard` with `.operator()` (`<=>`, …) and `.ops(type)`; `tune(c, efSearch=, probes=, iterative=)` |
| Hybrid search | `fuse([vectorIds, keywordIds], k=60, limit=10)`: reciprocal rank fusion |
| On the client | `l2Distance`, `cosineDistance`, `innerProduct`, `l1Distance`, `norm`, `normalized`; `hammingDistance`, `jaccardDistance`; `Bit.quantize` |

## Guides

### Binary or text

pgvector's types belong to an extension, so their OIDs differ from one database to the
next. `pgvector.register(pool)` asks the database once (`to_regtype('vector')`, …) and
tells every connection of the pool, now and later, to ask for those types in binary: 4
bytes a number (2 for `halfvec`) rather than its digits, read without parsing, and the same
for COPY. A statement asks for its formats when it is prepared, so the first run of a
statement on a connection still gets text; this package reads both, and gives the same
numbers either way (each rounded to the 32-bit float the server keeps).

Without `register`, everything works in text: parameters still go in binary (the server
reads them by the type the statement needs), results and COPY in text.

### Parameters and types

`v.value()` leaves the type to the server, which finds it from where the parameter goes: a
column (`INSERT … VALUES ($1)`, `embedding <=> $1`). Where the statement does not tell,
say it: `SELECT $1::vector <=> $2::vector`. A `Bit` goes as text: write `$1::bit(n)`.

### Indexes and filters

An HNSW index gives the nearest rows of the whole table, then `WHERE` drops those that do
not match: with a strict filter, too few rows are left. pgvector 0.8's iterative scans keep
reading the index until there are enough; turn them on for a transaction:

```suraes
db.transaction { c ->
    pgvector.tune(c, efSearch=100, iterative="strict_order")?
    c.query("SELECT id FROM chunks WHERE tenant_id = $1 ORDER BY embedding <=> $2 LIMIT 10", [tenant, q.value()])
}?
```

Build an index after loading the rows when you can (`load.sur`): it is faster than keeping
it up row by row. Give the build memory (`SET maintenance_work_mem = '1GB'`).

### Hybrid search

A vector search finds passages that mean the same; a full-text search finds the exact
words, product names and codes that embeddings blur. Run both and merge their id lists with
`fuse`: each id scores `1 / (60 + rank)` in each list it is in (`hybrid.sur`).

## Tests

`suraes test` runs the codec tests on their own. With `PG_URL` set to a database where
pgvector can be created, it also runs the tests against that server (they make and drop
tables of their own).


# anthropic

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/anthropic-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="TLS" src="https://img.shields.io/badge/TLS-1.3%20%C2%B7%201.2-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for the Claude API.** It covers Messages with streaming, tools, structured output,
adaptive thinking, prompt caching, citations and server-side fallbacks. It also has a
tool-calling loop, token counting, models and message batches. Retries follow
`x-should-retry` and `retry-after`, and tasks share a pool of keep-alive connections. It is
pure suraes over `std.net` and `std.tls`: no libcurl, no OpenSSL, no SDK. It pairs with the
[`mcp`](../mcp/) package, whose tools can become tools of a model.

## Benchmarks

The same workloads in suraes and in Anthropic's official SDKs for Go, Rust, Python and
TypeScript (Node), against one mock Claude API server on the same machine (Apple M5, macOS,
loopback, best of the runs, each client in a process of its own). The mock answers from
memory, so what is measured is the client. [bench/](bench/) has the programs and how to run
them; [bench/RESULTS.md](bench/RESULTS.md) has every table, with CPU time per request.

| Workload | suraes | Go | Rust | Python (sync) | TypeScript |
|---|---:|---:|---:|---:|---:|
| message request, 1 at a time (requests/s) | **32,751** | 18,429 | 27,358 | 2,937 | 7,231 |
| message request, 64 at a time (requests/s) | 122,050 | 42,989 | **122,504** | 2,788 | 12,490 |
| p99 of a message request, 1 at a time (µs, lower is better) | **42** | 144 | 58 | 373 | 641 |
| time to first text delta (µs, lower is better) | **35** | 74 | 52 | 326 | 206 |
| stream of 100,000 text deltas (events/s) | 992,162 | 318,851 | **2,698,109** | 147,800 | 1,148,053 |
| streamed tool call, 100,000 input fragments (events/s) | 969,012 | 680,772 | **2,418,779** | 52,087 | 658,575 |
| batch results, 50,000 lines (lines/s) | 443,105 | 130,044 | **1,176,415** | 64,218 | 476,804 |
| start to the first message (ms, lower is better) | **3.1** | 5.4 | 6.0 | 582 | 83.5 |
| peak memory, 64 requests at a time (MB) | **6** | 27 | 16 | 113 | 336 |

Where it is behind: the Rust SDK parses streams 2.7× faster, joins streamed tool input 2.5×
faster and reads batch results 2.7× faster, with less CPU per event. The TypeScript SDK is
also 16% faster on the text stream and 8% faster on batch results. With 64 requests at a
time the Rust SDK is level (0.4% more requests/s) and has a lower p99 (1.46 ms against 1.70).
suraes is ahead on single requests, their p99, the time to the first token, start-up and
memory, and ahead of the Go and Python SDKs everywhere.

## Install

```sh
suraes add anthropic               # or anthropic@0.1.0
```

anthropic 0.1 needs suraes 0.6.

To get credentials, sign in with `ant auth login` (the `ant` CLI), or create an API key in the
Claude Console and set `ANTHROPIC_API_KEY`. This version does not read the profiles that
`ant auth login` stores. Pass the profile's token instead:
`ANTHROPIC_AUTH_TOKEN=$(ant auth print-credentials --access-token)`.

## Quick start

```suraes
import pkg.anthropic
import pkg.anthropic.types.{Request}

fun main() -> Result[(), Error] {
    let c = anthropic.fromEnv()?          // ANTHROPIC_API_KEY or ANTHROPIC_AUTH_TOKEN
    let m = c.message(Request(model="claude-opus-5-5", messages=[anthropic.user("Why is the sky blue?")], maxTokens=16000, fallbacks="default"))?
    if m.refused() {
        print("declined: {m.stopDetails?.category ?? ""}")
        return ok(())
    }
    print(m.text())
    print("{m.usage.inputTokens} in, {m.usage.outputTokens} out, request {m.requestId}")
    ok(())
}
```

`fallbacks="default"` turns on server-side fallbacks, and the client adds their beta header.
If the model declines for a safety reason, the API runs the request again on a model it picks,
in the same call. Leave it out to get the refusal itself (`stopReason == "refusal"`).

Streaming, with the final message built at the end:

```suraes
import std.io

let s = c.stream(Request(model="claude-opus-5-5", messages=[anthropic.user("Write a haiku.")], maxTokens=16000))?
while let some(t) = s.nextText()? {
    io.write(t)
    io.flush()
}
print("\n{s.message().usage.outputTokens} output tokens")
```

[examples/](examples/) has a message, a stream with summarized thinking, a tool loop, structured
output, prompt caching, a batch, and one that runs against the package's own mock server
without a network.

## What it does

| | |
|---|---|
| Connect | `anthropic.connect(apiKey, baseUrl=, timeout=, maxRetries=)`; `anthropic.fromEnv()`; `client.newClient(Config(…))` with `authToken`, `version`, `betas`, `headers`, `connectTimeout`, `readTimeout`, `totalTimeout`, `retryInitialDelay`, `retryMaxDelay`, `caFile`, `insecure`, `maxIdleConnections`, `userAgent`; `c.close()` |
| Messages | `c.message(Request)` → `Message` (`text()`, `thinkingText()`, `toolUses()`, `refused()`, `stopReason`, `stopDetails`, `usage`, `content`, `requestId`, `rateLimit`); `c.ask(model, prompt, system=)` |
| Request | `model`, `messages`, `maxTokens`, `system` / `systemBlocks`, `tools`, `toolChoice`, `disableParallelToolUse`, `thinking` (`Thinking.adaptive("summarized")`, `.betweenTools`, `.disabled`, `.budget(n)` for older models), `effort`, `outputSchema`, `stopSequences`, `userId`, `cache`, `serviceTier`, `speed`, `inferenceGeo`, `fallbacks`, `betas`, `extra` |
| Content | `anthropic.user` `assistant` `userBlocks([…])` `types.assistantOf(message)`; blocks `text(s, cache=)` `imageBytes` `imageUrl` `imageFile` `pdfBytes` `pdfUrl` `textDocument` `fileDocument` (with `citations`) `toolResult` `toolResultBlocks` |
| Streaming | `c.stream(req)` → `MessageStream`: `next()` (a `StreamEvent`: `kind`, `index`, `deltaKind`, `delta`, `block`, `message`, `usage`) `nextText()` `collect()` `message()` `completed()` `cancel()` `canceller()` `close()`; `Accumulator` |
| Structured output | `c.messageJson[T](req)` → `Parsed[T]` (`value`, `message`); `Request.outputSchema` for a schema of your own |
| Tools | `Tool(name=, description=, inputSchema=, strict=, eagerInputStreaming=)`, `types.webSearch()`, `types.serverTool(json)`; `ToolSet` (`add`, `addTyped[A]`) and `c.runTools(req, tools, maxSteps=)` → `ToolRun` |
| Tokens, models | `c.countTokens(req)`; `c.models(limit=, afterId=)` `c.allModels()` `c.model(id)` → `ModelInfo` (`maxInputTokens`, `maxTokens`, `supports("thinking.types.adaptive")`) |
| Batches | `c.createBatch([BatchRequest(customId=, params=)])` `c.batch(id)` `c.batches()` `c.cancelBatch(id)` `c.deleteBatch(id)` `c.waitBatch(id, every=)` `c.batchResults(id)` → `BatchResults` (`next()`, `all()`) |
| Any other endpoint | `c.post(path, jsonText, betas=)` `c.get(path)`, which send the key, the headers and the retries |
| Errors | `AnthropicError`: `.network` `.timeout` `.api(ApiError)` `.invalid` `.decode` `.cancelled` `.toolLoop`; `e.status()` `e.kind()` `e.apiError()` `e.isRateLimit()` `e.isOverloaded()` |
| Tests | `pkg.anthropic.mockserver.withMock(key, { m -> … })`: a server shaped like the Claude API on the loopback |

The types live in modules: `import pkg.anthropic.types.{Request, Block, Tool, …}`,
`import pkg.anthropic.client.{Client, Config, newClient}`,
`import pkg.anthropic.errors.{AnthropicError}`, `import pkg.anthropic.tools.{ToolSet}`.

## Guides

### Retries, timeouts, rate limits

A failed request is tried again up to `maxRetries` (2) times. That covers a connection
error, a timeout, a 408, 409 or 429, any 5xx (529 `overloaded_error` included), and any
answer with `x-should-retry: true`. An answer with `x-should-retry: false` is never tried
again. The wait is what the server asks for in `retry-after-ms` or `retry-after`, when that
is at most a minute. Otherwise it is 0.5 s, 1 s, 2 s and so on up to 8 s, each cut by a random
amount of up to 25%.

Other errors (400, 401, 402, 403, 404, 413) come back at once as `AnthropicError.api`. They
carry the status, `kind` (`invalid_request_error`), `code` (the `error_code` of the details),
the message, `requestId` and `rateLimit`. Every message carries `requestId` and `rateLimit`:
the `anthropic-ratelimit-*` limits, remaining amounts and reset times, with `nil` when the
server says nothing.

There are three timeouts. `connectTimeout` defaults to 10 s. `readTimeout` defaults to 600 s:
it is the longest quiet time of an answer, and a stream sends `ping` events while it is busy.
`totalTimeout` defaults to 0 (none); when set, it covers the retries too.

### Streaming

`c.stream` returns once the answer's head has arrived. `next()` gives one decoded event at a
time, skips `ping` events, and gives `nil` after `message_stop`. An `error` event in the
stream becomes `AnthropicError.api` with status 200, and it is not tried again (the stream
has already begun). Each event also goes into an accumulator. `s.message()` is the message
as far as it has come: text, thinking and its signature, tool inputs with their fragments
joined, citations, stop reason and usage. `s.collect()` reads the rest and gives the
message, or an error if the stream ended without `message_stop`.

To stop, call `s.cancel()` from the reading task. From another task, use a handle, which can
be shared: `let stop = s.canceller()`, then later `stop.cancel()`.

### Tools

```suraes
@derive(Json)
struct WeatherQuery {
    /// The city, such as "Paris".
    city: String
}

let tools = ToolSet()
tools.addTyped[WeatherQuery]("get_weather", "The current weather in a city.", { q -> ok("{q.city}: 21 C, sunny") })
let run = c.runTools(Request(model="claude-opus-5-5", messages=[anthropic.user("Umbrella in Paris?")], maxTokens=16000), tools, maxSteps=5)?
print(run.message.text())         // run.messages is the conversation; run.usage counts every step
```

The schema of `WeatherQuery`, with its `///` comments as descriptions, becomes the tool's
`input_schema`. A tool returns `ok(text)` or `err(reason)`, and the model sees either one.
It also sees an error result when it calls a tool that does not exist or gives input that
does not fit. The loop runs every call of a turn and sends all the results back in one
message. It sends the conversation again after `pause_turn` (a server tool that paused) and
gives `AnthropicError.toolLoop` after `maxSteps` (10). Server tools such as
`types.webSearch()` run on the API's side, and their blocks are kept as they came.

### Structured output

`c.messageJson[T](req)` sends `output_config.format` with the schema of `T`, a
`@derive(Json)` type. Every object in that schema is closed with
`additionalProperties: false`, as the API requires. The text of the answer is decoded into a
`T`. An answer that does not fit, or a refusal, is `AnthropicError.decode`.

### Thinking, effort, caching

`thinking=some(Thinking.adaptive("summarized"))` returns a readable summary of the model's
reasoning. Without `"summarized"`, current models stream thinking blocks with empty text.
`effort` (`low` … `max`) goes into `output_config.effort`. To keep thinking blocks valid, pass
a message back unchanged with `types.assistantOf(m)`. Blocks of kinds this version does not
know are kept as raw JSON and sent back as they came.

`cache="5m"` or `"1h"` on a block, a tool or the whole request (`Request.cache`) marks a cache
breakpoint. `usage.cacheCreationInputTokens` and `usage.cacheReadInputTokens` show whether
it worked.

## Tests

`suraes test` runs the unit tests and the tests against the mock server: retries, errors,
streams cut at any byte, tools, batches and the wire format of every block. The tests in
`tests/live_test.sur` call the real API, and only when `ANTHROPIC_LIVE=1` and a key are set
(`ANTHROPIC_MODEL` defaults to `claude-haiku-5-5`).
