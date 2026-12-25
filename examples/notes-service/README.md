# notes-service

A small but complete REST API: personal notes with accounts, login, a cache and a `POST` that is safe to retry (idempotency keys).

It uses six official packages together: [`web`](../../web), [`sqlite`](../../sqlite) or [`postgres`](../../postgres), [`redis`](../../redis), [`jwt`](../../jwt) and [`yaml`](../../yaml). The point is not the notes app but **how to structure a suraes project**: where the SQL lives, where the business rules live, how errors become HTTP statuses, and how everything is tested.

Requires **suraes 0.4 or newer** (`suraes = ">=0.4"`). It is meant for learning and as a starting point, **not** as a ready-made product.

## What it shows

- A folder for each feature, and inside it `routes → service → repository`, with the rules in `model`
- A repository for each feature with all of its SQL, and a single contract test run against every adapter (memory, SQLite, PostgreSQL)
- Central error handling: the service returns `AppError`, and one place maps it to a status
- Cache-aside with Redis that degrades gracefully when Redis is down
- Registration, login, PBKDF2 password hashing and JWT (HS256) auth
- Idempotency keys for safe `POST` retries, stored in the database
- Configuration from YAML plus `NOTES_*` environment overrides

## Project structure

```
notes-service/
├── suraes.toml               # dependencies
├── config.yaml               # development: SQLite, no cache
├── config.production.yaml    # production: PostgreSQL + Redis; secrets from the environment
├── migrations/{sqlite,postgres}/
├── smoke.sh                  # runs the service and checks one session with curl
├── src/
│   ├── main.sur              # read config, pick the database and the cache, assemble, serve
│   ├── app.sur               # puts the routes of the features together
│   ├── storage.sur           # every repository on SQLite, PostgreSQL or memory
│   ├── accounts/             # register, log in, who is calling
│   ├── notes/                # the notes
│   │   ├── model.sur         #   types and rules; nothing that waits
│   │   ├── repository.sur    #   what the service needs from a database (a protocol)
│   │   ├── sqlite_repository.sur, postgres_repository.sur, memory_repository.sur
│   │   ├── service.sur       #   one method for each use case; no HTTP, no SQL
│   │   └── routes.sur        #   HTTP: read the request, call the service, answer
│   ├── idempotency/          # requests that may come twice
│   └── platform/             # config, errors → HTTP status, Cache + Redis
└── tests/
```

## Quick start

Development mode uses SQLite in the file `notes.db` and no cache. No other server is needed:

```sh
suraes run
```

```sh
# register, then log in (the response contains a token)
curl -X POST localhost:8080/api/auth/register -d '{"email": "ana@example.com", "password": "secret123"}'
curl -X POST localhost:8080/api/auth/login    -d '{"email": "ana@example.com", "password": "secret123"}'
TOKEN=…   # from the login response

curl -X POST localhost:8080/api/notes -H "authorization: Bearer $TOKEN" -d '{"title": "buy milk"}'
curl localhost:8080/api/notes -H "authorization: Bearer $TOKEN"
curl -X PATCH localhost:8080/api/notes/1 -H "authorization: Bearer $TOKEN" -d '{"done": true}'
curl -X DELETE localhost:8080/api/notes/1 -H "authorization: Bearer $TOKEN"
```

Production mode uses PostgreSQL and Redis. Secrets always come from the environment:

```sh
NOTES_DATABASE_URL=postgres://notes:notes@127.0.0.1:5432/notes \
NOTES_JWT_SECRET="$(openssl rand -hex 32)" \
suraes run -- --config config.production.yaml
```

## API

| Method | Path | Response |
|---|---|---|
| `GET` | `/api/health` | `200 {"status":"ok"}` |
| `POST` | `/api/auth/register` | `201` profile · `409` email already taken · `422` invalid input |
| `POST` | `/api/auth/login` | `200 {token, expiresAt, user}` · `401` |
| `GET` | `/api/notes?limit=20&offset=0` | `200 {items, limit, offset}`, newest first |
| `POST` | `/api/notes` | `201` note + `Location` header · `422`. Optional `Idempotency-Key` header (see below) |
| `GET` | `/api/notes/:id` | `200` · `404` |
| `PATCH` | `/api/notes/:id` | `200`; only the fields sent are changed |
| `DELETE` | `/api/notes/:id` | `204` · `404` |

Every `/api/notes` route needs `Authorization: Bearer <token>`. Every error has the shape `{"error": "…"}`. Someone else's note gets a `404`, not a `403`, so its existence does not leak.

### Requests sent twice

Clients on mobile networks often resend a `POST` that never got an answer. Without protection that creates two notes. With an `Idempotency-Key` header the retry is safe:

```sh
curl -X POST localhost:8080/api/notes -H "authorization: Bearer $TOKEN" \
     -H "idempotency-key: 7f3a…" -d '{"title": "pay electricity bill"}'
```

| Case | Response |
|---|---|
| New key | The request runs; its response is stored for a day |
| Same key, same request | The first response is sent again with an `Idempotent-Replayed: true` header; nothing runs a second time |
| Same key, different content | `422` |
| Same key, first request still running | `409` |
| First request failed (`4xx` from validation, `5xx`) | Not stored, so it can be retried with the same key |

