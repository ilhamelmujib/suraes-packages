# merge

Texts, lists and maps that several people or devices change at the same time, also without a connection. All copies that
have seen the same changes are the same, and no server has to decide.

```sh
suraes add merge                # writes merge = "0.1" in suraes.toml
```

```suraes
import pkg.merge.{Doc}

let doc = Doc()
let title = doc.text("title")
title.insert(0, "Hello")
title.become("Hello, world")                // the whole text from an editor: only what is new is changed

let tasks = doc.list("tasks")
tasks.append(Task("buy bread"))             // any struct with @derive(Json)
let all: [Task]? = tasks.all()

let about = doc.map("about")
about.set("color", "red")
let color: String? = about.get("color")
```

Two copies meet:

```suraes
other.apply(doc.update(since: other.state())?)?     // only what `other` has not seen
```

`doc.update()` is all of it: write it to a file or a column, and `apply` it to a new `Doc()` when the program starts.
Updates may come in any order and more than once; one that builds on another that is missing waits for it
(`doc.isWaiting`).

[examples/notes.sur](examples/notes.sur) is a small notes program for two devices.

## Each change as it happens

```suraes
let id = doc.onUpdate { bytes, from ->
    if from == "" { send(bytes) }           // made here, and not taken in with `apply`
}
doc.apply(bytes, from: "server")?
doc.edit {                                  // one update for all of it
    title.append("!")
    about.set("color", "blue")
}
```

## What merges how

| | At the same time |
|---|---|
| `text` | Both texts are there, letter by letter. Marks (`mark(0, 5, "bold", true)`) hold for what others write within them |
| `list` | What both put in is there. A value that is deleted stays deleted |
| `map` | Each key on its own. For the same key one of the values stays, the same one everywhere |

A struct in a list or map is one value. Where its fields should merge on their own, keep a map: `tasks.insertMap(0)`,
`about.setText("note")`, and so on, as deep as you like.

A place in a text that others write in too, for a cursor or a comment: `let a = title.anchor(5)`, later
`title.index(a)`.

## With editors in a browser

The rules and the bytes are those of [Yjs](https://github.com/yjs/yjs) (updates of version 1), so the other side may be
TipTap, ProseMirror, CodeMirror, Quill or any other editor that works with it. `doc.tree("default")` is what TipTap keeps
its text in. A server for the WebSocket provider of Yjs sends `doc.hello()` first and then:

```suraes
when doc.receive(message, from: name)? {
    .answer(bytes) -> send(bytes)
    .presence -> sendToOthers(message)      // who is there, and their cursors
    .taken | .other -> {}
}
```

and gives each change on with `merge.message(bytes)`, from `onUpdate`.

## Back to how it was, and cutting that short

What is deleted is forgotten at once; only that something was there stays, in a few bytes. A document that should show
old versions is made with `Doc(keeps: true)`:

```suraes
let version = doc.version()                 // a few bytes, for a list of versions
let old = doc.at(version)?                  // another document, as it was
doc.forget()                                // lets go of all that is deleted, and of the versions with it
```

## Checked

Against Yjs 13.6.33, on 2026-12-30: 1,500 random histories of three copies written by Yjs and read here, and 1,500
written here and read by Yjs, with texts, marks, lists, maps, elements and all of them in each other, in the order they
were made and in another one. All gave the same document. 40,000 damaged updates were refused or taken without harm.

The 259,778 keystrokes of a real article (`automerge-perf`) take 0.2 to 0.6 s here and 1.3 to 2.5 s in Yjs with Node, on a
busy Apple computer. The document is then 311 KB in both, is written in 2 to 6 ms and read in 9 to 20 ms; Yjs takes 5 to
29 and 9 to 179 ms.

## What it does not do

- Send anything: that is for `websocket`, `live` or a file. It does not say who may change what either.
- Undo. `become` with the text from before works for one text, and `at(version)` for reading.
- Move a value in a list: delete it and put it in again. When two do that at the same time it is there twice.
- Updates of version 2 of Yjs, and documents within documents, which are kept and passed on but cannot be opened.
- Work for several tasks at once: keep a `Doc` in a `Mutex`, or with one task.
