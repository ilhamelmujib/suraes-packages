# Changelog

## 0.1.0

The first version, not released yet.

- `requests`: a middleware for `web` that runs a request with an `Idempotency-Key` once and gives its answer again.
- Keys in memory, Redis or PostgreSQL.
- `inpostgres.run`: work in the database that is done once for a key, in its own transaction.
