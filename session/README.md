# session

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/session-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="stores" src="https://img.shields.io/badge/stores-memory%20%C2%B7%20Redis%20%C2%B7%20PostgreSQL-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Who is signed in, and signing them out for real:** the cookie, the list of devices, "sign out everywhere else", and requests that another site
sends refused. In memory, Redis or PostgreSQL.

```sh
suraes add session         # or session@0.1.0
```

Needs suraes 0.7. Whether the password is right is the work of [auth](../auth), [passkeys](../passkeys) or [oauth](../oauth); this package begins after that.

## In a web app

```suraes
import pkg.session
import pkg.session.http
import pkg.web

fun main() {
    let guard = http.guard(session.sessions(session.memory()))
    var app = web.App()
    app.use(guard.sameSite())

    // after the password was right
    app.post("/login") { req -> guard.enter(req, web.redirect("/", status: 303), user: "42") }
    // 401 without a session
    app.get("/") { req -> ok(web.text("hello {(guard.need(req)?).user}")) }
    app.post("/logout") { req -> guard.leave(req, web.redirect("/", status: 303)) }
    app.listen("127.0.0.1:8080").unwrap()
}
```

- `guard.who(req)` gives `nil` instead of 401. An app on a phone sends the token as `Authorization: Bearer …`, and the same functions find it.
- `sameSite` answers 403 to a form or script of another site (cross-site request forgery), by what the browser says in `Sec-Fetch-Site` and `Origin`. No
  hidden fields in your forms are needed. **A GET always passes, so it must not change anything.**
- The cookie is `__Host-session`: HTTPS only, out of reach of scripts, and no other subdomain can set it. Over plain HTTP say `guard(…, secure: false)`.
- `guard.renew(req, res)` gives a new token once somebody may do more, after a second step for example.

## The devices of an account

```suraes
for s in sessions.list("42")? {
    print("{s.about}, last used {s.seen}")       // Firefox on Linux, last used 1798362000
}
sessions.endOne("42", id)?                       // the `id` of one in the list
sessions.endAll("42", keep: token)?               // after a new password: everywhere but here
```

An ended session is over with the next request, on every server. That is what a signed token ([jwt](../jwt)) cannot do before it runs out; it
needs no store in return.

## Stores

```suraes
import pkg.session.inredis
import pkg.session.inpostgres

let a = session.sessions(session.memory())                                        // one server; gone when it stops
let b = session.sessions(inredis.store(redis.pool("127.0.0.1:6379")?))            // Redis 5 or later
let c = session.sessions(inpostgres.store(postgres.poolUrl("postgres://…")?)?)    // PostgreSQL 11 or later; makes its table
```

A session ends after 14 days without a request, and after 90 days in any case: `sessions(store, idle: …, longest: …)`, in seconds. The last request is written
down at most once an hour, so most requests only read. Another database: implement the eight functions of `Store`.

## Without `web`

`sessions.start(user)` gives a token, `find(token)` the session or `nil`, `end(token)` ends it. `write(token, data)` keeps some text with a session.

[examples/site.sur](examples/site.sur) is a small site with a list of devices.

## Limits

- Everybody has an account: no sessions for guests, such as a shopping basket before signing in.
- Each request asks the store once for each call of `who` or `need`.
- Two requests that `write` at the same moment: the last one stays.
- Redis on one server with its replicas, not a cluster. What Redis forgets, because it stopped before it wrote to its disk, comes back as it was before: a
  session just ended can be open again. PostgreSQL does not have this.
- Whoever has the token is let in: it is not tied to an address or a device.

## How it was checked

The same tests ran on all three stores, with requests under way while an account signs out everywhere. In Chromium: signing in with two browsers, signing
one out from the other, and a form on another site, which got 403. Not tried in Safari or Firefox, its speed was not measured, and nobody else has reviewed
the code.
