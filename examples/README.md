<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-examples-dark.svg?v=4">
  <img alt="Suraes examples: real projects, built with Suraes" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-examples-light.svg?v=4" width="100%">
</picture>
</p>

<p align="center">
  <img alt="projects" src="https://img.shields.io/badge/projects-11-9fbab4?style=flat-square">
  <img alt="recipes" src="https://img.shields.io/badge/recipes-60-0e1512?style=flat-square">
  <img alt="checked by CI" src="https://img.shields.io/badge/checked%20by-CI-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

<h3 align="center">Real projects, not snippets.</h3>

<p align="center">
  Eleven projects, from a first web app to a multi-tenant AI helpdesk, and a cookbook with a<br>
  short recipe for every common task. Each one is formatted, compiled, tested and run by CI.
</p>

<p align="center">
  <a href="#projects">Projects</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#project-layout">Project layout</a> ·
  <a href="#cookbook">Cookbook</a> ·
  <a href="#servers-for-trying-things">Servers</a>
</p>

## Projects

The projects form a ladder. Start at the top and climb as far as you need: each one adds
a few ideas to the one before.

| | Project | What it is | What it shows | Packages |
|---|---|---|---|---|
| 0 | [**hello**](hello) | Your first web app | One app, two routes, tests that need no port | web |
| 1 | [**uptime**](uptime) | A CLI uptime monitor | Subcommands, YAML config, parallel checks, history in SQLite, email alerts when a status changes, exit codes for cron and CI | yaml, sqlite, smtp |
| 2 | [**notes-service**](notes-service) | A complete REST API | Accounts, JWT, SQLite or PostgreSQL behind one interface, Redis cache, idempotency keys, migrations, a layout to copy | web, jwt, sqlite, postgres, redis, yaml |
| 3 | [**docs-qa**](docs-qa) | Questions and answers over your documents (RAG) | pgvector, hybrid search, answers streamed over SSE, an eval set, a fake LLM so it runs without an API key | web, postgres, openai |
| 3 | [**payments-webhook**](payments-webhook) | A payment webhook receiver | Standard Webhooks signatures, idempotent against retries and concurrent deliveries, an order state machine, a transactional outbox to NATS JetStream, retries and dead letters | web, postgres, nats |
| 3 | [**shop-mcp**](shop-mcp) | An MCP server for an online shop | Tools, resources and prompts, over stdio (Claude Code) and HTTP | mcp, sqlite |
| 4 | [**helpdesk**](helpdesk) | **The flagship:** a multi-tenant helpdesk with AI reply drafts | A modular monolith with everything below | web, websocket, postgres, redis, jwt, openai, smtp, s3, image, mcp |
| 4 | [**helpdesk-api**](helpdesk-api) | The helpdesk's API written once: its types and a typed client, used by the server and the app | One set of types on both ends of HTTP; a client with a swappable transport | (std.http, std.json) |
| 4 | [**helpdesk-mobile**](helpdesk-mobile) | The helpdesk's agent inbox as an iOS and Android app | Screens and a navigator, network calls off the UI thread, a password field, one codebase for iOS, Android and macOS | ui |
| 4 | [**voice-feed**](voice-feed) | A feed of voice notes as an iOS, Android and Mac app, with its server | An app in layers, each a package; a store with a pure reducer per screen; sign-in through the browser, recording, camera, gallery, video, live comments, a feed that is there offline; one test through app and server | ui, web, websocket, oauth, sqlite |
| 4 | [**ide**](ide) | An editor for Suraes projects, as a Mac app | A language server as a child process, completion, rename, files that save themselves, running and testing a project, menus, all with a pure reducer | ui |

What **helpdesk** puts together:

- **Tenancy and security:** PostgreSQL row-level security, JWT with roles.
- **Real time:** live updates over WebSocket, fanned out through Redis across instances.
- **AI:** a knowledge base per tenant (pgvector + hybrid search); reply drafts streamed over SSE and sent only by a human; an eval set; an AI assistant over MCP.
- **Background work:** a job queue in PostgreSQL (outbox, retries, leases) with workers; email over SMTP; image attachments in a folder or S3, with thumbnails.
- **Operations:** Docker + Caddy with several instances, a load test, and `serve`, `worker`, `migrate`, `seed`, `token`, `mcp` and `load` subcommands.

## Quick start

