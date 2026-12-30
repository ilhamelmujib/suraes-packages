# helpdesk

A multi-tenant helpdesk with AI reply drafts: a shared inbox for the support team of an online shop. It is the **flagship example** of this repository: one complete application, with the structure, patterns, and tests we recommend for a production service.

- Each company (*tenant*) signs up, then adds agents.
- Customers write through a chat widget on that company's site.
- Agents reply from the shared inbox.
- Messages appear on both sides instantly over WebSocket.
- Each tenant has a knowledge base (articles). From those articles, AI writes a reply **draft** that is streamed to the agent. The agent reads and edits it before sending. The widget also shows relevant articles before the customer starts a chat.
- An agent's reply is emailed to a customer who has left the page, with a link back to the conversation. Customers and agents can send images, and a *worker* makes the thumbnails in the background.
- One tenant's data is never visible to another. This is enforced in two layers: filters in the queries and PostgreSQL *row-level security*.

Packages used: [`web`](../../web), [`websocket`](../../websocket), [`postgres`](../../postgres) with pgvector, [`redis`](../../redis), [`jwt`](../../jwt), [`openai`](../../openai), [`smtp`](../../smtp), [`s3`](../../s3), [`image`](../../image), and [`mcp`](../../mcp).

- Needs **Suraes 0.4 or newer** and **PostgreSQL with pgvector**. Redis is optional.
- **Runs without an API key.** The default mode uses a deterministic fake model.
- It follows the four versions of the flagship plan:
  - v1: accounts, conversations, live updates;
  - v2: knowledge base and AI drafts;
  - v3: worker, email, attachments;
  - v4: AI assistant over MCP, deploy with Docker + Caddy, load test.
