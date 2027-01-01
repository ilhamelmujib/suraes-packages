<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-root-dark.svg?v=80">
  <img alt="Suraes packages" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-root-light.svg?v=80" width="100%">
</picture>
</p>

<p align="center">
  <img alt="written in pure Suraes" src="https://img.shields.io/badge/written%20in-pure%20suraes-9fbab4?style=flat-square">
  <img alt="no C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="TLS 1.3" src="https://img.shields.io/badge/TLS-1.3-0e1512?style=flat-square">
  <a href="LICENSE"><img alt="license Apache 2.0" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

<p align="center">
  The 168 official packages of <a href="https://github.com/ilhamelmujib/suraes">Suraes</a>: databases, messaging, storage,<br>
  the web, AI and apps, written in Suraes with no C library and no OpenSSL,<br>
  most of them measured against the best libraries of C, Go and Rust.
</p>

## Packages

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://www.postgresql.org/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-postgres.svg?v=4" width="48" align="left" alt=""></a>
      <h3><a href="postgres/">postgres</a></h3>
      PostgreSQL: rows into your structs, transactions, migrations, pools, pipelines,
      COPY, LISTEN/NOTIFY, TLS 1.3 with SCRAM.
      <br><br>
      <b>Up to 1.9× faster than libpq</b>, and faster than the clients of C, Rust, Go,
      JavaScript and Python in every workload on Linux.
      <br><br>
      <code>v0.6.1</code> · <a href="postgres/#benchmarks">benchmarks</a> · <a href="postgres/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://www.mysql.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-mysql.svg?v=4" width="48" align="left" alt=""></a>
      <h3><a href="mysql/">mysql</a></h3>
      MySQL: prepared statements, rows into your structs, transactions, migrations, pools,
      pipelines, LOAD DATA, TLS 1.2/1.3, caching_sha2 and native logins, unix sockets.
      <br><br>
      <b>Up to 4.6× faster than libmysqlclient and the clients of Rust, Go, JavaScript
      and Python</b> where the client is the cost; level where the server is.
      <br><br>
      <code>v0.5.1</code> · <a href="mysql/#benchmarks">benchmarks</a> · <a href="mysql/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://redis.io/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-redis.svg?v=4" width="48" align="left" alt=""></a>
      <h3><a href="redis/">redis</a></h3>
      Redis: every data type, pools, pipelines, transactions, publish/subscribe, Lua
      scripts, scans, TLS and unix sockets; workers over streams.
      <br><br>
      <b>At least 1.3× faster than the clients of C, Rust and Go</b>, in every
      workload on Linux.
      <br><br>
      <code>v0.4.1</code> · <a href="redis/#benchmarks">benchmarks</a> · <a href="redis/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://sqlite.org/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-sqlite.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="sqlite/">sqlite</a></h3>
      SQLite: rows into your structs, prepared statements, transactions, migrations, a pool for
      tasks, functions in Suraes. Loads the system's <code>libsqlite3</code> at run time: no
      header, no linking. On Android, the platform's own SQLite through JNI.
      <br><br>
      <b>Level with rusqlite</b>, and 2–4.5× ahead of the Go, JavaScript and Python clients
      on scans.
      <br><br>
      <code>v0.5.0</code> · <a href="sqlite/#benchmarks">benchmarks</a> · <a href="sqlite/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://modelcontextprotocol.io/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-mcp.svg?v=5" width="48" align="left" alt=""></a>
      <h3><a href="mcp/">mcp</a></h3>
      The Model Context Protocol: a server (stdio and HTTP) and a client, for both eras
      of the protocol, tools, resources, prompts, progress, cancellation.
      <br><br>
      <b>More calls a second than the official SDKs of Rust, Go, TypeScript and Python</b>
      in every workload measured on macOS.
      <br><br>
      <code>v0.3.3</code> · <a href="mcp/#benchmarks">benchmarks</a> · <a href="mcp/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-web.svg?v=4" width="48" align="left" alt="">
      <h3><a href="web/">web</a></h3>
      A web framework: routes with parameters, middleware, JSON into your structs, forms and
      uploads, cookies, static files and server-sent events, on its own HTTP/1.1 server.
      <br><br>
      <b>Level with actix-web and axum in requests a second</b>, with half the idle memory of
      actix-web and a 0.47 MB binary.
      <br><br>
      <code>v0.7.0</code> · <a href="web/#benchmarks">benchmarks</a> · <a href="web/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-websocket.svg?v=4" width="48" align="left" alt="">
      <h3><a href="websocket/">websocket</a></h3>
      WebSocket (RFC 6455): a client for <code>ws://</code> and <code>wss://</code>, and the server
      side on its own or behind <a href="web/">web</a>; pings, fragments, the close handshake,
      the right close code for a peer that breaks the protocol.
      <br><br>
      Benchmarks and the Autobahn test suite are still to come.
      <br><br>
      <code>v0.5.1</code> · <a href="websocket/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://www.mongodb.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-mongodb.svg?v=5" width="48" align="left" alt=""></a>
      <h3><a href="mongodb/">mongodb</a></h3>
      MongoDB: BSON, typed documents, cursors, bulk writes, aggregation, indexes, sessions and
      transactions, retryable writes, pools, SCRAM logins, TLS.
      <br><br>
      <b>Faster than the official Go and Rust drivers on inserts, lookups and BSON</b>, with about
      3× less CPU per operation; behind them on start-up with a password login and on decoding
      into nested structs.
      <br><br>
      <code>v0.5.0</code> · <a href="mongodb/#benchmarks">benchmarks</a> · <a href="mongodb/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-yaml.svg?v=5" width="48" align="left" alt="">
      <h3><a href="yaml/">yaml</a></h3>
      YAML 1.2: documents as values or as your <code>@derive(Json)</code> structs, every scalar
      style, anchors and aliases, tags, several documents in one text, and an emitter.
      <br><br>
      <b>Passes all 402 cases of the yaml-test-suite</b>, and stops alias bombs and deep nesting
      at set limits.
      <br><br>
      <code>v0.1.1</code> · <a href="yaml/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://nats.io/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-nats.svg?v=6" width="48" align="left" alt=""></a>
      <h3><a href="nats/">nats</a></h3>
      NATS, with JetStream and key-value: wildcards, queue groups, headers; request/reply that knows when no one answers; JetStream streams, pull consumers, key-value buckets.
      <br><br>
      <b>Faster than nats.go, async-nats and nats-py</b> at publishing and at request/reply; slower to connect.
      <br><br>
      <code>v0.3.2</code> · <a href="nats/#benchmarks">benchmarks</a> · <a href="nats/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://mqtt.org/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-mqtt.svg?v=5" width="48" align="left" alt=""></a>
      <h3><a href="mqtt/">mqtt</a></h3>
      MQTT 3.1.1 and 5.0, over TCP, TLS and WebSocket: retained messages and last will; shared subscriptions, request/response, topic aliases; backoff on reconnect, and an offline buffer.
      <br><br>
      <b>QoS 0, 1 and 2</b>, sessions that resume, and a client that reconnects by itself.
      <br><br>
      <code>v0.2.4</code> · <a href="mqtt/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://www.rabbitmq.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-amqp.svg?v=6" width="48" align="left" alt=""></a>
      <h3><a href="amqp/">amqp</a></h3>
      RabbitMQ, AMQP 0-9-1, over TCP or TLS: publisher confirms and returned messages; consumers with prefetch and acknowledgements; exchanges, queues, bindings, transactions.
      <br><br>
      <b>The highest rate in every throughput row</b> against amqp091-go, amqprs, lapin, pika and amqplib; amqprs and amqplib use less CPU when consuming.
      <br><br>
      <code>v0.2.1</code> · <a href="amqp/#benchmarks">benchmarks</a> · <a href="amqp/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://grpc.io/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-grpc.svg?v=6" width="48" align="left" alt=""></a>
      <h3><a href="grpc/">grpc</a></h3>
      gRPC over HTTP/2, with code from <code>.proto</code> files: unary and streaming calls, deadlines, metadata; status codes and gzip, checked against grpc-go; HTTP/2 flow control and HPACK, no C library.
      <br><br>
      <b>Servers level with tonic and ahead of grpc-go</b>; the unary client faster than both, server streams slower than tonic.
      <br><br>
      <code>v0.3.0</code> · <a href="grpc/#benchmarks">benchmarks</a> · <a href="grpc/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://aws.amazon.com/s3/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-s3.svg?v=6" width="48" align="left" alt=""></a>
      <h3><a href="s3/">s3</a></h3>
      AWS S3, MinIO, R2, B2, Ceph: objects, buckets, listings, conditional requests; multipart uploads and downloads in parallel parts; presigned URLs, retries, a keep-alive pool.
      <br><br>
      <b>1.7× the 4 KB GETs a second</b> of the fastest other SDK (Go, Rust); the Rust SDK downloads a large file to disk faster.
      <br><br>
      <code>v0.2.4</code> · <a href="s3/#benchmarks">benchmarks</a> · <a href="s3/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-smtp.svg?v=4" width="48" align="left" alt="">
      <h3><a href="smtp/">smtp</a></h3>
      Any SMTP server, over STARTTLS or TLS: HTML, attachments, inline images, non-ASCII headers; PLAIN, LOGIN, CRAM-MD5 and XOAUTH2 logins; pipelining, chunking, and a pool for many tasks.
      <br><br>
      <b>About twice the messages a second</b> of lettre, net/smtp, go-mail, nodemailer and smtplib; behind lettre at encoding an attachment.
      <br><br>
      <code>v0.2.4</code> · <a href="smtp/#benchmarks">benchmarks</a> · <a href="smtp/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-jwt.svg?v=5" width="48" align="left" alt="">
      <h3><a href="jwt/">jwt</a></h3>
      JSON Web Tokens, HS, RS, PS256/384/512 and ES256/384: an allow-list of algorithms per verifier; <code>none</code> refused; <code>exp</code>, <code>nbf</code>, <code>iss</code>, <code>aud</code> and more checked by default; keys from PEM, DER and JWK; a JWKS client that caches.
      <br><br>
      <b>HS256 signing and RS256 verification at Go’s level</b>, behind Rust; RSA and ECDSA signing slower than the other libraries.
      <br><br>
      <code>v0.2.1</code> · <a href="jwt/#benchmarks">benchmarks</a> · <a href="jwt/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-image.svg?v=4" width="48" align="left" alt="">
      <h3><a href="image/">image</a></h3>
      Images, PNG, JPEG, GIF, BMP and PPM: every file of PngSuite read as libpng reads it; four resize filters, crops, flips, turns; <code>toTensor</code> for <code>std.ai</code>; limits for hostile files.
      <br><br>
      <b>The same JPEG pixels as libjpeg-turbo</b>, bit for bit, and resizes within 1 of Pillow’s.
      <br><br>
      <code>v0.1.4</code> · <a href="image/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://openai.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-openai.svg?v=6" width="48" align="left" alt=""></a>
      <h3><a href="openai/">openai</a></h3>
      OpenAI and compatible servers (vLLM, llama.cpp, Ollama): streaming that can be cancelled; a tool-calling loop; <code>chatJson[T]</code> into your structs; retries that follow <code>Retry-After</code>, a keep-alive pool.
      <br><br>
      <b>Chat, streaming, tool calls, structured output and embeddings</b> for OpenAI’s API and the servers that speak it.
      <br><br>
      <code>v0.2.5</code> · <a href="openai/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://huggingface.co/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-hf.svg?v=5" width="48" align="left" alt=""></a>
      <h3><a href="hf/">hf</a></h3>
      The Hugging Face Hub, in Python’s own cache: resumable downloads, parallel parts for big files; SHA-256 checks of every large file; snapshots with allow and ignore patterns.
      <br><br>
      <b>A 61-file snapshot in 14 ms</b> from a local Hub (Python 193 ms, Rust 31–39 ms); on huggingface.co level with Python or about 14% behind.
      <br><br>
      <code>v0.2.4</code> · <a href="hf/#benchmarks">benchmarks</a> · <a href="hf/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://kafka.apache.org/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-kafka.svg?v=6" width="48" align="left" alt=""></a>
      <h3><a href="kafka/">kafka</a></h3>
      Apache Kafka: a batching producer with acks, idempotence and gzip/snappy/lz4/zstd; consumers alone or in a group with commits; topic admin; TLS, SASL PLAIN and SCRAM.
      <br><br>
      <b>Faster than franz-go and librdkafka at producing small records</b>, with lower latency and 6 MB of memory against 43–158 MB; franz-go consumes 1.2–1.7× faster.
      <br><br>
      <code>v0.3.2</code> · <a href="kafka/#benchmarks">benchmarks</a> · <a href="kafka/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-oauth.svg?v=4" width="48" align="left" alt="">
      <h3><a href="oauth/">oauth</a></h3>
      OAuth 2.0 and OpenID Connect clients: the code flow with PKCE, client credentials, refresh tokens that renew once however many tasks ask, the device flow, revocation and introspection; discovery, a key cache that follows rotation, and ID token validation.
      <br><br>
      <b>RS256 ID tokens checked 9% faster than go-oidc</b> and 3.5× faster than the Rust <code>openidconnect</code> crate; ES256 is 8× slower than go-oidc.
      <br><br>
      <code>v0.2.0</code> · <a href="oauth/#benchmarks">benchmarks</a> · <a href="oauth/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://opentelemetry.io/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-otel.svg?v=6" width="48" align="left" alt=""></a>
      <h3><a href="otel/">otel</a></h3>
      OpenTelemetry: traces and metrics, W3C trace context, samplers, a batch processor that never blocks; OTLP over HTTP in protobuf with retries, Prometheus text, log correlation, and a server span per request.
      <br><br>
      <b>Faster than the Go SDK</b> at an unsampled span (3×), counters, histograms and OTLP export, and level with the Rust SDK at an unsampled span; the Rust SDK is faster at everything else.
      <br><br>
      <code>v0.1.2</code> · <a href="otel/#benchmarks">benchmarks</a> · <a href="otel/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://clickhouse.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-clickhouse.svg?v=5" width="48" align="left" alt=""></a>
      <h3><a href="clickhouse/">clickhouse</a></h3>
      ClickHouse over the native TCP protocol: columnar blocks in and out, every common type from <code>Int256</code> to nested <code>Map</code> and <code>Tuple</code>, LZ4 and ZSTD with CityHash checksums, query parameters, a pool for tasks, TLS.
      <br><br>
      <b>Faster than ch-go at round trips and at two of four scans</b>, with 30–40% of its memory on every scan; ch-go inserts 3–27% faster, and klickhouse answers <code>SELECT 1</code> 6% faster.
      <br><br>
      <code>v0.2.2</code> · <a href="clickhouse/#benchmarks">benchmarks</a> · <a href="clickhouse/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://www.anthropic.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-anthropic.svg?v=5" width="48" align="left" alt=""></a>
      <h3><a href="anthropic/">anthropic</a></h3>
      The Claude API: messages with streaming, tools and a tool loop, <code>messageJson[T]</code> into your structs, adaptive thinking, prompt caching, citations, server-side fallbacks; token counting, models and message batches; retries that follow <code>x-should-retry</code>.
      <br><br>
      <b>Faster than every official SDK at single requests and the first token</b>, with 6 MB of memory; the Rust SDK parses streams and batch results 2.5–2.7× faster.
      <br><br>
      <code>v0.1.2</code> · <a href="anthropic/#benchmarks">benchmarks</a> · <a href="anthropic/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-jobs.svg?v=4" width="48" align="left" alt="">
      <h3><a href="jobs/">jobs</a></h3>
      Background jobs in PostgreSQL: retries with backoff, delays and priorities, unique jobs, periodic jobs with cron schedules, and jobs inserted inside your own transaction; LISTEN/NOTIFY wakes an idle runner at once.
      <br><br>
      <b>Faster than River and apalis-postgres on every workload</b>: 1.2–3× River's throughput and a third of its start latency; apalis uses half the memory and less CPU on bulk inserts.
      <br><br>
      <code>v0.1.1</code> · <a href="jobs/#benchmarks">benchmarks</a> · <a href="jobs/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/pgvector/pgvector"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-pgvector.svg?v=4" width="48" align="left" alt=""></a>
      <h3><a href="pgvector/">pgvector</a></h3>
      Vector search in PostgreSQL: vector, halfvec, sparsevec and bit types in pgvector's binary form, distance helpers, HNSW and IVFFlat indexes, binary COPY for bulk loads, and reciprocal rank fusion for hybrid search.
      <br><br>
      <b>Ahead of pgvector-go and pgvector-rust on COPY, reads and nearest-neighbor search</b>, with the lowest search latency and memory on one connection; their vector codecs are 2.6–5× faster.
      <br><br>
      <code>v0.1.1</code> · <a href="pgvector/#benchmarks">benchmarks</a> · <a href="pgvector/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-cache.svg?v=4" width="48" align="left" alt="">
      <h3><a href="cache/">cache</a></h3>
      An in-memory cache with a size limit, shared by tasks: quick_cache's CLOCK-Pro policy over sharded tables, entries that expire, any key with a hash.
      <br><br>
      <b>Hit ratio level with quick_cache's, above otter's and moka's</b>; ahead of quick_cache from 8 tasks and of otter in one task and on writes, behind quick_cache in one task and otter's lock-free reads from 8.
      <br><br>
      <code>v0.1.2</code> · <a href="cache/#benchmarks">benchmarks</a> · <a href="cache/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-templates.svg?v=4" width="48" align="left" alt="">
      <h3><a href="templates/">templates</a></h3>
      HTML templates compiled to Suraes functions: expressions checked by the compiler, HTML escaping, layouts, includes, loops with an empty case, and whitespace control.
      <br><br>
      <b>5.5× as fast as templ and up to 27× as fast as html/template</b>, with a tenth of their memory; sailfish and askama are 2–7× faster.
      <br><br>
      <code>v0.2.1</code> · <a href="templates/#benchmarks">benchmarks</a> · <a href="templates/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-markdown.svg?v=5" width="48" align="left" alt="">
      <h3><a href="markdown/">markdown</a></h3>
      Markdown to HTML: every example of the CommonMark spec and GitHub's tables, strikethrough, task lists and bare links, footnotes, alerts, heading ids and front matter, a safe mode for text from users, no quadratic inputs.
      <br><br>
      <b>Ahead of goldmark and comrak on docs, inline-heavy text and small documents, with less memory than either</b>; pulldown-cmark is about twice as fast.
      <br><br>
      <code>v0.3.0</code> · <a href="markdown/#benchmarks">benchmarks</a> · <a href="markdown/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-ui.svg?v=4" width="48" align="left" alt="">
      <h3><a href="ui/">ui</a></h3>
      Declarative UI for iOS, Android and macOS that Suraes draws itself, like Flutter: no Swift, Kotlin or Java, no platform widgets. Lists, text fields with IME, navigation, PNG, JPEG, WebP, GIF and SVG, colour emoji, screen readers, and <code>suraes app</code> to build and run.
      <br><br>
      <b>Less memory than Compose, Flutter and React Native on Android, and a faster cold start than SwiftUI, CMP and React Native on iOS</b> (simulator and emulator runs); Android scrolling is still behind Compose and Flutter.
      <br><br>
      <code>v0.2.0</code> · <a href="ui/#performance">benchmarks</a> · <a href="ui/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-zstd.svg?v=4" width="48" align="left" alt="">
      <h3><a href="zstd/">zstd</a></h3>
      Zstandard (RFC 8878) without a C library: reads every frame the <code>zstd</code> program writes, writes levels 1 to 12 that every other implementation reads, with dictionaries, reading and writing in pieces, a size limit for data from someone else and an optional checksum.
      <br><br>
      <b>Within about 2% of the sizes of <code>zstd</code> at the same level, and 2–3× as fast as ruzstd in both directions</b> (an early run); libzstd and klauspost/compress are faster: it compresses at 53–75% and decompresses at 69–84% of libzstd's speed.
      <br><br>
      <code>v0.2.1</code> · <a href="zstd/#benchmarks">benchmarks</a> · <a href="zstd/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-push.svg?v=4" width="48" align="left" alt="">
      <h3><a href="push/">push</a></h3>
      Push notifications to phones: Apple's service directly over HTTP/2, and Firebase's HTTP v1 API with its topics. One message for both, silent ones included, many at once over one connection.
      <br><br>
      <b>Errors that say what to do</b>: delete the token, send again after so many seconds, or look at the settings. Checked against servers of our own and, up to the key, the real ones; not yet with an account.
      <br><br>
      <code>v0.1.1</code> · <a href="push/#readme">guide</a> · <a href="push/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-ratelimit.svg?v=4" width="48" align="left" alt="">
      <h3><a href="ratelimit/">ratelimit</a></h3>
      Rate limits for each caller or for the calls a program makes: in memory, in Redis for all servers together, and as middleware for <code>web</code> with 429, <code>Retry-After</code> and the IETF draft's <code>RateLimit</code> fields.
      <br><br>
      <b>No window whose edge lets twice as much through, bounded memory, and callers held back also while Redis is away</b>. Its speed has not been measured against others yet.
      <br><br>
      <code>v0.1.1</code> · <a href="ratelimit/#readme">guide</a> · <a href="ratelimit/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-live.svg?v=4" width="48" align="left" alt="">
      <h3><a href="live/">live</a></h3>
      Live events for apps that keep a WebSocket open: the sockets of a server by topic, and <code>tell</code> reaches all of them, at every server when they share Redis. Opened from a <code>web</code> route, with the check of the page's origin.
      <br><br>
      <b>No gap an app does not learn of</b>: a socket that does not keep up, and all of them after Redis was away, are closed so that the app reads again. Its speed has not been measured against others yet.
      <br><br>
      <code>v0.1.2</code> · <a href="live/#readme">guide</a> · <a href="live/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-embed.svg?v=4" width="48" align="left" alt="">
      <h3><a href="embed/">embed</a></h3>
      Vectors for sentences, made in your own program: search by meaning, topics and duplicates, across about 100 languages. Runs multilingual E5, MiniLM and BGE from the Hugging Face Hub on the processor, without Python or ONNX Runtime.
      <br><br>
      <b>The same tokens as Hugging Face's tokenizers, and vectors as from ONNX Runtime</b> (cosine at least 0.998 with weights in 8 bits, a quarter of the size). As fast as ONNX Runtime in a first look; not yet measured with care.
      <br><br>
      <code>v0.1.0</code> · <a href="embed/#readme">guide</a> · <a href="embed/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-lease.svg?v=4" width="48" align="left" alt="">
      <h3><a href="lease/">lease</a></h3>
      Locks, a number of seats, or a leader for all servers together, in Redis, PostgreSQL or memory. Who waits gets its turn in order, and a holder that dies is followed by the next.
      <br><br>
      <b>A holder that lost its lease knows it before the next can have it</b>, also when the store is away, and a token that rises with every holder guards what must not be written twice. Its speed has not been measured against others yet.
      <br><br>
      <code>v0.1.1</code> · <a href="lease/#readme">guide</a> · <a href="lease/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-passkeys.svg?v=2" width="48" align="left" alt="">
      <h3><a href="passkeys/">passkeys</a></h3>
      Signing in with a fingerprint, a face or a PIN instead of a password (WebAuthn): the server's part, and the few lines the page needs. No other package and no service.
      <br><br>
      <b>Checked with the test vectors of the standard</b>, and in Chromium from signing up to a key that was copied. It has not been tried with a real phone or security key yet.
      <br><br>
      <code>v0.1.1</code> · <a href="passkeys/#readme">guide</a> · <a href="passkeys/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-webhooks.svg?v=2" width="48" align="left" alt="">
      <h3><a href="webhooks/">webhooks</a></h3>
      Checks the webhooks that come in, from GitHub, Stripe, Slack, Shopify and all who follow Standard Webhooks, and signs and sends your own. No other package and no service.
      <br><br>
      <b>An address that a customer typed in cannot reach into your network</b>: the one really connected to is looked at before anything is sent. Checked with the published examples, not yet with a real delivery.
      <br><br>
      <code>v0.1.0</code> · <a href="webhooks/#readme">guide</a> · <a href="webhooks/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-pdf.svg?v=2" width="48" align="left" alt="">
      <h3><a href="pdf/">pdf</a></h3>
      Invoices, receipts, reports: texts, tables, pictures, QR codes and drawings, laid out on as many pages as they need. No browser and no C library.
      <br><br>
      <b>A table goes on over the pages under its header</b>, with the glyphs of your own fonts that are in use, and nothing more. Not yet for Arabic, Hindi or Thai.
      <br><br>
      <code>v0.1.0</code> · <a href="pdf/#readme">guide</a> · <a href="pdf/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-xlsx.svg?v=1" width="48" align="left" alt="">
      <h3><a href="xlsx/">xlsx</a></h3>
      Excel workbooks: exports from your structs with formats, totals and filters, and uploads read back into them. No Excel and no other package.
      <br><br>
      <b>What does not fit in an upload is told for each row, with its cell.</b> New workbooks only: it does not change one that exists. Not yet tried in Excel itself.
      <br><br>
      <code>v0.1.0</code> · <a href="xlsx/#readme">guide</a> · <a href="xlsx/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-auth.svg?v=1" width="48" align="left" alt="">
      <h3><a href="auth/">auth</a></h3>
      Signing in with a password and a second step: Argon2id, the six digits of authenticator apps, and codes on paper. No service and no other package.
      <br><br>
      <b>Hashes that other Argon2 libraries read and write</b>, each code good only once. A hash takes about 1.8 times as long as with the C library.
      <br><br>
      <code>v0.1.0</code> · <a href="auth/#readme">guide</a> · <a href="auth/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-session.svg?v=1" width="48" align="left" alt="">
      <h3><a href="session/">session</a></h3>
      Who is signed in, on which devices: the cookie of a web app, the token of a phone, and signing out everywhere. In memory, Redis or PostgreSQL.
      <br><br>
      <b>An ended session is over with the next request</b>, on every server. What another site makes a browser send is refused.
      <br><br>
      <code>v0.1.1</code> · <a href="session/#readme">guide</a> · <a href="session/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://www.elastic.co/elasticsearch"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-elasticsearch.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="elasticsearch/">elasticsearch</a></h3>
      Elasticsearch and OpenSearch: your structs in, your structs back, with queries, groups and highlights that need no JSON. No other package.
      <br><br>
      <b>One program for both servers</b>: the same tests pass on Elasticsearch 9 and OpenSearch 3. Speed not measured yet.
      <br><br>
      <code>v0.1.0</code> · <a href="elasticsearch/#readme">guide</a> · <a href="elasticsearch/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://www.microsoft.com/sql-server"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-sqlserver.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="sqlserver/">sqlserver</a></h3>
      Microsoft SQL Server: queries into your structs, bulk loads, transactions and a pool. No other package.
      <br><br>
      <b>No ODBC driver to install</b>, and the certificate of the server is checked unless you say otherwise. Speed not measured yet.
      <br><br>
      <code>v0.1.0</code> · <a href="sqlserver/#readme">guide</a> · <a href="sqlserver/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://aws.amazon.com/dynamodb/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-dynamodb.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="dynamodb/">dynamodb</a></h3>
      Amazon DynamoDB: your structs are the items, with conditions, updates, transactions and batches that need no JSON. No other package.
      <br><br>
      <b>What the server has no room for goes again by itself</b>, and nothing that could count twice. Speed not measured yet.
      <br><br>
      <code>v0.1.0</code> · <a href="dynamodb/#readme">guide</a> · <a href="dynamodb/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://stripe.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-stripe.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="stripe/">stripe</a></h3>
      Stripe: checkout pages, payments, refunds, subscriptions and webhooks, and any other request of its API in one line. No other package.
      <br><br>
      <b>Nobody pays twice</b>: a payment sent again after a broken connection is the same payment. Amounts are never rounded.
      <br><br>
      <code>v0.1.0</code> · <a href="stripe/#readme">guide</a> · <a href="stripe/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://telegram.org/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-telegram.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="telegram/">telegram</a></h3>
      Telegram: bots that answer messages and buttons, send files and take webhooks, and any other method of the API in one line. No other package.
      <br><br>
      <b>One bad update does not stop the bot</b>, a message is not sent twice, and the token stays out of the logs.
      <br><br>
      <code>v0.1.0</code> · <a href="telegram/#readme">guide</a> · <a href="telegram/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://slack.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-slack.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="slack/">slack</a></h3>
      Slack: apps that answer messages, commands and buttons, without an address on the internet, and any method of the API in one line.
      <br><br>
      <b>No gap when Slack replaces a connection</b>: the next one is open before the last is gone. A message is not sent twice.
      <br><br>
      <code>v0.1.1</code> · <a href="slack/#readme">guide</a> · <a href="slack/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://cassandra.apache.org/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-cassandra.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="cassandra/">cassandra</a></h3>
      Apache Cassandra and ScyllaDB: rows as your structs, pages, batches, conditions, vectors, TLS, and thousands of statements over one connection.
      <br><br>
      <b>Each statement goes to a node that holds the row</b>, and to another one when that node fails. The same tests pass on both databases. Its speed is not measured yet.
      <br><br>
      <code>v0.1.0</code> · <a href="cassandra/#readme">guide</a> · <a href="cassandra/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://ai.google.dev/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-gemini.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="gemini/">gemini</a></h3>
      Google's Gemini models: questions with pictures and documents, conversations, answers as your structs, functions as tools, streams, pictures, speech and embeddings.
      <br><br>
      <code>v0.1.1</code> · <a href="gemini/#readme">guide</a> · <a href="gemini/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://discord.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-discord.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="discord/">discord</a></h3>
      Apps for Discord: slash commands, buttons, menus and forms, messages with embeds and files, and events over a connection that goes on where it broke.
      <br><br>
      <code>v0.1.1</code> · <a href="discord/#readme">guide</a> · <a href="discord/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://neo4j.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-neo4j.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="neo4j/">neo4j</a></h3>
      Neo4j and Memgraph: nodes that come back as your structs, transactions that are tried again when that is safe, and clusters whose leader changes.
      <br><br>
      <code>v0.1.0</code> · <a href="neo4j/#readme">guide</a> · <a href="neo4j/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://qdrant.tech/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-qdrant.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="qdrant/">qdrant</a></h3>
      Qdrant, the vector database: search by meaning, by words, or both at once, with filters, groups and suggestions, among your own structs.
      <br><br>
      <code>v0.1.0</code> · <a href="qdrant/#readme">guide</a> · <a href="qdrant/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://www.whatsapp.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-whatsapp.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="whatsapp/">whatsapp</a></h3>
      WhatsApp for your business: messages, buttons, menus, files and templates, and what people write back, also from those whose number is hidden.
      <br><br>
      <code>v0.1.0</code> · <a href="whatsapp/#readme">guide</a> · <a href="whatsapp/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-github.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="github/">github</a></h3>
      GitHub from a program: issues, pull requests, files, releases and workflows, as a person or as an app, and webhooks.
      <br><br>
      <code>v0.1.0</code> · <a href="github/#readme">guide</a> · <a href="github/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://www.meilisearch.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-meilisearch.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="meilisearch/">meilisearch</a></h3>
      Meilisearch: search that forgives typing mistakes, with filters and counts, new content without a gap, and tickets with which everyone finds only their own.
      <br><br>
      <code>v0.1.0</code> · <a href="meilisearch/#readme">guide</a> · <a href="meilisearch/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://ollama.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-ollama.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="ollama/">ollama</a></h3>
      Ollama: language models on your own computer, with answers as your own structs, your functions as tools, and an error instead of a conversation cut short.
      <br><br>
      <code>v0.1.1</code> · <a href="ollama/#readme">guide</a> · <a href="ollama/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://www.influxdata.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-influxdb.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="influxdb/">influxdb</a></h3>
      InfluxDB 3, for measurements with their time: rows as your own structs, SQL, and a writer that stores them in the background.
      <br><br>
      <code>v0.1.0</code> · <a href="influxdb/#readme">guide</a> · <a href="influxdb/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://workspace.google.com/products/sheets/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-sheets.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="sheets/">sheets</a></h3>
      Google Sheets as a table of your structs.
      Text stays text, columns may move, and a cell that does not fit says where it is.
      <br><br>
      <code>v0.1.0</code> · <a href="sheets/#readme">guide</a> · <a href="sheets/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://sentry.io/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-sentry.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="sentry/">sentry</a></h3>
      Errors, panics and crashes of a running program, told to Sentry with the functions they happened in, and jobs that did not run.
      <br><br>
      <code>v0.1.0</code> · <a href="sentry/#readme">guide</a> · <a href="sentry/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://www.notion.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-notion.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="notion/">notion</a></h3>
      The pages of a Notion database as your own structs, and their text as Markdown.<br>
      All rows come, nothing is there twice, and a slip of the pen makes no new tag.
      <br><br>
      <code>v0.1.0</code> · <a href="notion/#readme">guide</a> · <a href="notion/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://firebase.google.com/products/firestore"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-firestore.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="firestore/">firestore</a></h3>
      Cloud Firestore of Firebase: documents as your own structs, transactions, and changes as they happen.<br>
      Tested against Google's emulator. A lost connection goes on where it was, and tells nothing twice.
      <br><br>
      <code>v0.1.1</code> · <a href="firestore/#readme">guide</a> · <a href="firestore/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://www.docker.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-docker.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="docker/">docker</a></h3>
      Containers that are ready when you get them and gone when you are done; commands, logs, files and images.<br>
      A failed start says why, and what a killed program left behind is removed by the next.
      <br><br>
      <code>v0.1.0</code> · <a href="docker/#readme">guide</a> · <a href="docker/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://kubernetes.io/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-kubernetes.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="kubernetes/">kubernetes</a></h3>
      Kubernetes, also as your own structs: manifests applied, a roll-out that says why it does not get ready with the
      container's last lines, logs, commands in a pod, and a watch that goes on after a lost connection and tells nothing
      twice.
      <br><br>
      Finds the cluster as <code>kubectl</code> does, and in a pod its own account. Tested against Kubernetes 1.37; the
      clusters of the big clouds not yet.
      <br><br>
      <code>v0.1.0</code> · <a href="kubernetes/#readme">guide</a> · <a href="kubernetes/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://www.hashicorp.com/products/vault"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-vault.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="vault/">vault</a></h3>
      HashiCorp Vault and OpenBao: secrets as your own structs, accounts of databases that are renewed and replaced before they
      end, encryption with keys that stay there, and certificates.
      <br><br>
      Logs in again by itself, and goes on with what it has while the server is away. Tested against Vault 2.2 and OpenBao 2.7; HCP
      Vault not yet.
      <br><br>
      <code>v0.1.0</code> · <a href="vault/#readme">guide</a> · <a href="vault/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://cloud.google.com/pubsub"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-pubsub.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="pubsub/">pubsub</a></h3>
      Google Cloud Pub/Sub: your own structs as messages, sending that groups by itself, order by key, filters, and a topic for
      what fails too often.
      <br><br>
      A message stays yours for as long as you work on it, and a stop finishes what was begun. Tested against Google's own
      emulator; not yet with a real Google project.
      <br><br>
      <code>v0.1.1</code> · <a href="pubsub/#readme">guide</a> · <a href="pubsub/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://etcd.io/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-etcd.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="etcd/">etcd</a></h3>
      etcd: your own structs under keys, transactions, settings in memory that stay up to date, and services that find each
      other.
      <br><br>
      <b>etcd itself refuses the write of one who lost the lock</b>, and a watch misses no change. Tried while servers were
      killed and frozen.
      <br><br>
      <code>v0.1.1</code> · <a href="etcd/#readme">guide</a> · <a href="etcd/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://supabase.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-supabase.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="supabase/">supabase</a></h3>
      Supabase: tables as your own structs, people who stay signed in, files, rooms, and rows in memory that change when the
      table does.
      <br><br>
      <b>All rows means all rows</b>: Supabase stops at 1,000 without a word, this asks for the rest. Tested against its own
      servers; not yet with a project on supabase.com.
      <br><br>
      <code>v0.1.0</code> · <a href="supabase/#readme">guide</a> · <a href="supabase/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://azure.microsoft.com/products/storage/blobs"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-azblob.svg?v=3" width="48" align="left" alt=""></a>
      <h3><a href="azblob/">azblob</a></h3>
      Azure Blob Storage: your own structs, large files, links, and locks that Azure itself guards.
      <br><br>
      <b>A file that is sent again sends only what is not there yet</b>, also after the program ended in the middle. Tested
      against Microsoft's Azurite; not yet with an account in Azure.
      <br><br>
      <code>v0.1.0</code> · <a href="azblob/#readme">guide</a> · <a href="azblob/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://temporal.io/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-temporal.svg?v=1" width="48" align="left" alt=""></a>
      <h3><a href="temporal/">temporal</a></h3>
      Temporal: functions that come to their end, whatever happens to the program that runs them.
      <br><br>
      <b>The program may change while workflows run</b>: steps are found by their names, not by their order. Tested against
      the server that Temporal gives for development; not yet with Temporal Cloud.
      <br><br>
      <code>v0.1.1</code> · <a href="temporal/#readme">guide</a> · <a href="temporal/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://cloud.google.com/storage"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-gcs.svg?v=1" width="48" align="left" alt=""></a>
      <h3><a href="gcs/">gcs</a></h3>
      Google Cloud Storage: your own structs, large files, links, and changes that nobody loses.
      <br><br>
      <b>An upload goes on where it was, also after the program was killed</b>, and checksums are compared on both ways. Tested
      against Google's own test server; of the real service only reading.
      <br><br>
      <code>v0.1.1</code> · <a href="gcs/#readme">guide</a> · <a href="gcs/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://prometheus.io/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-prometheus.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="prometheus/">prometheus</a></h3>
      Prometheus: metrics whose labels are structs, PromQL whose answers are structs too, and metrics of jobs that are over in a moment.
      <br><br>
      <b>A label with a million values does no harm</b>: what is too much is counted together. <code>/metrics</code> is written
      six times as fast as by the official library for Go.
      <br><br>
      <code>v0.1.1</code> · <a href="prometheus/#readme">guide</a> · <a href="prometheus/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://www.google.com/chrome/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-chrome.svg?v=1" width="48" align="left" alt=""></a>
      <h3><a href="chrome/">chrome</a></h3>
      Google Chrome, worked by your program as with Puppeteer or Playwright, without Node: tests of websites, what stands on their pages as structs, pictures and PDFs.
      <br><br>
      <b>An error says what stood in the way</b>: a click waits until a person could make it. No browser stays behind,
      even when your program is killed.
      <br><br>
      <code>v0.1.1</code> · <a href="chrome/#readme">guide</a> · <a href="chrome/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://www.openssh.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-ssh.svg?v=1" width="48" align="left" alt=""></a>
      <h3><a href="ssh/">ssh</a></h3>
      Other computers over SSH: commands, files over SFTP and tunnels, with your <code>~/.ssh/config</code>, known hosts and agent.
      <br><br>
      <b>A name cannot become a command</b>, and nobody ever sees half a file. Keys are agreed on with ML-KEM, as OpenSSH does since version 10.
      <br><br>
      <code>v0.1.0</code> · <a href="ssh/#readme">guide</a> · <a href="ssh/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://parquet.apache.org/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-parquet.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="parquet/">parquet</a></h3>
      Apache Parquet files as lists of your own structs: written for Pandas, DuckDB and Spark, and read from them.
      <br><br>
      <b>Only what is needed is read</b>: the columns that your struct has, and the parts that can have a fitting row. Faster into structs than the usual library for Go.
      <br><br>
      <code>v0.1.0</code> · <a href="parquet/#readme">guide</a> · <a href="parquet/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://cloud.google.com/bigquery"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-bigquery.svg?v=1" width="48" align="left" alt=""></a>
      <h3><a href="bigquery/">bigquery</a></h3>
      Google BigQuery: your own structs for rows, a limit on what a query may cost, and free loads.
      <br><br>
      <b>A lost answer never loads or changes anything twice.</b> An error in the SQL shows its place. Tested against an
      emulator and a server of our own, not yet against the real BigQuery.
      <br><br>
      <code>v0.1.0</code> · <a href="bigquery/#readme">guide</a> · <a href="bigquery/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://www.hashicorp.com/products/consul"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-consul.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="consul/">consul</a></h3>
      HashiCorp Consul: services that find each other, your own structs under keys, and locks.
      <br><br>
      <b>The healthy instances are in memory, also while Consul is away</b>, and a program that the agent forgot registers
      again. No count was lost while servers were killed and frozen.
      <br><br>
      <code>v0.1.0</code> · <a href="consul/#readme">guide</a> · <a href="consul/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://about.gitlab.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-gitlab.svg?v=1" width="48" align="left" alt=""></a>
      <h3><a href="gitlab/">gitlab</a></h3>
      GitLab: issues, merge requests, files, releases, pipelines and webhooks, there or on your own server.
      <br><br>
      <b>Several files in one commit, and nobody's change is lost.</b> Reading is tested with gitlab.com itself, all
      requests against GitLab's own description; writing at a real GitLab was not tried.
      <br><br>
      <code>v0.1.0</code> · <a href="gitlab/#readme">guide</a> · <a href="gitlab/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://www.atlassian.com/software/jira"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-jira.svg?v=1" width="48" align="left" alt=""></a>
      <h3><a href="jira/">jira</a></h3>
      Jira Cloud: search, status, your own fields, comments, links, files and webhooks, all in Markdown.
      <br><br>
      <b>Texts go to Markdown and back without losing a word.</b> Tested with 481 real texts, and reading with a real public Jira;
      writing at a real one was not tried.
      <br><br>
      <code>v0.1.1</code> · <a href="jira/#readme">guide</a> · <a href="jira/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://www.shopify.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-shopify.svg?v=1" width="48" align="left" alt=""></a>
      <h3><a href="shopify/">shopify</a></h3>
      Shopify: products, stock, orders, exports, carts for customers and webhooks, without writing GraphQL.
      <br><br>
      <b>Stock is booked exactly once, also when an answer is lost.</b> Reading was tested with a real demo shop, carts with Shopify's
      mock.shop; changing a real shop was not tried.
      <br><br>
      <code>v0.1.0</code> · <a href="shopify/#readme">guide</a> · <a href="shopify/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://wordpress.org/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-wordpress.svg?v=1" width="48" align="left" alt=""></a>
      <h3><a href="wordpress/">wordpress</a></h3>
      WordPress: posts and pages in Markdown, pictures, categories, comments, and anything else of the site's API.
      <br><br>
      <b>What you do not touch stays as it was, also what Markdown cannot say.</b> Tested with a real WordPress 7.2, whose own editor
      found all 652 examples of the CommonMark specification in order.
      <br><br>
      <code>v0.1.1</code> · <a href="wordpress/#readme">guide</a> · <a href="wordpress/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://www.cloudflare.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-cloudflare.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="cloudflare/">cloudflare</a></h3>
      Cloudflare: DNS, the cache, KV, D1, queues, Workers AI and Turnstile. It can run again and again.
      <br><br>
      <b>A lost answer changes nothing twice.</b> Tested with Cloudflare's own simulator for KV and D1, and with the real Turnstile;
      a real account was not tried.
      <br><br>
      <code>v0.1.0</code> · <a href="cloudflare/#readme">guide</a> · <a href="cloudflare/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://surrealdb.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-surrealdb.svg?v=1" width="48" align="left" alt=""></a>
      <h3><a href="surrealdb/">surrealdb</a></h3>
      SurrealDB 3 and 4: records as your structs, transactions, relations, and live queries.
      <br><br>
      <b>A broken connection never does anything twice.</b> Tested with the real server, cut before and after each step;
      SurrealDB Cloud was not tried.
      <br><br>
      <code>v0.1.1</code> · <a href="surrealdb/#readme">guide</a> · <a href="surrealdb/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://www.keycloak.org/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-keycloak.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="keycloak/">keycloak</a></h3>
      Keycloak: tokens checked without asking it each time, signing in and out, and users, groups, roles and apps.
      <br><br>
      <b>It names the traps that Keycloak passes over in silence.</b> Tested with the real Keycloak 25 and 26.8, with a login through
      its own page; LDAP and a cluster were not tried.
      <br><br>
      <code>v0.1.0</code> · <a href="keycloak/#readme">guide</a> · <a href="keycloak/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://grafana.com/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-grafana.svg?v=1" width="48" align="left" alt=""></a>
      <h3><a href="grafana/">grafana</a></h3>
      Grafana: dashboards and alerts written in Suraes, data sources, queries into your own structs, and marks for releases.
      <br><br>
      <b>Never writes over what somebody changed by hand.</b> Tested with the real Grafana 12 and 13, and an alert that fired;
      Grafana Cloud was not tried.
      <br><br>
      <code>v0.1.0</code> · <a href="grafana/#readme">guide</a> · <a href="grafana/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <a href="https://pulsar.apache.org/"><img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-pulsar.svg?v=2" width="48" align="left" alt=""></a>
      <h3><a href="pulsar/">pulsar</a></h3>
      Apache Pulsar in its own protocol: sending in order, four kinds of consumers, work with retries, reading from any place.
      <br><br>
      <b>What a broken connection interrupts is neither lost nor done twice.</b> Tested with the real Pulsar 5, killed in the
      middle of the work; a cluster of several brokers was not tried.
      <br><br>
      <code>v0.1.1</code> · <a href="pulsar/#readme">guide</a> · <a href="pulsar/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-docx.svg?v=1" width="48" align="left" alt="">
      <h3><a href="docx/">docx</a></h3>
      Word documents: templates that people write in Word, filled in with your structs, new documents out of code, and the text of any. No Word and no other package.
      <br><br>
      <b>A template that asks for something you did not give is an error that names every place.</b> Passes Microsoft's own checker;
      not yet tried in Word itself.
      <br><br>
      <code>v0.1.0</code> · <a href="docx/#readme">guide</a> · <a href="docx/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-calendar.svg?v=1" width="48" align="left" alt="">
      <h3><a href="calendar/">calendar</a></h3>
      Events that repeat, time zones and calendar files (<code>.ics</code>), read and written: what takes place this week, when somebody is free, and invitations for a mail.
      <br><br>
      <b>"Every last Friday at 9 in Berlin" stays at 9 when the clocks change.</b> The same times as Python's dateutil for 1,500 random rules;
      not yet tried in a real calendar app.
      <br><br>
      <code>v0.1.0</code> · <a href="calendar/#readme">guide</a> · <a href="calendar/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-imap.svg?v=1" width="48" align="left" alt="">
      <h3><a href="imap/">imap</a></h3>
      Reads mailboxes: each new mail as it comes, search, folders, and mails taken apart into texts, people and files. For help desks, invoices and assistants.
      <br><br>
      <b>Every mail comes once, also when the connection breaks.</b> 150 of 150 while the server was stopped four times;
      not yet tried with Gmail or Outlook.
      <br><br>
      <code>v0.1.0</code> · <a href="imap/#readme">guide</a> · <a href="imap/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-barcode.svg?v=1" width="48" align="left" alt="">
      <h3><a href="barcode/">barcode</a></h3>
      Makes QR codes, EAN, UPC, Code 128, Code 39 and ITF as SVG or PNG, and reads them out of pictures. For products, tickets, payments and stock.
      <br><br>
      <b>Reads the code on a photo that is crumpled, slanted or not sharp.</b> 25 photos that zxing-cpp cannot read;
      not yet tried with the camera of a phone.
      <br><br>
      <code>v0.1.0</code> · <a href="barcode/#readme">guide</a> · <a href="barcode/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-html.svg?v=1" width="48" align="left" alt="">
      <h3><a href="html/">html</a></h3>
      Reads any page of the web as a browser does: CSS selectors, text, Markdown for a language model, changes, and HTML from strangers made safe to show.
      <br><br>
      <b>All 3,890 page tests that browsers are tested with pass.</b> Selectors as fast as those of lexbor, a C library;
      <code>clean</code> held against 375 known attacks, but nobody else has reviewed it yet.
      <br><br>
      <code>v0.1.1</code> · <a href="html/#readme">guide</a> · <a href="html/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-ldap.svg?v=1" width="48" align="left" alt="">
      <h3><a href="ldap/">ldap</a></h3>
      Lets people sign in with the account they have at work, and finds people and groups in Active Directory, OpenLDAP and others, also in groups of groups.
      <br><br>
      <b>An empty password is never right, and what somebody types is never read as a part of a search.</b> Gives the
      same results as OpenLDAP's own tools; tried with Samba as the domain, not yet with Microsoft's own server.
      <br><br>
      <code>v0.1.0</code> · <a href="ldap/#readme">guide</a> · <a href="ldap/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-saml.svg?v=1" width="48" align="left" alt="">
      <h3><a href="saml/">saml</a></h3>
      Lets the people of a company sign in to your program with their account there (single sign-on, SAML 2.0). Who somebody
      is gets read only from the very bytes that the company signed.
      <br><br>
      <b>63 forged and wrong answers, all refused,</b> among them the eight known ways to wrap a signature. Tried with
      Keycloak in a browser, not yet with Entra, Okta or Google. No encrypted assertions yet.
      <br><br>
      <code>v0.1.0</code> · <a href="saml/#readme">guide</a> · <a href="saml/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-api.svg?v=1" width="48" align="left" alt="">
      <h3><a href="api/">api</a></h3>
      A typed client for a JSON API, as Retrofit is for Kotlin: one line for each thing the server does, with tokens that renew and requests that are tried again.
      <br><br>
      <code>v0.1.0</code> · <a href="api/#readme">guide</a> · <a href="api/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-openapi.svg?v=1" width="48" align="left" alt="">
      <h3><a href="openapi/">openapi</a></h3>
      The description of your API out of its routes, as FastAPI makes it, with a page to try them and bad requests refused.
      <br><br>
      <code>v0.1.0</code> · <a href="openapi/#readme">guide</a> · <a href="openapi/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-remote.svg?v=1" width="48" align="left" alt="">
      <h3><a href="remote/">remote</a></h3>
      Lists that come from a server page after page: loading, there, failed, and old but still shown. For apps made with <code>ui</code>.
      <br><br>
      <code>v0.1.0</code> · <a href="remote/#readme">guide</a> · <a href="remote/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-validate.svg?v=1" width="48" align="left" alt="">
      <h3><a href="validate/">validate</a></h3>
      Rules for what people type, written once: the form shows what is wrong under each field, and the server refuses the same.
      <br><br>
      <code>v0.1.0</code> · <a href="validate/#readme">guide</a> · <a href="validate/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-form.svg?v=1" width="48" align="left" alt="">
      <h3><a href="form/">form</a></h3>
      What a person fills in and sends, as one value: what is typed, what is wrong with it, and whether it is on its way.
      <br><br>
      <code>v0.1.0</code> · <a href="form/#readme">guide</a> · <a href="form/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-sql.svg?v=1" width="48" align="left" alt="">
      <h3><a href="sql/">sql</a></h3>
      SQL files that become typed functions, checked against your database before the program runs, as with sqlc and Room.
      <br><br>
      <code>v0.1.0</code> · <a href="sql/#readme">guide</a> · <a href="sql/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-config.svg?v=1" width="48" align="left" alt="">
      <h3><a href="config/">config</a></h3>
      The settings of a program, from the environment into a struct of yours. All that is missing or wrong is named at once.
      <br><br>
      <code>v0.1.0</code> · <a href="config/#readme">guide</a> · <a href="config/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-files.svg?v=1" width="48" align="left" alt="">
      <h3><a href="files/">files</a></h3>
      Files under a key: in a folder, in a bucket of S3 or in memory. The address says which, and the program stays the same.
      <br><br>
      <code>v0.1.0</code> · <a href="files/#readme">guide</a> · <a href="files/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-upload.svg?v=1" width="48" align="left" alt="">
      <h3><a href="upload/">upload</a></h3>
      Files that people send to your server: checked by what is in them, and large ones go on where the line broke.
      <br><br>
      <code>v0.1.0</code> · <a href="upload/#readme">guide</a> · <a href="upload/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-mail.svg?v=1" width="48" align="left" alt="">
      <h3><a href="mail/">mail</a></h3>
      Mails that look right: say what is in one, and it becomes HTML that mail programs show, and plain text. See them in a browser while you work.
      <br><br>
      <code>v0.1.0</code> · <a href="mail/#readme">guide</a> · <a href="mail/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-local.svg?v=1" width="48" align="left" alt="">
      <h3><a href="local/">local</a></h3>
      An app that works without a network: what the server sent is kept on the device, and what people do is sent when the line is back.
      <br><br>
      <code>v0.1.0</code> · <a href="local/#readme">guide</a> · <a href="local/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-llm.svg?v=1" width="48" align="left" alt="">
      <h3><a href="llm/">llm</a></h3>
      One way to ask a language model, whoever made it: answers as your structs, your functions as tools, and another model when one is down.
      <br><br>
      <code>v0.1.0</code> · <a href="llm/#readme">guide</a> · <a href="llm/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-rag.svg?v=1" width="48" align="left" alt="">
      <h3><a href="rag/">rag</a></h3>
      Answers questions from your own texts, with their sources, and says so when the answer is not in them.
      <br><br>
      <code>v0.1.0</code> · <a href="rag/#readme">guide</a> · <a href="rag/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-agent.svg?v=1" width="48" align="left" alt="">
      <h3><a href="agent/">agent</a></h3>
      An assistant that uses your functions: with limits, and a person who is asked before something that matters.
      <br><br>
      <code>v0.1.0</code> · <a href="agent/#readme">guide</a> · <a href="agent/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-evals.svg?v=1" width="48" align="left" alt="">
      <h3><a href="evals/">evals</a></h3>
      Tests for what a language model answers, and a build that fails when it gets worse.
      <br><br>
      <code>v0.1.0</code> · <a href="evals/#readme">guide</a> · <a href="evals/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-tokens.svg?v=1" width="48" align="left" alt="">
      <h3><a href="tokens/">tokens</a></h3>
      How many tokens a text is, counted as the model counts them, and a text cut so that it fits.
      <br><br>
      <code>v0.1.0</code> · <a href="tokens/#readme">guide</a> · <a href="tokens/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-search.svg?v=1" width="48" align="left" alt="">
      <h3><a href="search/">search</a></h3>
      Search in your own notes, products or articles without a server. It knows endings, beginnings of words and typing mistakes.
      <br><br>
      <code>v0.1.0</code> · <a href="search/#readme">guide</a> · <a href="search/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-merge.svg?v=1" width="48" align="left" alt="">
      <h3><a href="merge/">merge</a></h3>
      Texts, lists and maps that several people change at the same time, also without a connection. Reads and writes what Yjs does.
      <br><br>
      <code>v0.1.0</code> · <a href="merge/#readme">guide</a> · <a href="merge/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-protobuf.svg?v=1" width="48" align="left" alt="">
      <h3><a href="protobuf/">protobuf</a></h3>
      Protocol Buffers: <code>.proto</code> files become structs that go to bytes, to JSON and back.
      <br><br>
      <code>v0.1.0</code> · <a href="protobuf/#readme">guide</a> · <a href="protobuf/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-cbor.svg?v=1" width="48" align="left" alt="">
      <h3><a href="cbor/">cbor</a></h3>
      CBOR (RFC 8949): what JSON holds and more, in bytes. Your structs both ways, and the fixed form that is signed.
      <br><br>
      <code>v0.1.0</code> · <a href="cbor/#readme">guide</a> · <a href="cbor/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-toml.svg?v=1" width="48" align="left" alt="">
      <h3><a href="toml/">toml</a></h3>
      Reads TOML into your structs, writes them, and changes one value in a file while its notes and its order stay.
      <br><br>
      <code>v0.1.0</code> · <a href="toml/#readme">guide</a> · <a href="toml/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-schema.svg?v=1" width="48" align="left" alt="">
      <h3><a href="schema/">schema</a></h3>
      Whether a JSON document is as its JSON Schema says, and what is wrong where.
      <br><br>
      <code>v0.1.0</code> · <a href="schema/#readme">guide</a> · <a href="schema/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-feed.svg?v=1" width="48" align="left" alt="">
      <h3><a href="feed/">feed</a></h3>
      Reads and writes feeds: RSS, Atom, JSON Feed and podcasts, all as one struct.
      <br><br>
      <code>v0.1.0</code> · <a href="feed/#readme">guide</a> · <a href="feed/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-sitemap.svg?v=1" width="48" align="left" alt="">
      <h3><a href="sitemap/">sitemap</a></h3>
      Helps a site to be found: the list of its pages, <code>robots.txt</code>, and what each page says to search engines and chats.
      <br><br>
      <code>v0.1.0</code> · <a href="sitemap/#readme">guide</a> · <a href="sitemap/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-unfurl.svg?v=1" width="48" align="left" alt="">
      <h3><a href="unfurl/">unfurl</a></h3>
      The card of a link, as chats show it: title, words and picture. Made for a server that opens links which strangers send.
      <br><br>
      <code>v0.1.0</code> · <a href="unfurl/#readme">guide</a> · <a href="unfurl/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-slug.svg?v=1" width="48" align="left" alt="">
      <h3><a href="slug/">slug</a></h3>
      Addresses out of titles, in whatever script they are written: <code>/ten-ideas-for-a-rainy-day</code>.
      <br><br>
      <code>v0.1.0</code> · <a href="slug/#readme">guide</a> · <a href="slug/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-ids.svg?v=1" width="48" align="left" alt="">
      <h3><a href="ids/">ids</a></h3>
      Names for things in addresses and databases: short random ones, ones in the order of time, and numbers that do not show.
      <br><br>
      <code>v0.1.0</code> · <a href="ids/#readme">guide</a> · <a href="ids/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-semver.svg?v=1" width="48" align="left" alt="">
      <h3><a href="semver/">semver</a></h3>
      Versions such as <code>1.4.2</code>: which one is newer, which ones a range allows, and what the next one is called.
      <br><br>
      <code>v0.1.0</code> · <a href="semver/#readme">guide</a> · <a href="semver/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-texts.svg?v=1" width="48" align="left" alt="">
      <h3><a href="texts/">texts</a></h3>
      What a server says, in the language of whoever reads it: pages, mails, errors, with plurals, dates and money as each writes them.
      <br><br>
      <code>v0.1.0</code> · <a href="texts/#readme">guide</a> · <a href="texts/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-money.svg?v=1" width="48" align="left" alt="">
      <h3><a href="money/">money</a></h3>
      Amounts of money: exact, with their currency, split without losing a cent.
      <br><br>
      <code>v0.1.0</code> · <a href="money/#readme">guide</a> · <a href="money/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-countries.svg?v=1" width="48" align="left" alt="">
      <h3><a href="countries/">countries</a></h3>
      The countries of the world for a form: codes, names in 26 languages, currencies and calling codes.
      <br><br>
      <code>v0.1.0</code> · <a href="countries/#readme">guide</a> · <a href="countries/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-phone.svg?v=1" width="48" align="left" alt="">
      <h3><a href="phone/">phone</a></h3>
      Telephone numbers of all countries: read as people type them, checked, kept in one form, and shown as people know them.
      <br><br>
      <code>v0.1.0</code> · <a href="phone/#readme">guide</a> · <a href="phone/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-geo.svg?v=1" width="48" align="left" alt="">
      <h3><a href="geo/">geo</a></h3>
      How far, how large, inside or not, and what is nearest: sums with places on the earth, and GeoJSON.
      <br><br>
      <code>v0.1.0</code> · <a href="geo/#readme">guide</a> · <a href="geo/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-intake.svg?v=1" width="48" align="left" alt="">
      <h3><a href="intake/">intake</a></h3>
      Takes in the CSV or Excel list a person brings, with their own column names, and gives rows that are right and a list of what is wrong.
      <br><br>
      <code>v0.1.0</code> · <a href="intake/#readme">guide</a> · <a href="intake/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-access.svg?v=1" width="48" align="left" alt="">
      <h3><a href="access/">access</a></h3>
      Who may do what, said in one place: the server asks it, the app shows its buttons by it, and a query gives only the rows for that person.
      <br><br>
      <code>v0.1.0</code> · <a href="access/#readme">guide</a> · <a href="access/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-audit.svg?v=1" width="48" align="left" alt="">
      <h3><a href="audit/">audit</a></h3>
      Who changed what, and when: a log in PostgreSQL, written with the change itself, that shows when somebody altered it.
      <br><br>
      <code>v0.1.0</code> · <a href="audit/#readme">guide</a> · <a href="audit/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-tenant.svg?v=1" width="48" align="left" alt="">
      <h3><a href="tenant/">tenant</a></h3>
      Many customers in one database, and none sees the rows of another, also when a query forgets to ask for its own.
      <br><br>
      <code>v0.1.0</code> · <a href="tenant/#readme">guide</a> · <a href="tenant/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-once.svg?v=1" width="48" align="left" alt="">
      <h3><a href="once/">once</a></h3>
      A phone sends an order, the answer gets lost, and it sends it again. With this, the order is placed once.
      <br><br>
      <code>v0.1.0</code> · <a href="once/#readme">guide</a> · <a href="once/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-notify.svg?v=1" width="48" align="left" alt="">
      <h3><a href="notify/">notify</a></h3>
      Something happened, and people should hear of it: in the app, by mail, on their phone, each as they like it.
      <br><br>
      <code>v0.1.0</code> · <a href="notify/#readme">guide</a> · <a href="notify/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-flags.svg?v=1" width="48" align="left" alt="">
      <h3><a href="flags/">flags</a></h3>
      A new thing for a few people first, then for more, and off again at once when it goes wrong: without a release.
      <br><br>
      <code>v0.1.0</code> · <a href="flags/#readme">guide</a> · <a href="flags/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-health.svg?v=1" width="48" align="left" alt="">
      <h3><a href="health/">health</a></h3>
      What the host of a server asks it: are you alive, can you work, and please stop. A new version then goes out without a lost request.
      <br><br>
      <code>v0.1.0</code> · <a href="health/#readme">guide</a> · <a href="health/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-secure.svg?v=1" width="48" align="left" alt="">
      <h3><a href="secure/">secure</a></h3>
      Header fields that make browsers protect the people who use your site: only your scripts run, and nobody shows it inside theirs.
      <br><br>
      <code>v0.1.0</code> · <a href="secure/#readme">guide</a> · <a href="secure/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-human.svg?v=1" width="48" align="left" alt="">
      <h3><a href="human/">human</a></h3>
      Keeps robots from sending your forms, without pictures to click and without asking another company.
      <br><br>
      <code>v0.1.0</code> · <a href="human/#readme">guide</a> · <a href="human/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-seal.svg?v=1" width="48" align="left" alt="">
      <h3><a href="seal/">seal</a></h3>
      Texts, files and columns of a table that only the right people can read, with keys that can be changed.
      <br><br>
      <code>v0.1.0</code> · <a href="seal/#readme">guide</a> · <a href="seal/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-strength.svg?v=1" width="48" align="left" alt="">
      <h3><a href="strength/">strength</a></h3>
      How long a password holds against somebody who guesses, why, and what would make it better.
      <br><br>
      <code>v0.1.0</code> · <a href="strength/#readme">guide</a> · <a href="strength/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-retry.svg?v=1" width="48" align="left" alt="">
      <h3><a href="retry/">retry</a></h3>
      What failed is tried again: after pauses that grow, within a time, and not at all while a service is down.
      <br><br>
      <code>v0.1.0</code> · <a href="retry/#readme">guide</a> · <a href="retry/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-parallel.svg?v=1" width="48" align="left" alt="">
      <h3><a href="parallel/">parallel</a></h3>
      Work that waits for others, such as downloads: several at a time and not more, the urgent one first, none twice.
      <br><br>
      <code>v0.1.0</code> · <a href="parallel/#readme">guide</a> · <a href="parallel/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-pretend.svg?v=1" width="48" align="left" alt="">
      <h3><a href="pretend/">pretend</a></h3>
      A pretend HTTP server for tests. It answers as your test says, also slowly, wrongly or not at all.
      <br><br>
      <code>v0.1.0</code> · <a href="pretend/#readme">guide</a> · <a href="pretend/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-fake.svg?v=1" width="48" align="left" alt="">
      <h3><a href="fake/">fake</a></h3>
      Made-up people, places, texts, times and pictures for tests and demos. The same seed always gives the same things.
      <br><br>
      <code>v0.1.0</code> · <a href="fake/#readme">guide</a> · <a href="fake/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-property.svg?v=1" width="48" align="left" alt="">
      <h3><a href="property/">property</a></h3>
      Tests with values nobody thought of: you say what has to hold for all of them, and get the simplest one for which it does not.
      <br><br>
      <code>v0.1.0</code> · <a href="property/#readme">guide</a> · <a href="property/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-pressure.svg?v=1" width="48" align="left" alt="">
      <h3><a href="pressure/">pressure</a></h3>
      Many people using your server at once: how long it takes them, and what goes wrong.
      <br><br>
      <code>v0.1.0</code> · <a href="pressure/#readme">guide</a> · <a href="pressure/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-terminal.svg?v=1" width="48" align="left" alt="">
      <h3><a href="terminal/">terminal</a></h3>
      For programs that people use in a terminal: colours, questions, tables, and a sign that work goes on. Quiet when nobody looks.
      <br><br>
      <code>v0.1.0</code> · <a href="terminal/#readme">guide</a> · <a href="terminal/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-updates.svg?v=1" width="48" align="left" alt="">
      <h3><a href="updates/">updates</a></h3>
      New versions for a program on a computer: found, checked, put in place, and the version before is back when the new one does not start.
      <br><br>
      <code>v0.1.0</code> · <a href="updates/#readme">guide</a> · <a href="updates/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-discover.svg?v=1" width="48" align="left" alt="">
      <h3><a href="discover/">discover</a></h3>
      Programs in the same network find each other, with no address typed in. It speaks what others call Bonjour or mDNS.
      <br><br>
      <code>v0.1.0</code> · <a href="discover/#readme">guide</a> · <a href="discover/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-diff.svg?v=1" width="48" align="left" alt="">
      <h3><a href="diff/">diff</a></h3>
      What changed between two texts, lists or values; patches; and two changed copies made into one.
      <br><br>
      <code>v0.1.0</code> · <a href="diff/#readme">guide</a> · <a href="diff/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-undo.svg?v=1" width="48" align="left" alt="">
      <h3><a href="undo/">undo</a></h3>
      Steps back and forward for any value: a document, a drawing, a form. It knows which changes belong together.
      <br><br>
      <code>v0.1.0</code> · <a href="undo/#readme">guide</a> · <a href="undo/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-highlight.svg?v=1" width="48" align="left" alt="">
      <h3><a href="highlight/">highlight</a></h3>
      Colours code for a web page, an e-mail or a PDF, on the server. No script goes to the reader.
      <br><br>
      <code>v0.1.0</code> · <a href="highlight/#readme">guide</a> · <a href="highlight/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-math.svg?v=1" width="48" align="left" alt="">
      <h3><a href="math/">math</a></h3>
      Formulas written in LaTeX: a view for apps, SVG pictures and MathML for pages, and plain text.
      <br><br>
      <code>v0.1.0</code> · <a href="math/#readme">guide</a> · <a href="math/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-chart.svg?v=1" width="48" align="left" alt="">
      <h3><a href="chart/">chart</a></h3>
      Charts as pictures without a screen or a browser: for a mail, a PDF, a report or a page made on a server.
      <br><br>
      <code>v0.1.0</code> · <a href="chart/#readme">guide</a> · <a href="chart/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-diagram.svg?v=1" width="48" align="left" alt="">
      <h3><a href="diagram/">diagram</a></h3>
      Drawings out of a few lines of text: flow charts, sequence and class drawings, placed by themselves.
      <br><br>
      <code>v0.1.0</code> · <a href="diagram/#readme">guide</a> · <a href="diagram/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-nodes.svg?v=1" width="48" align="left" alt="">
      <h3><a href="nodes/">nodes</a></h3>
      Boxes with lines between them, to move and to join: for workflows, mind maps or drawings of a database. For apps made with <code>ui</code>.
      <br><br>
      <code>v0.1.0</code> · <a href="nodes/#readme">guide</a> · <a href="nodes/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-grid.svg?v=1" width="48" align="left" alt="">
      <h3><a href="grid/">grid</a></h3>
      A table that people work in: thousands of rows, columns they order, move and widen, cells they change. For apps made with <code>ui</code>.
      <br><br>
      <code>v0.1.0</code> · <a href="grid/#readme">guide</a> · <a href="grid/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-editor.svg?v=1" width="48" align="left" alt="">
      <h3><a href="editor/">editor</a></h3>
      A field for notes, posts and comments, where the text looks as it will be read. For apps made with <code>ui</code>.
      <br><br>
      <code>v0.1.0</code> · <a href="editor/#readme">guide</a> · <a href="editor/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-emoji.svg?v=1" width="48" align="left" alt="">
      <h3><a href="emoji/">emoji</a></h3>
      A picker of emoji with a search in the language of the app, those used last, and the tone of the skin. For apps made with <code>ui</code>.
      <br><br>
      <code>v0.1.0</code> · <a href="emoji/#readme">guide</a> · <a href="emoji/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-maps.svg?v=1" width="48" align="left" alt="">
      <h3><a href="maps/">maps</a></h3>
      A map drawn by the app itself: pins, routes, areas and where I am, without a map library of the phone. For apps made with <code>ui</code>.
      <br><br>
      <code>v0.1.0</code> · <a href="maps/#readme">guide</a> · <a href="maps/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-crop.svg?v=1" width="48" align="left" alt="">
      <h3><a href="crop/">crop</a></h3>
      Lets people choose which part of a picture is kept: a round face, a wide picture, a photo of a receipt. For apps made with <code>ui</code>.
      <br><br>
      <code>v0.1.0</code> · <a href="crop/#readme">guide</a> · <a href="crop/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-signature.svg?v=1" width="48" align="left" alt="">
      <h3><a href="signature/">signature</a></h3>
      A place to sign with a finger, a pen or the mouse, and the signature as SVG or PNG. For apps made with <code>ui</code>.
      <br><br>
      <code>v0.1.0</code> · <a href="signature/#readme">guide</a> · <a href="signature/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-wave.svg?v=1" width="48" align="left" alt="">
      <h3><a href="wave/">wave</a></h3>
      Shows a sound as bars: a voice message that is played from where it is touched, and a recording while it goes on. For apps made with <code>ui</code>.
      <br><br>
      <code>v0.1.0</code> · <a href="wave/#readme">guide</a> · <a href="wave/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-tags.svg?v=1" width="48" align="left" alt="">
      <h3><a href="tags/">tags</a></h3>
      Reads what a sound file says about itself: title, artist, album, cover and length. MP3, M4A, FLAC, Ogg Vorbis and Opus.
      <br><br>
      <code>v0.1.0</code> · <a href="tags/#readme">guide</a> · <a href="tags/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-blur.svg?v=1" width="48" align="left" alt="">
      <h3><a href="blur/">blur</a></h3>
      A picture in about 25 bytes: sent with a list, and shown blurred in its place until the real one is there.
      <br><br>
      <code>v0.1.0</code> · <a href="blur/#readme">guide</a> · <a href="blur/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-pdfview.svg?v=1" width="48" align="left" alt="">
      <h3><a href="pdfview/">pdfview</a></h3>
      Reads PDF files: what their pages say, pictures of them, and a view for apps made with <code>ui</code>.
      <br><br>
      <code>v0.1.0</code> · <a href="pdfview/#readme">guide</a> · <a href="pdfview/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-epub.svg?v=1" width="48" align="left" alt="">
      <h3><a href="epub/">epub</a></h3>
      Books in EPUB: read them, show them in an app made with <code>ui</code>, and make your own.
      <br><br>
      <code>v0.1.0</code> · <a href="epub/#readme">guide</a> · <a href="epub/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-pptx.svg?v=1" width="48" align="left" alt="">
      <h3><a href="pptx/">pptx</a></h3>
      PowerPoint decks made out of titles, lists, tables and pictures, and the text of any deck.
      <br><br>
      <code>v0.1.0</code> · <a href="pptx/#readme">guide</a> · <a href="pptx/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-vector.svg?v=1" width="48" align="left" alt="">
      <h3><a href="vector/">vector</a></h3>
      Paths of lines and curves: drawn, measured, stroked, and combined with each other while curves stay curves.
      <br><br>
      <code>v0.1.0</code> · <a href="vector/#readme">guide</a> · <a href="vector/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-scene.svg?v=1" width="48" align="left" alt="">
      <h3><a href="scene/">scene</a></h3>
      Draws shapes, gradients, pictures and layers of them on all cores and without a GPU, and only what changed.
      <br><br>
      <code>v0.1.0</code> · <a href="scene/#readme">guide</a> · <a href="scene/CHANGELOG.md">changes</a>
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