```sh
git clone https://github.com/ilhamelmujib/suraes-packages
cd suraes-packages/examples/hello
suraes run                    # http://127.0.0.1:8080
suraes test
```

Every project works the same way: `suraes run`, `suraes test`, and a `smoke.sh` that runs
it as a user would. Projects that need a database start without one where they can
(SQLite, a fake LLM), and their README says how to point them at the real thing. The
examples need **Suraes 0.5** or newer (voice-feed and ide need 0.7).

## Project layout

Every project follows the same few rules, so once you have read one you can find your way
around all of them. A server is built as
[How to structure a server](https://github.com/ilhamelmujib/suraes/blob/main/docs/server-structure.md) says,
an app with screens as [ui's guide to state](../ui/STATE.md) says. A small one is flat:

```
my-app/
├── suraes.toml          name, Suraes version, dependencies
├── src/
│   ├── main.sur         reads config, wires things together, picks a subcommand; no logic
│   ├── app.sur          routes or commands: thin, they call the modules below
│   ├── <feature>.sur    the domain: plain functions and types, no I/O where it can be avoided
│   └── repository.sur   all the SQL
├── migrations/          numbered SQL files, applied at start or with `migrate`
├── tests/               unit tests of the domain, plus end-to-end tests over the app,
│                        and the helpers they share (`tests/support.sur`); src/ cannot see them
└── smoke.sh             builds and runs the real binary, as CI does
```

- **Start flat.** One module per feature in `src/`. Add folders only when a feature grows
  past a few files: [notes-service](notes-service) has `accounts/` and `notes/`, each with its
  `routes`, `service`, `repository` and `model`, and [helpdesk](helpdesk) does the same at full size
  (`src/modules/<feature>/` and `src/platform/`).
- **Keep I/O at the edges.** Decisions are pure functions that are easy to test
  (`uptime`'s status transitions, `payments-webhook`'s order state machine); the database,
  the network and the clock are passed in.
- **Test without servers first.** Handlers are tested by calling the app directly, with
  no port; a fake LLM and SQLite stand in for the real services. Tests against PostgreSQL,
  Redis or NATS run when their URL is set.
- **Make the second delivery harmless.** Webhooks, jobs and API calls with an idempotency
  key can be repeated without effect: a unique key in the database decides.
- **Config from the environment,** with defaults that work on a laptop.

## Cookbook

Short recipes live in each package, in its `examples/` folder. Every file is a complete
program, and its first comment says what it shows and how to run it. Run them from the
package's folder:

```sh
cd postgres
suraes run examples/todos.sur -- "write the docs"
```

Recipes import the package as its users do (`import pkg.postgres`). CI builds every
recipe the way a new project would after `suraes add <package>`.

### Web and APIs

| Recipe | File | Needs |
|---|---|---|
| In-memory JSON API: routes, middleware, CORS, static files | [web/examples/notes.sur](../web/examples/notes.sur) | — |
| Server-sent events: a page that receives the time every second | [web/examples/events.sur](../web/examples/events.sur) | — |
| WebSocket server (echo) | [websocket/examples/echo_server.sur](../websocket/examples/echo_server.sur) | — |
| WebSocket client | [websocket/examples/echo_client.sur](../websocket/examples/echo_client.sur) | the server above |
| gRPC server and client: unary, streams, metadata, deadlines | [grpc/examples/greeter.sur](../grpc/examples/greeter.sur) | — |
| Suraes code from a `.proto` file | [grpc/examples/generate.sur](../grpc/examples/generate.sur) | — |

### Auth and config

| Recipe | File | Needs |
|---|---|---|
| HS256 login tokens: issue at login, check on every request | [jwt/examples/hs256_login.sur](../jwt/examples/hs256_login.sur) | — |
| RS256 with JWKS: the private key stays with the issuer | [jwt/examples/rs256_jwks.sur](../jwt/examples/rs256_jwks.sur) | — |
| Verify Auth0, Keycloak, Cognito or Google tokens through JWKS | [jwt/examples/jwks_client.sur](../jwt/examples/jwks_client.sur) | internet |
| YAML config into a struct, and back | [yaml/examples/config.sur](../yaml/examples/config.sur) | — |
| YAML without a struct; several documents in one file | [yaml/examples/values.sur](../yaml/examples/values.sur) | — |

### Databases

| Recipe | File | Needs |
|---|---|---|
| A to-do list in a file: migrations, `add`/`list`/`done` commands | [sqlite/examples/todo.sur](../sqlite/examples/todo.sur) | — |
| 200,000 rows in one transaction | [sqlite/examples/bulk.sur](../sqlite/examples/bulk.sur) | — |
| Suraes functions called from SQL | [sqlite/examples/functions.sur](../sqlite/examples/functions.sur) | — |
| A pool: one writer, many readers (WAL) | [sqlite/examples/workers.sur](../sqlite/examples/workers.sur) | — |
| To-dos with migrations and transactions | [postgres/examples/todos.sur](../postgres/examples/todos.sur) | PostgreSQL |
| COPY 100,000 rows, pipelines, a slow-query log | [postgres/examples/bulk.sur](../postgres/examples/bulk.sur) | PostgreSQL |
| A connection pool shared by many tasks | [postgres/examples/workers.sur](../postgres/examples/workers.sur) | PostgreSQL |
| To-dos with migrations and transactions | [mysql/examples/todos.sur](../mysql/examples/todos.sur) | MySQL |
| LOAD DATA 100,000 rows, pipelines, a slow-query log | [mysql/examples/bulk.sur](../mysql/examples/bulk.sur) | MySQL |
| A connection pool shared by many tasks | [mysql/examples/workers.sur](../mysql/examples/workers.sur) | MySQL |
| Insert, find, update, count | [mongodb/examples/quickstart.sur](../mongodb/examples/quickstart.sur) | MongoDB |
| Documents as structs (`@derive(Json)`) | [mongodb/examples/typed.sur](../mongodb/examples/typed.sur) | MongoDB |
| Transactions and bulk writes | [mongodb/examples/transfer.sur](../mongodb/examples/transfer.sur) | MongoDB (replica set) |
| Counters, lists and expiring keys | [redis/examples/visits.sur](../redis/examples/visits.sur) | Redis |
| A job queue with blocking pops | [redis/examples/queue.sur](../redis/examples/queue.sur) | Redis |

### Messaging and queues

| Recipe | File | Needs |
|---|---|---|
| Publish/subscribe | [nats/examples/pubsub.sur](../nats/examples/pubsub.sur) | NATS |
| A request/reply service with a queue group | [nats/examples/service.sur](../nats/examples/service.sur) | NATS |
| JetStream: streams, pull consumers, key-value | [nats/examples/jetstream.sur](../nats/examples/jetstream.sur) | NATS (`-js`) |
| Publish/subscribe through a topic exchange | [amqp/examples/pubsub.sur](../amqp/examples/pubsub.sur) | RabbitMQ |
| A work queue: durable queue, publisher confirms, acks | [amqp/examples/workqueue.sur](../amqp/examples/workqueue.sur) | RabbitMQ |
| RPC with direct reply-to | [amqp/examples/rpc.sur](../amqp/examples/rpc.sur) | RabbitMQ |
| Publish/subscribe with wildcards | [mqtt/examples/pubsub.sur](../mqtt/examples/pubsub.sur) | MQTT |
| QoS 0, 1 and 2 | [mqtt/examples/qos.sur](../mqtt/examples/qos.sur) | MQTT |
| MQTT 5.0 request/response | [mqtt/examples/request.sur](../mqtt/examples/request.sur) | MQTT |
| Last will, persistent sessions, reconnecting | [mqtt/examples/session.sur](../mqtt/examples/session.sur) | MQTT |
| MQTT over WebSocket and TLS | [mqtt/examples/websocket.sur](../mqtt/examples/websocket.sur) | MQTT (`ws://`) |

### Files, images and email

| Recipe | File | Needs |
|---|---|---|
| Upload a file to a bucket, then share a temporary link | [s3/examples/backup.sur](../s3/examples/backup.sur) | S3 |
| Browse a bucket like folders | [s3/examples/browse.sur](../s3/examples/browse.sur) | S3 |
| Safe concurrent updates with If-Match | [s3/examples/conditional.sur](../s3/examples/conditional.sur) | S3 |
| Photo thumbnails | [image/examples/thumbnail.sur](../image/examples/thumbnail.sur) | — |
| Convert between formats (PNG, JPEG, …) | [image/examples/convert.sur](../image/examples/convert.sur) | — |
| Draw pixels directly | [image/examples/draw.sur](../image/examples/draw.sur) | — |
| An image as a tensor for a vision model | [image/examples/tensor.sur](../image/examples/tensor.sur) | — |
| Send a text and HTML email | [smtp/examples/send.sur](../smtp/examples/send.sur) | SMTP |
| Attachments and images in the HTML body | [smtp/examples/attachments.sur](../smtp/examples/attachments.sur) | SMTP |
| Many emails from several tasks through a pool | [smtp/examples/bulk.sur](../smtp/examples/bulk.sur) | SMTP |
| Reading SMTP errors | [smtp/examples/errors.sur](../smtp/examples/errors.sur) | SMTP |

### AI

| Recipe | File | Needs |
|---|---|---|
| No network and no key: a mock server, for tests too | [openai/examples/mock.sur](../openai/examples/mock.sur) | — |
| One question to a model (OpenAI or a local server) | [openai/examples/chat.sur](../openai/examples/chat.sur) | an API key or a local server |
| Streamed answers | [openai/examples/stream.sur](../openai/examples/stream.sur) | an API key or a local server |
| JSON that fits a struct | [openai/examples/structured.sur](../openai/examples/structured.sur) | an API key or a local server |
| Tool calling: ask, call a function, answer | [openai/examples/tools.sur](../openai/examples/tools.sur) | an API key or a local server |
| Embeddings and cosine similarity | [openai/examples/embeddings.sur](../openai/examples/embeddings.sur) | an API key or a local server |
| An MCP server over stdio for Claude Code and other clients | [mcp/examples/weather.sur](../mcp/examples/weather.sur) | — |
| An MCP server over Streamable HTTP: progress, cancellation | [mcp/examples/http_server.sur](../mcp/examples/http_server.sur) | — |
| An MCP client: list the tools, call one | [mcp/examples/client.sur](../mcp/examples/client.sur) | an MCP server |
| Download model files from Hugging Face into the cache | [hf/examples/download.sur](../hf/examples/download.sur) | internet |
| A repository snapshot without the weights; safetensors headers | [hf/examples/snapshot.sur](../hf/examples/snapshot.sur) | internet |
| What is in the Hugging Face cache | [hf/examples/cache.sur](../hf/examples/cache.sur) | — |

## Servers for trying things

Recipes and projects that need a server use the usual local address when no URL is given.
[`compose.yaml`](compose.yaml) starts each of them at that address. Start only what you
use:

```sh
docker compose -f examples/compose.yaml up -d postgres redis
docker compose -f examples/compose.yaml down
```

| Server | Compose service | Default address |
|---|---|---|
| PostgreSQL (+ pgvector) | `postgres` | `postgres://postgres@127.0.0.1:5432/postgres` |
| MySQL | `mysql` | `mysql://root@127.0.0.1:3306/test` |
| Redis | `redis` | `127.0.0.1:6379` |
| MongoDB | `mongodb` | `mongodb://127.0.0.1:27017` (replica set `rs0`) |
| NATS + JetStream | `nats` | `nats://127.0.0.1:4222` |
| MQTT | `mqtt` | `mqtt://127.0.0.1:1883`, `ws://127.0.0.1:9001` |
| RabbitMQ | `rabbitmq` | `amqp://guest:guest@127.0.0.1:5672/` |
| S3 (SeaweedFS) | `s3` | `S3_ENDPOINT=http://127.0.0.1:9000 AWS_ACCESS_KEY_ID=minio AWS_SECRET_ACCESS_KEY=minio123` |
| SMTP (Mailpit) | `mailpit` | `smtp://127.0.0.1:1025`; mail shows up at http://127.0.0.1:8025 |

S3 needs `S3_ENDPOINT`; without it, the recipes talk to AWS S3.

## How the examples are checked

On every change, CI runs [`.ci/examples.sh`](../.ci/examples.sh) over each project (and
each package of a project that has several):
`suraes fmt --check`, `suraes check`, `suraes test`, and `smoke.sh`, which builds the
binary and drives it like a user would (HTTP requests, CLI commands, an MCP session). With
PostgreSQL, Redis and NATS (with JetStream) available, the tests that need them run, and
`smoke.sh services` runs again against them. Every recipe
is built the way a fresh project would build it.

## Adding a recipe

Write one file in `<package>/examples/`: a complete program whose first comment says what
it shows and how to run it. Use the default addresses from the table above, and add a row
here.
