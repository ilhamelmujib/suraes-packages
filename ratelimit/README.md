# ratelimit

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/ratelimit-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-nothing-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**So many in so much time:** for each caller of a server, or for the calls a program makes.
In memory, or in [Redis](../redis/) for all servers together, and as middleware for the
[web](../web/) package with the 429 and the header fields that clients understand.

```sh
suraes add ratelimit            # or ratelimit@0.1.0
```

Needs Suraes 0.7. The Redis part was checked with Redis 7 and 8, the middleware needs `web`.

## Quick start

```suraes
import pkg.ratelimit
import pkg.ratelimit.http
import pkg.web

var app = web.App()
// each address: 60 a minute, at most 10 at once
app.use(http.limit(ratelimit.keyed(ratelimit.rule(60, per: 60.0, burst: 10))))
```

Without a web server:

```suraes
let logins = ratelimit.keyed(ratelimit.rule(5, per: 60.0))
let d = logins.take("ip:203.0.113.7")
if !d.allowed {
    print("again in {d.retryAfter} seconds")
}

let turn = ratelimit.limiter(ratelimit.rule(20, per: 1.0))
if turn.wait(timeout: 30.0) {       // its turn, after the tasks that asked before
    call()
}
```

## What it does

| | |
|---|---|
| `ratelimit.rule(count, per: , burst: )` | `count` in `per` seconds, at most `burst` at once (without it, all of them) |
| `ratelimit.limiter(rule)` | one limit for all: `take(n)`, and `wait(n, timeout: )`, which waits in turn |
| `ratelimit.keyed(rule, most: )` | a limit for each caller: `take(key, n)`, `reset(key)`, `count()` |
| `shared.shared(pool, rule, name: )` | the same in Redis (`import pkg.ratelimit.shared`): `take`, which can fail, and `check`, which cannot |
| `http.limit(limits, name: , key: , cost: )` | the middleware (`import pkg.ratelimit.http`) |

A `Decision` has `allowed`, `limit`, `remaining`, `retryAfter` and `resetAfter` (seconds).

### How it counts

By GCRA, the *generic cell rate algorithm*: what a caller used is given back evenly, one
every `per / count` seconds. A count for each minute lets twice as many through around the
full minute; this does not, and it keeps one number for each caller. A request that is
refused is not counted, so a client that knocks too often gets in as soon as its time has
come.

### In memory

Callers are forgotten once all they used is given back. `most` (a million) bounds how many
are held: when more come, those that used least are forgotten first, so nobody can fill the
memory with new names, and one who is kept out stays kept out.

### In Redis

One key for each caller, which Redis removes by itself, and one script for each question, so
two servers cannot both take the last one. The clock is that of Redis.

**When Redis is away, `check` (and so the middleware) counts in this server alone**, with
the same limit, and asks Redis again after a second. Callers are still held back, and none
is refused because of Redis. Give the pool a short `timeout` and a `waitTimeout`: a question
to a Redis that hangs takes that long first.

### The middleware

- **The caller** is the client's address. An IPv6 address counts by its first 64 bits, as one
  customer usually has all of those. `key=` takes any other text, as the account; a request
  for which it gives `nil` is not counted.
- **Behind a proxy, set `App.trustedProxies`.** Otherwise every request comes from the
  proxy's address, and all of your users share one limit.
- **The answer** over the limit is a 429 with `Retry-After` and a problem document (RFC 9457,
  type `quota-exceeded`). Counted answers have `RateLimit-Policy` and `RateLimit`, as
  [draft 12](https://www.ietf.org/archive/id/draft-ietf-httpapi-ratelimit-headers-12.html)
  of the IETF writes them; it is not a standard yet and may change. The older `X-RateLimit-…`
  fields are not sent.
- Several limits are several `app.use` ([examples/server.sur](examples/server.sur)). One that
  let a request through has counted it, also when the next one refuses it.

## Checked

The arithmetic with a clock of its own (5,000 requests at odd times: never more in any second
than the burst and what came back), eight tasks at once in memory and in Redis (exactly as
many as allowed), a clock that is set back, 100,000 callers against a bound of 6,400, and a
Redis that goes away.

```sh
suraes test                              # without a server
REDIS_ADDR=127.0.0.1:6379 suraes test    # with Redis
```

**Not done:** speed has not been measured against other libraries yet; limits on how many do
something at the same time; one question to several rules at once.