- For learning and demos. Before using it for real data, read [Deliberate limits](#deliberate-limits).

## Run it

```sh
docker compose -f ../compose.yaml up -d postgres redis    # image pgvector/pgvector:pg17
export HELPDESK_DATABASE_URL=postgres://postgres@127.0.0.1:5432/postgres
export HELPDESK_JWT_SECRET=replace-with-a-secret-of-at-least-32-characters

suraes run -- migrate     # tables and policies; safe to run many times
suraes run -- seed        # demo tenant "Example Shop" + 4 articles from seed/articles
suraes run                # = serve (with the worker inside)
```

- Agent inbox: http://127.0.0.1:8080. Sign in as `ana@shop.test` with password `secret123`.
- Shop page with the widget: http://127.0.0.1:8080/widget.html?key=demo.
- Open both side by side, then send a message from the widget, for example *"How many days after delivery can I return it?"*. In the inbox, click **AI draft**.

With a real model:

```sh
HELPDESK_LLM=openai OPENAI_API_KEY=sk-… suraes run -- seed
HELPDESK_LLM=openai OPENAI_API_KEY=sk-… suraes run
```

Vectors from the fake model and from a real model cannot be mixed. If you switch models, start from an empty database, or write the articles again. Other servers that speak the OpenAI API work too (Ollama, vLLM, `suraes serve`): set `OPENAI_BASE_URL`, `HELPDESK_CHAT_MODEL`, and `HELPDESK_EMBED_MODEL`. The embedding model must support `dimensions=256`.

Without an email server, emails are printed to the log. To see them as in a real inbox, use Mailpit:

```sh
docker compose -f ../compose.yaml up -d mailpit
HELPDESK_SMTP_URL='smtp://127.0.0.1:1025?starttls=none' HELPDESK_EMAIL_DELAY=5 suraes run
# emails are visible at http://127.0.0.1:8025
```

For several instances behind a load balancer:
- Set `HELPDESK_REDIS_URL`. Events then travel through Redis, so an agent on instance A sees a message that arrived at instance B.
- Store attachments in S3 (`HELPDESK_S3_BUCKET`), not in a local folder.
- Run the worker as a separate process:

```sh
docker compose -f ../compose.yaml up -d s3
export HELPDESK_REDIS_URL=redis://127.0.0.1:6379 HELPDESK_S3_BUCKET=helpdesk HELPDESK_WORKER=off
export S3_ENDPOINT=http://127.0.0.1:9000 AWS_ACCESS_KEY_ID=minio AWS_SECRET_ACCESS_KEY=minio123
HELPDESK_ADDR=127.0.0.1:8081 suraes run &
HELPDESK_ADDR=127.0.0.1:8082 suraes run &
suraes run -- worker &       # more than one is fine: the same job is never taken twice
```

## Configuration

| Env | Default | |
|---|---|---|
| `HELPDESK_DATABASE_URL` | (required) | `postgres://…` |
| `HELPDESK_JWT_SECRET` | (required) | At least 32 characters |
| `HELPDESK_ADDR` | `127.0.0.1:8080` | |
| `HELPDESK_DB_POOL` | `16` | Connections per instance |
| `HELPDESK_REDIS_URL` | empty: a single instance | `redis://…` for several instances |
| `HELPDESK_TOKEN_TTL` | `43200` | Token lifetime, in seconds |
| `HELPDESK_LLM` | `fake` | `fake` or `openai` (`OPENAI_API_KEY`, `OPENAI_BASE_URL`) |
| `HELPDESK_CHAT_MODEL`, `HELPDESK_EMBED_MODEL` | `gpt-4o-mini`, `text-embedding-3-small` | |
| `HELPDESK_MIN_SCORE` | `0.15` (fake), `0.3` (openai) | Minimum similarity for a message to count as answerable |
| `HELPDESK_WORKER` | `inline` | `inline`: `serve` also runs the worker; `off`: only `helpdesk worker` does |
| `HELPDESK_SMTP_URL` | empty: printed to the log | `smtp://user:pass@host:587` |
| `HELPDESK_MAIL_FROM` | `Helpdesk <helpdesk@localhost>` | |
| `HELPDESK_EMAIL_DELAY` | `60` | Seconds before an agent's reply is emailed |
| `HELPDESK_PUBLIC_URL` | `http://` + `HELPDESK_ADDR` | Base of the links in emails |
| `HELPDESK_FILES` | `files` | Attachment folder when there is no bucket |
| `HELPDESK_S3_BUCKET` | empty: folder | Attachment bucket; plus `S3_ENDPOINT`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` |

Settings come from the environment, and on a laptop also from a `.env` file here, which Git ignores. What is missing or wrong is named all at once when the program starts. The same build runs on a laptop and in production, and secrets are never stored in the repository.

### Commands

| Command | Needs | |
|---|---|---|
| `helpdesk` or `helpdesk serve` | database | API, inbox, widget; plus the worker when `HELPDESK_WORKER=inline` |
| `helpdesk worker` | database | Runs jobs only |
| `helpdesk migrate` | database | Applies migrations, then exits (a deploy step) |
| `helpdesk seed` | database | The demo tenant and its articles |
| `helpdesk token EMAIL [DAYS]` | database | An agent token for the assistant (30 days by default) |
| `helpdesk mcp` | `HELPDESK_URL`, `HELPDESK_TOKEN` | MCP server over stdio, for AI assistants |
| `helpdesk load URL [--customers N] [--seconds S] [--token T]` | a running helpdesk | Load test |

### Docker, Caddy, and several instances

`deploy/compose.yaml` runs everything as in production, but on one machine:
- two app instances behind Caddy;
- one worker;
- PostgreSQL + pgvector, Redis, S3 (SeaweedFS), and Mailpit.

```sh
sh deploy/build.sh                                   # Linux object file for the image
docker compose -f deploy/compose.yaml up --build     # http://localhost:8080, email at :8025
docker compose -f deploy/compose.yaml up --scale app=4   # more instances
```

- **Image.** One image for all commands; only the `command` differs. `deploy/build.sh` asks Suraes to compile for Linux (`--target aarch64-linux` or `x86_64-linux`, `--emit=obj`), then the first stage of the Dockerfile links the result with `cc` from the `gcc:14` image. The final image is `debian:trixie-slim`, the same Debian as `gcc:14`, so the glibc versions match. The process runs as a non-root user.
- **Setup.** The `setup` service runs `seed` once (migrations + demo data). The app and worker start only after setup finishes.
- **Caddy.** Caddy finds all `app` containers through DNS (`dynamic a`), spreads requests round-robin (WebSocket too), and skips instances whose `/api/health` fails. `flush_interval -1` makes sure AI drafts (SSE) are sent piece by piece. For a real domain, replace `:80` with the domain name and Caddy handles the HTTPS certificate.

### An AI assistant on the agent's computer (MCP)

`helpdesk mcp` gives an assistant such as Claude Code, Claude Desktop, or an IDE access to the inbox over MCP.
- **Read tools:** `list_conversations`, `read_conversation`, `search_articles`.
- **Write tools:** `reply`, `set_status`. An MCP client asks the person for approval before calling a tool that changes things.
- **Also:** the resource `helpdesk://articles` and the prompt `summarize_queue`.

```sh
helpdesk token ana@shop.test 30        # run by whoever manages the server
claude mcp add helpdesk -e HELPDESK_URL=https://help.example.com -e HELPDESK_TOKEN=eyJ… \
    -- /path/to/helpdesk mcp
```

This MCP server is a **client of the HTTP API**, not of the database. It can do only what the agent who owns the token may do (tenant and role still apply), and the agent's computer holds no database password.

### Load test

```sh
helpdesk load http://localhost:8080 --customers 30 --seconds 10 --token "$(helpdesk token ana@shop.test 1)"
```

Each customer opens a conversation through the widget, then writes and reads in turn until time runs out. With `--token`, one live agent connection counts the events that arrive. Results on an Apple Silicon laptop, with the compose setup above (2 instances, Caddy, Redis, all in Docker on the same machine):

```
30 customers for 10.5 s against http://127.0.0.1:8080
  open a conversation: 30 × p50 38.6 ms, p95 50.7 ms, p99 52.6 ms
  write a message: 18460 × p50 7.5 ms, p95 17.2 ms, p99 25.9 ms
  read the conversation: 18460 × p50 6.3 ms, p95 16.0 ms, p99 23.8 ms
36950 requests, 3516/s, 0 errors
36950 live events reached the inbox
```

The load was split evenly across the two instances (9,215 and 9,245 messages). The number of live events matches what is expected: 30 new conversations + 18,460 messages × 2 events (`message.created` and `conversation.updated`). That means every event reached the agent through Redis, whichever instance it came from. These numbers are an example, not a benchmark: measure on your own machine and deployment.

## API

Everything is under `/api`. Bodies and answers are JSON, and errors look like `{"error": "…"}`.
The types are [helpdesk-api](../helpdesk-api)'s, which also has a typed client for them (the
mobile app uses it, and `tests/flow_test.sur` runs it against this server).

