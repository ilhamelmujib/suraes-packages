# local

An app that works without a network. Two things, in one SQLite file on the device:

- **`kept`**: a list that is there when the app opens, before the server has answered or when it does not.
- **`outbox`**: what the user did while there was no connection. It waits, also when the app is closed, and is
  sent later.

```sh
suraes add local                # writes local = "0.1" in suraes.toml
```

```suraes
import pkg.local

let store = local.open("{folder}/app.db").unwrapOr(local.memory())
```

## A list that stays

```suraes
let feed = store.kept("feed", id: { p: Post -> p.id })

feed.items()                            // at once, from memory
feed.replaceAll(page.posts)             // the server answered
feed.put(post, first: true)             // a new one on top; one with a known id is replaced where it is
feed.change("7") { p -> p.with(isLiked: true) }
feed.remove("7")
```

`Post` needs `@derive(Json)`. When a new version of the app gives it a field without a default, the rows of the older
version cannot be read any more; they are left out, and the list fills again from the server.

## Things to send

```suraes
fun isNo(e: ApiError) -> Bool = when e {
    .offline(_) -> false
    _ -> true
}

let likes = store.outbox("likes", isRefused: isNo, onRefused: { l: Like, e: ApiError -> undo(l) }) { l: Like, key ->
    api.like(l.post, on: l.on, key: key)
}

let isThere = likes.send(Like(post: "7", on: true), about: "7")?
```

- `send` tries now. `true`: the server has it. `false`: no connection, it is sent later. An error: the server said no,
  and nothing is kept.
- `add` does not wait for the server at all.
- `isRefused` tells "no" from "not now". Without it everything is tried until it goes.
- `onRefused` hears of one that was refused later: take back what the app showed.
- `about`: a newer one about the same thing takes the place of one that still waits. Like, unlike, like: one is sent.
- `waiting()` is what was not sent yet: lay it over what the server says, so that the user sees what they did.
- They go one at a time and in order. After a failure the next try is 2 seconds later, then 4, up to 5 minutes;
  `wake()` tries at once, as when another request has just worked.

**One may reach the server twice**, when the answer is lost on the way. It has the same `key` both times: send it, and
let the server do the thing once.

When somebody signs out, `clear()` the lists and the outboxes, or the next person sees and sends them.

## What it does not do

- It sends only while the app runs. A phone that has closed the app sends when it is opened again.
- It does not merge what two devices changed: the server decides.
- The file is not encrypted. Tokens belong in the secure storage of the device.
- A list is in memory as a whole: for hundreds of things, not for a hundred thousand. Those want their own tables, with
  [`sqlite`](../sqlite) or [`sql`](../sql).

`local.memory()` keeps nothing after the app closes; it is for tests.

[examples/notes.sur](examples/notes.sur) can be run twice to see it. In the example app
[voice-feed](../examples/voice-feed) it keeps the feed, and the likes that were given without a connection.
