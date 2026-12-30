# upload

Files that people send to a server made with [`web`](../web): checked by what is in them, kept with
[`files`](../files), and for large ones in pieces that go on after a break. Like Multer and tus.

```sh
suraes add upload               # writes upload = "0.1" in suraes.toml
```

## In a form

```suraes
import pkg.upload
import pkg.upload.{Rules}

const PHOTO = Rules(kinds: upload.PICTURES, most: 5 * upload.MB)

app.post("/photos") { req ->
    let photo = upload.read(req, PHOTO)?.file("photo")?
    let key = photo.keep(store, under: "photos")?      // photos/3f…a1.png
    web.json(key, status: 201)
}
```

- **The kind is read from the bytes.** A page called `cat.png` is refused, and `photo.type()` is what the file is, not
  what the client said.
- **It stops at the limit**: the rest of a file that is too large is not read.
- **The key is made here**, and nobody can guess it. `photo.name` is the name it had, without folders, for showing.
- `read(…).field("title")` is what was typed beside it; `all("photos")` are several files (`Rules(…, files: 5)`).
- An error knows its answer: `e.status()` is 413, 415 or 422, and `e.message()` is a sentence for the person.

`PICTURES`, `SOUNDS`, `VIDEOS` and `PAPERS` are lists of kinds; `[.png, .pdf]` is one of your own.
`upload.check(data, name, rules)` checks bytes that came some other way.

## In pieces, for large files

```suraes
let films = upload.resumable(store, Rules(kinds: upload.VIDEOS, most: 200 * upload.MB)) { req -> userOf(req) }

app.mount("/uploads", films.routes())

app.post("/films/:id") { req ->                        // the app says what the upload is for
    let film = films.take(req.param("id"), userOf(req))?
    let key = film.keep(store, under: "films")?
    films.forget(req.param("id"), userOf(req))?
    web.json(key, status: 201)
}
```

These are the routes of the protocol [tus 1.0](https://tus.io), with creation and termination, so there are clients for
browsers, iOS and Android. An app in Suraes uses the one in this package:

```suraes
import pkg.upload.client
import pkg.upload.client.{Way}

let id = client.send("https://api.test/uploads", path, way: Way(headers: ["authorization": "Bearer {token}"]), onSent: { part -> … })?
```

- After a break it goes on by itself, with growing pauses. What had arrived is not sent again.
- `onStarted` tells the address of the upload. Keep it, and `Way(goOn: address)` goes on after the app was closed.
- A wrong kind is refused at the first piece, and not after 200 MB.
- An upload is there only for the one who began it.
- The pieces are in `store`: with a bucket, any of your servers can go on with any upload.
- Call `films.sweep()` once an hour: it drops what was begun a day ago and never taken.

## What it does not do

- It does not look for viruses, and does not change pictures or films. [`image`](../image) makes small pictures.
- The kind says what a file is, not that all of it is in order. SVG is not among the kinds: it can hold code.
- A file is in memory as a whole when it is checked, also one that came in pieces: mind `most`.
- A browser on another domain needs the tus headers in `Access-Control-Expose-Headers`, which `web.cors` does not send.

[examples/photos.sur](examples/photos.sur) is a whole server. [helpdesk](../examples/helpdesk) and
[voice-feed](../examples/voice-feed) take their files with this package.