| Method | Path | Who | |
|---|---|---|---|
| `POST` | `/auth/signup` | public | `{company, name, email, password}` → `{token, agent, tenant}`; the signer becomes admin |
| `POST` | `/auth/login` | public | `{email, password}` → `{token, agent, tenant}` |
| `GET` | `/me` | agent | The agent and their tenant |
| `GET`, `POST` | `/agents` | agent; `POST` admin only | The team; `{name, email, password, role}` |
| `GET` | `/conversations?status=` | agent | The inbox, newest first |
| `GET` | `/conversations/:id` | agent | `{conversation, messages}` |
| `POST` | `/conversations/:id/messages` | agent | `{body}`; the first agent to reply becomes the assignee |
| `PATCH` | `/conversations/:id` | agent | `{status?, assigneeId?}` |
| `POST` | `/widget/:key/conversations` | public (widget key) | `{name, email, message}` → `{thread, token}` |
| `GET` | `/widget/conversation` | customer | Their own conversation |
| `POST` | `/widget/conversation/messages` | customer | `{body}` |
| `GET` | `/live?token=` | agent, customer | WebSocket; events `{kind, conversation, data}` |
| `GET`, `POST` | `/articles` | agent | The knowledge base; `{title, body}` (Markdown, split at each `##`) |
| `DELETE` | `/articles/:id` | admin | |
| `GET` | `/articles/search?q=` | agent | `{sources, nearest, answerable}` |
| `GET` | `/drafts/:conversation?token=` | agent | Server-sent events: `sources`, `piece`…, then `done` (`true`/`false`) or `error` |
| `GET` | `/help/:key?q=` | public (widget key) | Articles close enough to the question, or `[]` |
| `GET` | `/attachments?conversation=` | agent, customer | The conversation's attachments; a customer always gets their own conversation |
| `POST` | `/attachments?conversation=` | agent, customer | `multipart/form-data`, field `file`: PNG, JPEG, or GIF, max. 5 MB |
| `GET` | `/attachments/:id`, `/attachments/:id/thumb` | agent, customer (`?token=` for `<img>`) | Image bytes; a 320 px JPEG thumbnail once the worker is done, the original before that |
| `GET` | `/health` | public | |

A conversation's status follows from who wrote last:

