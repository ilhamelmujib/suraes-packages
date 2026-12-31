# pressure

Many people using your server at once: how long it takes them, and what goes wrong.

```sh
suraes add pressure             # writes pressure = "0.1" in suraes.toml
```

```suraes
import pkg.pressure

fun main() fails {
    let r = pressure.run("http://localhost:8080", people: 50, seconds: 10.0) { p ->
        p.get("/tickets")?
        p.pause(0.5, most: 2.0)
        p.get("/tickets/{p.between(1, 100)}")?
        p.post("/tickets", body: pressure.form([("title", "It rattles")]))?
    }?
    print(r)
}
```

Each of the 50 goes through the steps again and again, with a connection, cookies and headers of their own. The report has a line for each
step (`GET /tickets/…` is one, whatever the number) and one for a whole round: how many, how many a second, and the time that half, 90 %
and 99 % of them stayed within. What failed is listed below, the most frequent first.

## So many a second

```suraes
let r = pressure.run(at, people: 500, seconds: 30.0, rate: 200.0) { p -> visit(p) }?
```

Without `rate`, everybody begins anew when they are done. A slow server is then asked less often, and looks better than it is. With `rate`,
200 rounds begin every second whether or not the server keeps up; `people` is how many can be under way at once. A round that has to wait
for somebody free counts its waiting, so the times are those that visitors would see. When the server takes fewer than it is asked to, the
report says that it fell behind, and how many it does take (`r.kept`).

## Signing in

```suraes
pressure.run(at, people: 50, enter: { p ->
    let _ = p.post("/login", body: pressure.form([("email", "p{p.number}@example.com"), ("password", "secret")]))?
}) { p -> p.get("/inbox")? }?
```

`enter` is done once by everybody before the time begins, and is not counted. Cookies are kept. For a token, set
`p.headers["authorization"]`. When somebody cannot enter, nothing is measured and you are told why.

## Steps

- `get`, `post`, `put`, `delete`, `send`: a status of 400 and more is a failure; `expect: 303` allows only that one. `name:` is what the
  step is called in the report. Bodies: `pressure.form(…)`, `pressure.json(value)`.
- `p.check(page.contains("Inbox"), "no inbox")` counts a failure when something is not as it should be.
- `p.took("search") { … }` takes the time of anything else, such as a query or a message over a WebSocket.
- `p.pause(1.0, most: 3.0)`, `p.one(words)`, `p.between(1, 100)`: people are not all alike.

## In a test

```suraes
let r = pressure.run(at, people: 20, seconds: 5.0, warm: 1.0) { p -> visit(p) }?
assertEq(r.misses(p95: 0.2, p99: 0.5), [])
```

`misses` names every step that is slower than allowed, failures (`failed: 0.01` allows one in a hundred), and a server that fell behind.

## What to know

- **Only your own servers.** An address on the internet is refused unless you say `isMine: true`. Putting pressure on the server of somebody
  else is an attack.
- **It runs on one computer.** Against a server on the same one it made 28,000 requests a second with 50 people, where `wrk` made 42,000.
  When this computer is too busy to begin the rounds in time, the report says not to trust the times.
- An answer that has not come five seconds after the end is given up, and counts with the time it has waited.
- Pictures and scripts of a page are not fetched by themselves: ask for them as steps if they matter.

[`examples/shop.sur`](examples/shop.sur) puts a small shop under pressure, first by people and then by rounds a second.
