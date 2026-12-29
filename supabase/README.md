# supabase

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/supabase-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**All rows means all rows:** Supabase with your own structs, people who stay signed in, files that arrive over a bad connection, and tables in memory that are right again after a lost one.

```sh
suraes add supabase         # or supabase@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.supabase

@derive(Json)
struct Todo {
    id: Int?
    title: String
    done: Bool = false
}

fun main() fails {
    let s = supabase.connect("https://abc.supabase.co", "sb_publishable_…")?
    let ann = s.signIn("ann@example.com", "her password")?

    ann.table("todos").insert(Todo(id: nil, title: "Buy milk"))?
    let open: [Todo] = ann.table("todos").eq("done", false).order("id").all()?
    for t in open {
        print(t.title)
    }
}
```

Without an address and a key, `connect()` takes `SUPABASE_URL` and `SUPABASE_KEY`. Signing in gives a client of its own: what `ann` asks, the policies of the database answer for her.

## Tables

| | |
|---|---|
| `eq`, `neq`, `gt`, `gte`, `lt`, `lte`, `like`, `isIn`, `isNull`, `notNull` | which rows; all of them have to fit |
| `anyOf([supabase.eq("a", 1), supabase.isNull("b")])` | one of them has to |
| `search(column, words)` | words as in a search field |
| `order`, `limit`, `skip`, `columns("id,author:people(name)")` | |
| `all()`, `each { … }`, `first()`, `one()`, `count()` | |
| `insert`, `insertAll`, `add` | `add` gives the row back, with its id |
| `upsert(rows, on: "email")` | adds, or replaces what is there |
| `update(["done": true])`, `delete()` | how many rows |
| `s.call("function", ["a": 2])` | a function of the database |

- **Supabase gives 1,000 rows at most and does not say when there were more.** `all` asks for the rest. That needs an `order` with a column that is unique; without one, too many rows are an error and not a part that looks like all.
- What is `nil` in a struct that is added is left to the database: its id, its defaults.
- `update` and `delete` without a filter are errors, unless you say `everyRow: true`.
- Values can hold commas, quotes and brackets, also inside `anyOf`. Numbers keep all 64 bits.

## People

```suraes
let ann = s.signUp("ann@example.com", "a password", ["nick": "Ann"])?   // nil: confirm the address first
let guest = s.signInAsGuest()?
let me = guest.me()?
s.sendCode("ann@example.com")?
let same = s.signInWithCode("ann@example.com", "123456")?
```

A login is renewed by itself, by one task while the others wait, and `signInWith("google", token: …)` takes the token that an app got. To stay signed in when the program starts again:

```suraes
let s = supabase.connect(address, key, onLogin: { login -> keep(login) })?
let ann = s.resume(kept)?
```

A server that answers requests asks as the person who sent them: `s.asBearer(token)`. With the secret key there are `people`, `addPerson` and `deletePerson`.

## Files

```suraes
let photos = ann.bucket("photos")
photos.upload("ann/cat.png", bytes)?
photos.uploadFile("ann/film.mp4", "film.mp4", onProgress: { sent, size -> print("{sent} of {size}") })?
let link = photos.link("ann/film.mp4", 3600)?
```

A large file goes in parts of 6 MB, and after a lost connection it goes on where it was. There are also `download`, `downloadFile`, `list`, `has`, `move`, `copy`, `delete`, `address` and `uploadLink`.

## As it happens

```suraes
let todos: Live[Todo] = ann.live("todos", only: supabase.eq("list", 7))?
todos.list()?                              // asks nobody

let room = ann.room("board-7", who: "ann")?
room.appear(["mood": "good"])
room.run { news ->
    when news {
        .said(name, value) -> print("{name}: {value}")
        .here(people) -> print("{people.count} are here")
        else -> {}
    }
}?                                         // until leave(), from another task
```

`room.say("move", ["x": 3])` tells the others. All rooms share one connection, which is made again when it is lost.

Supabase never tells what changed while a connection was lost. So `live` reads all rows again then; also a row that stops to fit `only` goes. For the changes themselves there is `changes(table)`, whose `.joined` says that some may be missing. The table has to be in the publication `supabase_realtime`.

## What was tried

The tests run against the servers that Supabase itself publishes, started in Docker: Postgres 17.6, Auth 2.200.0, PostgREST 14.18, Realtime 2.190.20 and Storage 1.112.8 behind Envoy. All 17 pass on macOS (arm64 and x86-64) and on Linux (arm64). Among them are a large upload that is cut in the middle and goes on from there, and rows that change while the connection is lost. By hand: with logins that end after 70 seconds, two people stayed in a room for 90 seconds, and no message and no row was missing.

Not tried: a project on supabase.com and its new `sb_` keys, `signInWith`, the codes by mail (`sendCode`, `signInWithCode`, `recover`), `invoke`, and private rooms.

Its speed is not measured yet. Multi-factor login, signing in on a web page of a provider, pictures made smaller by the server and vector buckets are not there.

## Trademarks

This is an independent client for [Supabase](https://supabase.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Supabase. Supabase and the Supabase logo are trademarks of Supabase Inc.