- the customer writes → `open` (the agent's turn);
- an agent replies → `pending` (waiting for the customer);
- `resolved` is set only by an agent, and a new message from the customer reopens it.

This rule lives in `modules/conversations/model.sur` and is tested without a database.

## Project structure

```
helpdesk/
├── suraes.toml
├── migrations/                  ordered SQL, run at start and by `migrate`
│   ├── 001_accounts.up.sql      tenants, agents
│   ├── 002_conversations.up.sql customers, conversations, messages
│   ├── 003_row_level_security.up.sql
│   ├── 004_knowledge.up.sql     articles, chunks (vector + tsvector), RLS
│   └── 005_jobs_and_attachments.up.sql
├── tools/queries.sur            writes each repository.sur out of its repository.sql
├── seed/articles/               demo articles (Markdown)
├── eval/questions.tsv           eval set: customer message → the article that should be found
├── public/                      inbox, articles, widget demo (plain HTML + JS)
├── deploy/                      Dockerfile, compose.yaml, Caddyfile, build.sh
├── src/
│   ├── main.sur                 composition root + subcommands serve | worker | migrate | seed
│   ├── app.sur                  wires all services and routes into one web.App
│   ├── worker.sur               runs jobs: claim, run, retry on failure
│   ├── load.sur                 `helpdesk load`: the load test
│   ├── assistant/               `helpdesk mcp`: api.sur (HTTP client) + server.sur (MCP tools)
│   ├── seed.sur                 demo data
│   ├── platform/                technical concerns shared by all modules
│   │   ├── config.sur           env → Config
│   │   ├── errors.sur           AppError and its mapping to HTTP
│   │   ├── db.sur               Db.tenant / Db.system (transaction + RLS)
│   │   ├── auth.sur             tokens, roles, middleware, Caller
│   │   ├── routes.sur           what the modules make their routes with
│   │   ├── events.sur           Event, Bus, Hub, MemoryBus
│   │   ├── redis_bus.sur        Bus over Redis pub/sub
│   │   ├── llm.sur              Llm port (embed, answer) + FakeLlm
│   │   ├── openai_llm.sur       Llm through pkg.openai
│   │   ├── text.sur             words and vectors
│   │   ├── jobs.sql, jobs.sur   job queue in PostgreSQL (outbox)
│   │   ├── mail.sur             Mailer port + LogMailer, MemoryMailer
│   │   ├── smtp_mailer.sur      Mailer through pkg.smtp
│   │   ├── files.sur            Files port + DiskFiles, MemoryFiles
│   │   └── s3_files.sur         Files through pkg.s3
│   └── modules/                 one folder per business area
│       ├── accounts/            model · repository · service · routes
│       ├── conversations/       model · repository · service · routes · jobs (reply email)
│       ├── knowledge/           model · chunk · repository · service · routes
│       ├── attachments/         model · repository · service · routes · jobs (thumbnail)
│       └── live/                routes (WebSocket)
├── tests/
│   ├── support.sur              helpers the tests share: fresh schema, signUp, call
│   ├── rules_test.sur           pure business rules
│   ├── flow_test.sur            flows over HTTP, real Postgres
│   ├── tenancy_test.sur         tenant isolation, including RLS
│   ├── live_test.sur            WebSocket end to end, Redis between instances
│   ├── knowledge_test.sur       eval set, drafts, widget, article isolation
│   ├── openai_test.sur          the OpenAI adapter against the pkg.openai mock
│   ├── jobs_test.sur            email, retry, lease, attachments + thumbnails
│   ├── adapters_test.sur        one Files contract (memory, folder, S3) + SMTP
│   └── assistant_test.sur       MCP client → MCP server → real API; load test
└── smoke.sh
```

This is a **modular monolith**: one program and one database, divided by business area (`modules/`), not by technical layer. Each module has files with fixed roles:

| File | Contents | May know about |
|---|---|---|
| `model.sur` | Types and pure rules (status, validation) | no I/O |
| `repository.sql` | This module's SQL, each query under a line with its name | the database |
| `repository.sur` | Its functions, written by [`tools/queries.sur`](tools/queries.sur) and checked against the migrations | the database |
| `service.sur` | Use cases: permissions, transactions, events | model, repository, platform |
| `routes.sur` | HTTP ↔ service: what each route takes and gives, which is also its description at `/api/docs` | openapi, service |

A module does not read another module's tables. `conversations` calls `Accounts`, not the `agents` queries directly. `knowledge` gets the customer's message through `Conversations.thread`, so the same permissions apply. If one module ever has to become a service of its own, the boundary is already there.

For a smaller project, the structure of `notes-service` (one folder per layer) fits better. A folder per module only pays off once there are several business areas.

## How it works

**Two walls between tenants.** Every query already says `where tenant_id = $1`. That is the first wall. The second is in `Db.tenant`:

- each request runs in one transaction with `set local role helpdesk_app`;
- `app.tenant_id` is set in that transaction;
- the policies in migration 003 hide every other tenant's rows from that role.

So a query that forgets its filter still sees only its own tenant's data. `tenancy_test.sur` proves it with a query that has no `where`. A few things to know:

- Table owners and superusers are **not** bound by RLS. That is why the policies apply only to the role `helpdesk_app`, and the application always switches to it.
- `Db.system` (without switching role) is used only for what happens before the tenant is known: signing up, signing in, and looking up a tenant from a widget key.
- `set local` and `set_config(…, true)` last only for that transaction, so a connection returned to the pool is clean.

**Role from the token, not from the body.** The `authenticated(tokens, roles)` middleware checks the JWT and puts `Caller {id, tenant, role, conversation}` on the request. Services take only a `Caller` and never read `tenant_id` from a body. A customer token is bound to one conversation, which is how the widget knows which conversation is theirs.

**Events after commit.** A service writes to the database in a transaction. Once the commit succeeds, the service tells the `Bus`. An event never announces something that ended up rolled back.

**Bus and Hub.**
- `Hub` holds the live connections of *this instance*: an agent sees all conversations of their tenant, a customer only their own.
- `Bus` is a protocol with two implementations. `MemoryBus` goes straight to the Hub (a single instance). `RedisBus` sends through pub/sub, and each instance forwards to its own Hub.
- The service code is exactly the same in both modes. The choice is made once, in `main.sur`.

**One-way WebSocket.** Messages are sent over plain HTTP (`POST …/messages`), which has validation, status codes, and logs. The `/api/live` socket only carries news from the server to the browser, and the browser then reloads what it needs. This is simpler than a two-way protocol, and reconnecting is just opening the socket again.

**One binary, several commands.** `helpdesk migrate` is for the deploy step, `helpdesk seed` for the demo, `helpdesk worker` for jobs, and `helpdesk` (serve) for the server. The image and configuration are the same; only the command differs. Migrations also run at start, under an advisory lock, so several instances may start at the same time.

**AI drafts, humans send.** The model never writes to a customer directly.
- `/api/drafts/:id` writes a draft from the tenant's articles into the agent's reply box. The agent reads it, edits it, and sends it through the normal route.
- If no article section is close enough (`HELPDESK_MIN_SCORE`), the model is **not called**. The agent gets a fixed text: no article answers this yet.

This is a safe starting point for AI in customer support: a wrong answer never reaches the customer, and gaps in the knowledge base become visible.

**Hybrid search.** The search merges two lists with *reciprocal rank fusion* (score 1/(60 + rank)):
- vector closeness (pgvector, HNSW), for paraphrases;
- word match (tsvector, GIN), for names, numbers, and codes that blur in a vector.

The order is made deterministic so test results are stable.

**HNSW and tenants.** One HNSW index is shared by all tenants. Without *iterative scan*, the index returns the 40 nearest neighbors from **all** tenants, and then the `tenant_id` filter drops the ones that are not this tenant's. The result can be empty for a small tenant. We measured it: 0 of 8 rows for a tenant with 1 section among 1,000. That is why `store.nearest` runs `set local hnsw.iterative_scan = strict_order` (pgvector 0.8+).

**Eval set and the fake model.**
- `eval/questions.tsv` holds 13 answerable messages and 3 that are not.
- `knowledge_test.sur` checks that every message finds the right article, or is rejected.
- The 0.15 threshold for the fake model was chosen from this eval: the highest score for an unanswerable message is 0.10, and the lowest for an answerable one is 0.21.
- Measure again with a real model before changing `HELPDESK_MIN_SCORE`.

**A queue in PostgreSQL, not a broker.** Slow work (email, thumbnails) is written as `jobs` rows **in the same transaction** as the change that triggers it (the *transactional outbox* pattern):
- a reply that is rolled back never sends an email;
- a reply that is saved never loses its email.

A worker takes jobs with `for update skip locked` and a *lease*. Several workers never take the same job, and a job owned by a dead worker is picked up again once its lease runs out. A failing job is retried after 2, 4, 8, … seconds, up to 6 times. After that the job is kept with `failed_at` and `last_error`, and `/api/health` reports it.

Why not NATS or RabbitMQ? The job still has to be written in the database transaction (outbox). A broker only adds one more server and one more process to move jobs from the outbox to the broker. At this scale, PostgreSQL is enough. A broker becomes worth it when many other services need to hear the same events (see the [nats](../../nats) and [amqp](../../amqp) cookbooks).

**Jobs must be safe to run twice.** A lease can expire in the middle of the work, so every handler first checks whether the work is still needed: a thumbnail that already exists is skipped. The reply email is delayed (`HELPDESK_EMAIL_DELAY`) and cancelled if a later message exists. A customer who replied has evidently read it, and a run of agent replies produces only one email.

**Transient vs permanent failure.** A dead email or S3 server deserves a retry. A corrupt image will never recover, so the thumbnail job records it and finishes, and the original image is shown. `smoke.sh` found this case: a PNG with a wrong checksum passes `sniff` (which reads only the header), and was then retried without end.

**Untrusted files.**
- The file type is decided from its content (`image.sniff`), not from the name or the content-type the browser sent.
- The pixel count is limited, to stop *decompression bombs*.
- The file name is stripped of any path.
- The storage key is random.
- Files are served with `x-content-type-options: nosniff`.
- Access always goes through the application, with the same permissions as reading the conversation.

**Token in the URL fragment.** The link in an email looks like `…/widget.html?key=demo#token=…`. The part after `#` is never sent by the browser to the server, so the token does not appear in server or proxy logs.

**Centralized errors.** Services return `AppError` (`notFound`, `forbidden`, `invalid`, …). Only `errors.sur` knows the HTTP status. A database error becomes a 500 without its text, and the text goes only to the log.

## Deliberate limits

To stay readable, v1 does not have:

- **Rate limiting on the widget.** The `/widget/:key/conversations` endpoint is public. `web.Request` does not yet expose the client IP address. In production, put the limit on the front proxy (nginx, Caddy, Cloudflare).
- **Presence (who is online) and a "typing" indicator.**
- **A bounded event queue.** The per-connection channel is unbounded. A very slow browser could pile up messages in server memory.
- **Events lost when a connection drops.** The browser reloads the list after reconnecting, so the view stays correct, but the events in between are not replayed.
- **Notifications to agents, unsubscribe, and email bounces.** Only customers receive reply emails.
- **Virus scanning and formats other than images.**
- **A separate worker without Redis.** The `attachment.ready` event from a worker running as another process reaches the browser only through Redis. Without Redis, the thumbnail appears only when the page is reloaded.
- **Embedding inside the request.** Adding an article calls the embedding model right then. For long articles or bulk imports, this work should move to the queue (v3).
- **Prompt injection.** Article text and customer messages go into a real model's prompt. The draft is still read by an agent before it is sent, but do not give the model tools that can change data without supervision.
- **Inbound email (replying by email) and SLAs.**
- **Token revocation.** JWT tokens, including the 30-day assistant token, are valid until they expire. To revoke all of them, change `HELPDESK_JWT_SECRET`. A list of tokens that can be revoked one by one is the next step.
- **An image without a compiler in it.** Until Suraes is released for Linux, the object file is built on the host (`deploy/build.sh`).

## Tests

```sh
suraes test                                                      # pure rules only
PG_URL=postgres://postgres@127.0.0.1:5432/postgres suraes test   # + flows, tenants, live
PG_URL=… REDIS_ADDR=127.0.0.1:6379 suraes test                   # + Redis between instances
S3_ENDPOINT=http://127.0.0.1:9000 AWS_ACCESS_KEY_ID=minio AWS_SECRET_ACCESS_KEY=minio123 \
SMTP_URL='smtp://127.0.0.1:1025?starttls=none' suraes test        # + real S3 and SMTP
HELPDESK_DATABASE_URL=… sh smoke.sh                              # the real binary + curl
```

- Tests that need a database create their own schemas (`hd_flow`, `hd_rls`, `hd_live`, `hd_eval`, …) and touch no other data. The PostgreSQL must have pgvector.
- `openai_test.sur` tests the OpenAI adapter against the mock from `pkg.openai`, with no network and no key.
- `live_test.sur` runs the server on a random port and opens real WebSockets as an agent and a customer.
- Without `PG_URL`, those tests do nothing, so `suraes test` stays green on a laptop without Postgres.

## Next steps

- Add the limits above that matter to you, starting with rate limiting at the proxy and token revocation.
- Move article embedding to the job queue for bulk imports.
- Re-measure `HELPDESK_MIN_SCORE` with your real model and your own eval set.
- Read the smaller examples first if this is too much at once; they are the steps that lead here.
