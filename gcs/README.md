# gcs

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.1" src="https://img.shields.io/badge/gcs-v0.1.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**An upload goes on where it was, also after the program was killed:** Google Cloud Storage with your own structs, files whose checksum is compared on both ways, and writes of which no answer can get lost unnoticed.

```sh
suraes add gcs           # or gcs@0.1.1
```

Needs Suraes 0.7.

```suraes
import pkg.gcs

@derive(Json)
struct Order {
    id: Int
    total: Double
}

fun main() fails {
    let store = gcs.connect()?
    let shop = store.bucket("ann-shop")?
    shop.make(location: "EU")?

    shop.put("orders/7.json", Order(id: 7, total: 12.5))?
    let o: Order? = shop.get("orders/7.json")?      // nil when it is not there
    print(o?.total ?? 0.0)

    shop.putFile("films/trip.mp4", "/home/ann/trip.mp4")?
    print(shop.link("films/trip.mp4", seconds: 3600)?)
}
```

`connect()` finds who is logged in, as Google's own libraries do: the key file in `GOOGLE_APPLICATION_CREDENTIALS`, the person who ran `gcloud auth application-default login`, or the account of the computer in Google's cloud. By hand: `connect(account: "key.json")`. For a bucket that everybody may read: `connect(isAnyone: true)`. With `STORAGE_EMULATOR_HOST` it talks to a server for tests.

## Large files

```suraes
let r = shop.putFile("films/trip.mp4", "/home/ann/trip.mp4", onProgress: { n, all -> print("{n} of {all}") })?
print("{r.sent} of {r.blob.size} bytes were sent")
shop.getFile("films/trip.mp4", "/tmp/trip.mp4")?
```

A file of more than 8 MB goes in pieces, never all in memory. Google says how much of it has arrived, so:

- when the line breaks in the middle of a piece, only what is missing is sent;
- when the program ends, or the computer does, the next `putFile` of the same file on this computer goes on where it was, for a week. The address of the upload is written down for that in the folder for caches, readable by your user only (`connect(notes:)` names another folder);
- a large file that is there already, with the same checksum, is not sent again.

Google compares the checksum of the whole (CRC-32C) before others see the object. On the way back it is compared here: `getFile` gets parts by several tasks, all of one version, and puts the file in its place when it is whole and right.

| | |
|---|---|
| `write(name) { w -> w.write(data)?; ok(()) }` | piece by piece, when the size is not known; if your function fails, nothing changes |
| `pieces(name) { data -> … }` | the pieces in order, for more than fits in memory |
| `bytesAt(name, at, count)` | a part; its checksum cannot be compared |

## Changes that nobody loses

```suraes
let c = shop.change("count.json") { old: Count? -> ok(Count(n: (old?.n ?? 0) + 1)) }?
print(c.n)
```

`change` reads, lets your function change it, and writes only if nobody was faster; otherwise it does so again. Every write takes such a condition: `only: .absent`, or `only: .same(version)` with the version that `put` and `info` give. `e.isChanged()` tells that it did not hold.

When the answer to such a write gets lost, sending it again would say "somebody was faster", though it was you. Here each has a mark, in the metadata as `suraes_write`, by which it is known again. If somebody else wrote in between, nobody can say what was, and that is an error of its own: `.unsure`.

Google takes about one write a second to the same object, so a counter that many programs change belongs in a database.

## Links

| | |
|---|---|
| `link(name, seconds:, saveAs:)` | to get an object, without an account |
| `uploadLink(name, seconds:)` | to send one, with `PUT` |

They hold for at most seven days. With a key file they are made here, without asking anybody. A computer in Google's cloud lets Google sign; its account needs the role Service Account Token Creator for itself. A person who is logged in cannot sign.

## Order

`info(name)`, `list(prefix)`, `each(prefix) { b -> true }` for more than fits in memory, `folder(name)` with the folders in it, `delete`, `deleteAll(prefix)`, `copy(from, to, into: other)`, `move(from, to)`, `setStorage(name, .coldline)`; for buckets `make`, `exists`, `remove`, and `store.buckets()`.

## Errors

`GcsError`: `.refused(status, reason, message)` with Google's own words, `.connect`, `.unsure`, `.damaged` (a checksum is wrong), `.shape` (the object does not fit the struct), `.invalid`, `.answer`. What does no harm twice is tried up to six times, with pauses.

## What was tried

The tests run against the server that Google publishes for tests of its own libraries (storage-testbench), on macOS (arm64 and x86-64) and Linux (arm64). Among them: a line that is cut in the middle of a piece, answers that are thrown away, a server that fails with 503 after part of a piece, and downloads with broken bytes. By hand: an upload of 300 MB whose program was killed after 100 MB sent only the other 191 MB; and the three logins and their links against a page of our own that gives the passes, with Google's published examples for the signature.

With Google's real service only reading was tried, from a public bucket: lists, a file of 45 MB in several parts with its checksum, and what it says about objects and buckets that are not there.

Not tried: an account in Google's cloud, so no write to the real service, and none of the logins there. Its speed is not measured yet.

Not there: logins of other clouds (workload identity federation) and in the name of another account, old versions and deleted objects, keys of your own, notifications, adding to the end of an object, and locks: Google Cloud Storage has none of its own; the package [lease](../lease) has them.

## Trademarks

This is an independent client for [Google Cloud Storage](https://cloud.google.com/storage), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Google. Google Cloud and Google Cloud Storage are trademarks of Google LLC.