The rules follow Stripe: a key belongs to one user, is at most 255 characters, and is valid for 24 hours. "Same request" means the same method, path and body (SHA-256 hash). Keys are stored in the **database** (table `idempotency_keys`), not in process memory, so it stays correct when the service runs on several instances. A key is claimed with `insert … on conflict do nothing` before the request runs, so two requests arriving at the same time cannot both get through. The code is in `idempotency/`.

## How it works

Dependencies flow one way: `routes → service → repository`, and all of them use `model`. Services know only **protocols** (`any NoteRepository`, `any Cache`). Only `main.sur` and `storage.sur` know which database and cache are in use. This is the layout that suraes recommends: [How to structure a server](https://github.com/ilhamelmujib/suraes/blob/main/docs/server-structure.md).

**The repository is a protocol here because it has three implementations.** With one database it is a file of functions, as in [helpdesk](../helpdesk). A smaller service is flat (`app.sur`, `payment.sur`, `repository.sur`), as [payments-webhook](../payments-webhook) is.

| Pattern | Where | Why |
|---|---|---|
| **Protocols only at the I/O boundary** | `notes/repository.sur`, `platform/cache.sur` | Only the parts that really swap implementations (SQLite/Postgres/memory, Redis/no cache) get a protocol. Ordinary services are plain classes |
| **Repository** | `*/…_repository.sur` | All SQL of a feature in one place. `@derive(Record)` fills structs **by column name**, so the `owner_id` column is aliased `as "ownerId"` |
| **Service** | `*/service.sur` | One method per use case. A handler reads the request, calls the service and writes the response |
| **Central errors** | `platform/errors.sur` | Services return `AppError` (`notFound`, `invalid`, …). `statusOf` alone knows the status. An `internal` error (SQL, network) becomes a `500` with no message, so database details do not leak |
| **Composition root** | `main.sur` | Dependencies are assembled with plain constructors, no DI container |
| **Cache-aside** | `notes/service.sur` | Read the cache first; on a miss, load from the database and fill the cache. Updates and deletes remove the key. A failing cache counts as a miss, so a dead Redis does not take requests down |
| **Config from env** | `platform/config.sur` | YAML for defaults, `NOTES_*` env for each machine and for secrets. The service refuses to start if the JWT secret is shorter than 32 characters |
| **Idempotency key** | `idempotency/` | Middleware, because what gets replayed is the HTTP response. Storage goes through a repository, because it must be shared across instances and tested like the rest of the SQL |
| **Password and token** | `accounts/service.sur` | `crypto.hashPassword` (PBKDF2) and HS256 JWT with `exp`. Login answers the same for an unknown email and a wrong password |

## Tests

```sh
suraes test                                       # no servers needed
PG_URL=postgres://user:pass@127.0.0.1:5432/db suraes test   # + PostgreSQL adapter
sh smoke.sh                                       # run the service, one session through curl
```

| File | What it tests | With |
|---|---|---|
| `tests/service_test.sur` | Rules, note ownership, cache-aside, register/login/token | In-memory repository and a fake cache that counts hits |
| `tests/api_test.sur` | Routes, auth, JSON, error statuses, `Idempotency-Key` | `app.handle(web.request(...))`, no socket |
| `tests/repository_test.sur` | **One contract** run against every adapter | Memory, SQLite in a real file, PostgreSQL when `PG_URL` is set (in its own schema) |

Business logic is tested with fast fakes, while the SQL is always tested against a real database. Every suraes test also checks for **memory leaks**: a test that leaves a value unreleased fails.

In CI, [`.ci/examples.sh`](../../.ci/examples.sh) runs all of this for every example, including `smoke.sh` against SQLite and against PostgreSQL + Redis.

## Configuration

| YAML key | Env | Default |
|---|---|---|
| `addr` | `NOTES_ADDR` | `127.0.0.1:8080` |
| `database.url` | `NOTES_DATABASE_URL` | `sqlite:notes.db`; or `postgres://…` |
| `database.pool` | | `8` |
| `cache.url` | `NOTES_CACHE_URL` | `""` (no cache); or `redis://…` |
| `cache.ttl` | | `60` seconds |
| `auth.secret` | `NOTES_JWT_SECRET` | required, at least 32 characters |
| `auth.ttl` | | `3600` seconds |
| `debug` | | `false`; `true` sends 500 error messages to the client |

## Next steps

Adding a feature, for example tags on notes:

1. **`tags/model.sur`**: the `Tag` type and its rules, with tests of plain values.
2. **migration**: `004_tags.up.sql` in both `migrations/` folders.
3. **`tags/repository.sur`** and its three implementations, added to `storage.sur`. Add the case to `contract` in `tests/repository_test.sur` so all three are tested.
4. **`tags/service.sur`**: the use cases, with tests in `tests/service_test.sur`.
5. **`tags/routes.sur`**, mounted in `app.sur`. For a new error, map its status in `platform/errors.sur`.

In your own project, `suraes add web` (and the other packages) writes dependencies in git form. This example reads them straight from the package folders in this repository.
