# Changelog

## Unreleased

- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.

## 0.1.0

The first version.

- `rule(count, per=, burst=)`, counted by GCRA: given back evenly, no windows.
- `limiter`: one limit, with `take` and `wait` (in turn).
- `keyed`: a limit for each caller, in memory that is bounded.
- `pkg.ratelimit.shared`: the same in Redis for all servers, by one script with Redis's
  clock; while Redis is away, each server counts alone.
- `pkg.ratelimit.http`: middleware for `web`, with 429, `Retry-After`, a problem document, and
  the `RateLimit` fields of the IETF's draft 12.