`suraes add` picks the newest release that works with your Suraes (`suraes add redis@0.3.0`
picks one), and pins it in `suraes.toml`. Adding by name needs Suraes 0.4; with Suraes 0.3,
give the source of a release made for it: `suraes add redis --git https://github.com/ilhamelmujib/suraes-packages.git --tag redis-v0.2.1 --dir redis`
(each package's CHANGELOG says which Suraes it needs).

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
it, written and checked by the Suraes project to the same rules as the standard library.

## Rules every package follows

- **Layout:** `suraes.toml` (with the Suraes versions it was checked with:
  `suraes = ">=0.4, <0.5"`; a package for Suraes 0.3 writes `>=0.3`, since 0.3 reads no bound),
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
- **Pure Suraes first:** a protocol is written in Suraes; a C library only when
  rewriting it makes no sense, and then loaded from the system.
- **Dependencies:** the standard library and other official packages only.
- **Versions:** semver per package, tags `<name>-v<version>` (`redis-v0.2.0`); `0.x`
  until the API has had a real user. A patch release never breaks code; a change that
  does needs a new minor version and a `### Breaking` entry in the package's CHANGELOG,
  with how to move. When a new Suraes minor comes out, every package is tested with it
  (Suraes's own CI runs them with each `-dev` build) and released again with its bound
  raised.

`sh .ci/check.sh [package…]` runs the checks the CI runs: formatting, tests (live tests
read a server's address from the environment, as `REDIS_ADDR` and `PG_URL`), the README's `suraes
add` line, and every example built from a new project that adds the package.

`python3 assets/make_assets.py` redraws the banners and charts in `assets/`;
`python3 assets/make_glyph_icons.py` the icons of the packages without a brand mark of their own.

## License

Apache 2.0 (`LICENSE`).

<sub>Postgres, PostgreSQL and the Slonik Logo are trademarks or registered trademarks of the PostgreSQL Community Association of Canada. MySQL is a registered trademark of Oracle and/or its affiliates. Redis is a registered trademark of Redis Ltd. Any rights therein are reserved to Redis Ltd. SQLite is a trademark of Hipp, Wyrick & Company, Inc. MongoDB® is a registered trademark of MongoDB, Inc. Supabase and the Supabase logo are trademarks of Supabase Inc. SurrealDB is a trademark of SurrealDB Ltd. Elasticsearch is a trademark of elasticsearch B.V., registered in the U.S. and in other countries. Meilisearch is a trademark of Meili SAS. ClickHouse is a registered trademark of ClickHouse, Inc. InfluxDB is a trademark owned by InfluxData, which is not affiliated with, and does not endorse, these packages. Neo4j® and Cypher® are trademarks of Neo4j, Inc. Qdrant is a trademark of Qdrant Solutions GmbH. Docker and the Docker logo are trademarks or registered trademarks of Docker, Inc. in the United States and/or other countries. Temporal is a trademark of Temporal Technologies Inc. Grafana is a trademark of Grafana Labs. RabbitMQ is a trademark of Broadcom, Inc. in the U.S. and other countries. MQTT is an OASIS standard; its name and logo belong to their owner. OpenSSH and its fish Puffy belong to the OpenBSD project. OpenAI and GPT are trademarks of OpenAI. Claude and Anthropic are trademarks of Anthropic PBC. Hugging Face is a trademark of Hugging Face, Inc. Ollama is a trademark of Ollama Inc. Sentry is a registered trademark of Functional Software, Inc. Stripe is a trademark of Stripe, LLC. Shopify is a trademark of Shopify Inc. WordPress® is a registered trademark of the WordPress Foundation. Cloudflare, the Cloudflare logo, and Cloudflare Workers are trademarks and/or registered trademarks of Cloudflare, Inc. in the United States and other jurisdictions. Telegram is a trademark of Telegram FZ-LLC. Slack is a trademark of Slack Technologies, LLC, a Salesforce company. Discord is a trademark of Discord Inc. WhatsApp is a trademark of WhatsApp LLC. Notion is a trademark of Notion Labs, Inc. GitHub and the GitHub logos are trademarks of GitHub, Inc. GitLab is a registered trademark of GitLab Inc. Jira is a trademark of Atlassian. Apache, Apache Kafka, Apache Cassandra, Apache Parquet and Apache Pulsar are either registered trademarks or trademarks of the Apache Software Foundation in the United States and/or other countries. Kubernetes®, gRPC® and Model Context Protocol® are registered trademarks of LF Projects, LLC. etcd, Prometheus, NATS, OpenTelemetry, Keycloak, OpenBao and OpenSearch are trademarks of The Linux Foundation or its projects. Microsoft, Azure, Excel, SQL Server and Word are trademarks of the Microsoft group of companies. Amazon Web Services, AWS, Amazon DynamoDB and Amazon S3 are trademarks of Amazon.com, Inc. or its affiliates. Google Cloud, BigQuery, Cloud Firestore, Firebase, Gemini, Google Chrome, Google Cloud Pub/Sub, Google Cloud Storage and Google Sheets are trademarks of Google LLC. Consul and Vault are trademarks of HashiCorp. ScyllaDB is a trademark of ScyllaDB, Inc. All other names and logos belong to their owners. These packages are independent: they are not made by, affiliated with, endorsed or sponsored by any of these owners. Names and logos are shown only to say what each package talks to. The Suraes logo belongs to the
Suraes project.</sub>
