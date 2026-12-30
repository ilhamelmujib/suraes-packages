# files

**Files under a key, in a folder, in a bucket of S3 or in memory.** Which one it is stands in an address, so the same program runs on a laptop, in a test and in production. It uses the package [s3](../s3).

```sh
suraes add files           # or files@0.1.0
```

Needs Suraes 0.7.

## Quick start

```suraes
import pkg.files

fun main() -> Result[(), Error] {
    let store = files.open("file:./files")?
    store.put("invoices/7.pdf", data)?
    let same = store.get("invoices/7.pdf")?
    for f in store.list("invoices/")? {
        print("{f.key}: {f.size} bytes")
    }
    store.delete("invoices/7.pdf")?
    ok(())
}
```

| Address | |
|---|---|
| `file:./files`, `file:/srv/files` | a folder, made with the first file |
| `s3://bucket`, `s3://bucket/folder` | Amazon S3, with `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` and `AWS_REGION` from the environment |
| `s3://bucket?endpoint=http://127.0.0.1:9000` | another server that speaks as S3 does |
| `memory:` | for tests: empty each time |

With [config](../config) the address is a setting: `files.open(c.filesUrl, create: true)?`. `create` makes the bucket when it is not there.

## Links

```suraes
let l = store.link("invoices/7.pdf", minutes: 10)?      // anybody who has it can read the file, for ten minutes
```

A bucket gives its own. A folder needs your server to hand the files out, here with [web](../web):

```suraes
let store = files.open("file:./files", links: Links(base: "https://shop.com/files", secret: secret))?

app.get("/files/*key") { req ->
    let key = req.param("key")
    if !store.isLinked(key, req.query("until"), req.query("sign")) {
        return err(req.fail(403, "this link is over"))
    }
    ok(web.Response(status: 200, headers: files.headers(key), body: .bytes(store.get(key)?)))
}
```

[`examples/links/src/main.sur`](examples/links/src/main.sur) is the whole server. `files.headers` says what the file is by its name, and lets a browser save pages and SVG instead of showing them: those of a stranger could run code as if it was yours.

## What it takes care of

- **A whole file or none.** In a folder it is written beside its place, brought to the disk and then renamed.
- **Keys stay inside.** `../x`, `/etc/passwd`, `a//b`, a part that begins with a dot, `\` and `:` are refused in every place, so what works in a test works in a bucket.
- **One that is not there** is `.notFound`, and `e.isNotFound()` tells it from a disk that is full or a network that is away.

## A place of your own

Write a class with the six functions of `files.Place`, and give it to `files.over(place)`. The keys it gets are checked already.

## Limits

- A file is in memory as a whole while it is kept or read. For large ones use `putFile` and `getToFile` of [s3](../s3).
- A folder does not keep the `type` of a file: `headers` goes by the end of the key.
- In a folder, `a` and `a/b` cannot both be files, and on a Mac or Windows `A` and `a` are the same one. In a bucket they are not.
- Folders that became empty stay.
- Tried with SeaweedFS, not with Amazon itself.
