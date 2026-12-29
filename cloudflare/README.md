# cloudflare

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/cloudflare-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Say how it should be, as often as you like:** Cloudflare's DNS, cache, KV, D1, queues, Workers AI and Turnstile. What is so already is left alone, and a lost answer changes nothing twice.

```sh
suraes add cloudflare           # or cloudflare@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.cloudflare

fun main() fails {
    let cf = cloudflare.connect()?
    let zone = cf.zone("example.com")?

    zone.set("A", "www", ["192.0.2.1", "192.0.2.2"], proxied: true)?
    zone.set("MX", "@", ["10 mail.example.com", "20 spare.example.com"])?
    zone.add("TXT", "@", "v=spf1 include:example.com -all")?

    zone.purge(urls: ["https://example.com/style.css"])?
}
```

`connect()` reads `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`, as Cloudflare's own tools do, or takes `token:` and `account:`. Without an account it uses the only one that the token sees. Zones, databases, namespaces and queues are found by the names you gave them.

## DNS

| | |
|---|---|
| `set(type, name, values)` | makes these **all** that a name has of a type, in one step that works or changes nothing |
| `add(type, name, value)` | sees to it that this one is there, beside others |
| `remove(type, name, value:)` | removes one, or all of that type |
| `records(name:, type:)` | reads them |
| `file()` | all of them as a zone file |

`set` returns how many records it had to touch, so 0 means that all was well. Use `add` for the TXT records of a domain, where several services keep theirs.

Values are written as in a zone file: `10 mail.example.com`, `0 issue "letsencrypt.org"`, `10 5 5060 sip.example.com`. Long texts are cut into the pieces that DNS wants, and put together again when read.

[`examples/home.sur`](examples/home.sur) keeps a name on the changing address of a home connection.

## The cache

`purge(urls:, tags:, hosts:, prefixes:)`, any number of each, or `purgeAll()`.

## D1

```suraes
@derive(Record, Json)
struct Trip {
    id: Int
    city: String
    km: Double?
    tags: [String]
}

let db = cf.database("shop")?
let trips: [Trip] = db.query("select * from trips where city = ? and id > ?", [.text("Oslo"), .int(40)])?
db.insert("trips", trips)?
```

| | |
|---|---|
| `query`, `first` | rows as your structs; a list or a struct in a field is kept as JSON |
| `run` | one statement: how many rows it changed, and how many D1 read for the bill |
| `all([Statement])` | several, all of them or none |
| `once(name, [Statement])` | the same, and only the first time under this name |
| `insert(table, rows)` | any number of structs, about a megabyte per request |

**`once` is for what must not happen twice**, such as an order or a change of the tables. A lost answer, a second start, or two programs at the same time: it is done one time. It keeps the names in a table of its own, `_suraes_once`.

```suraes
db.once("order {id}", [Statement(sql: "update stock set amount = amount - ? where article = ?", values: [.int(3), .int(1)])])?
```

`insert(…, once: "import 7")` goes on where it was when a long load broke off. Start it with the same rows.

D1 takes only texts beside the SQL, and to SQLite `'5' > 40` is true. So numbers are written into the statement, where they can do no harm, and texts always stay beside it. D1 also rounds whole numbers beyond 2^53 on their way back: that is an error here, and never a wrong id.

## KV

```suraes
let sessions = cf.kv("sessions")?
sessions.save("ann", session, seconds: 3600)?
let s: Session? = sessions.read("ann")?
```

`get`, `bytes`, `set`, `setBytes`, `remove`; for many at once `getAll`, `setAll`, `removeAll`; `each` and `keys` go through all pages. KV shows a change up to a minute later in other places.

## Queues

```suraes
let mails = cf.queue("mails", make: true)?
mails.post(Mail(to: "ann@example.com"), after: 60)?

mails.work { m -> deliver(m) }?       // true: done; false: again, later each time
```

`send`, `sendAll`, `post`, `postAll`; `take`, `done`, `again` for a loop of your own. A queue may hand out a message twice: [`examples/orders.sur`](examples/orders.sur) books each order once with `Database.once`.

`make: true` also makes the HTTP pull consumer that `take` and `work` need. It works for `kv` and `database` too.

## Workers AI

```suraes
let text = cf.prompt("@cf/meta/llama-3.3-70b-instruct-fp8-fast", "Name three rivers in Norway.")?
let vectors = cf.embed("@cf/baai/bge-m3", ["a cat", "a dog"])?
let picture = cf.make("@cf/black-forest-labs/flux-1-schnell", "\{\"prompt\": \"a cat\"\}")?
```

`run(model, input)` runs any other model.

## Turnstile

```suraes
let v = cloudflare.verify(secret, form["cf-turnstile-response"], ip: address)?
if !v.isHuman { … }
```

It needs no `connect`. An error is about your key or the connection, never about the visitor.

## Everything else

```suraes
cf.call("PATCH", "/zones/{zone.id}/settings/ssl", "\{\"value\": \"strict\"\}")?
cf.each("/accounts/me/workers/scripts") { … }?
```

`call`, `read` and `each` take any path of [Cloudflare's API](https://developers.cloudflare.com/api/); `/accounts/me/` stands for your account. For R2, use the `s3` package.

## Good to know

- After too many requests, a call waits as long as Cloudflare says, up to `patience` seconds (60). Then the error is `.busy(seconds)`.
- `run`, `all`, `call` with anything but GET, and `insert` without `once:` are **never sent twice**. When the answer is lost, you get an error `.connect`.
- A message to a queue is sent again when the answer is lost, so it may come twice.
- Give the token only the rights that it needs, such as *Zone / DNS / Edit* for one domain.

## How it was checked

**KV and D1 ran against Cloudflare's own simulator**, the one of `wrangler dev`: 30 000 rows there and back, 20 orders with every second answer lost, four programs with the same order at once, and a load that was started again. `sh tests/simulator.sh` does it again.

Turnstile was asked for real, with Cloudflare's keys for tests.

The 21 kinds of requests in the tests fit [Cloudflare's description](https://github.com/cloudflare/api-schemas) of its API, and none of them is deprecated. DNS, the cache, queues and Workers AI ran against a server of our own.

**Not tried: a real account.** So no real domain, queue or model was used, and it is not proven that the real D1 undoes a failed batch as the simulator and the documentation say.

## Trademarks

This is an independent client for [Cloudflare](https://www.cloudflare.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Cloudflare. Cloudflare, the Cloudflare logo, and Cloudflare Workers are trademarks and/or registered trademarks of Cloudflare, Inc. in the United States and other jurisdictions.
