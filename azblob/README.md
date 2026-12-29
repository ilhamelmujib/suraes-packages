# azblob

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/azblob-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A file that is sent again sends only what is not there yet:** Azure Blob Storage with your own structs, large files that go on after a break, and writes of which no answer can get lost unnoticed.

```sh
suraes add azblob           # or azblob@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.azblob

@derive(Json)
struct Order {
    id: Int
    total: Double
}

fun main() fails {
    let store = azblob.connect()?
    let shop = store.container("shop")?
    shop.make()?

    shop.put("orders/7.json", Order(id: 7, total: 12.5))?
    let o: Order? = shop.get("orders/7.json")?      // nil when it is not there
    print(o?.total ?? 0.0)

    shop.putFile("films/trip.mp4", "/home/ann/trip.mp4")?
    print(shop.link("films/trip.mp4", seconds: 3600)?)
}
```

`connect()` takes the connection string in `AZURE_STORAGE_CONNECTION_STRING`, or the account in `AZURE_STORAGE_ACCOUNT`. Without a key it finds who is logged in, as Microsoft's own libraries do: a program with a secret, one in Kubernetes,
the identity of the computer or app in Azure, or the person who ran `az login`. By hand: `connect("https://ann.blob.core.windows.net", key: key)`, a connection string, or an address that is a link.

## Large files

```suraes
let r = shop.putFile("films/trip.mp4", "/home/ann/trip.mp4", onProgress: { n, all -> print("{n} of {all}") })?
print("{r.sent} of {r.size} bytes were sent")
shop.getFile("films/trip.mp4", "/tmp/trip.mp4")?
```

A large file goes in blocks of 8 MB, several at a time, never all in memory. The name of a block says what is in it. So:

- when the program ends in the middle, or the computer does, the next `putFile` goes on where it was;
- a file that changed a little sends the blocks that changed. A block is compared at its place, so a byte put in at the front changes them all;
- two programs that send different files to one name never make a mix of them: one of the two is there in the end.

Others see a blob when it is whole. A blob that changes while it is read gives an error or is read anew, never half of each. `getFile` puts the file in its place when all of it is there.

| | |
|---|---|
| `write(name) { w -> w.write(data)?; ok(()) }` | piece by piece, when the size is not known; if your function fails, nothing changes |
| `pieces(name) { data -> … }` | the pieces in order, for more than fits in memory |
| `bytesAt(name, at, count)` | a part |

## Changes that nobody loses

```suraes
let c = shop.change("count.json") { old: Count? -> ok(Count(n: (old?.n ?? 0) + 1)) }?
print(c.n)
```

`change` reads, lets your function change it, and writes only if nobody was faster; otherwise it does so again. Every write takes such a condition: `only: .absent`, or `only: .same(tag)` with the tag that `put` and `info` give. `e.isChanged()` tells that it did not hold.

When the answer to such a write gets lost, sending it again would say "somebody was faster", though it was you. Here each has a mark, in the metadata as `suraes_write`, by which it is known again. If somebody else wrote in between, nobody can say what was, and that is an error of its own: `.unsure`.

`append(name, data)` and `appendText` add to the end, for logs that many programs write: whole, and once. If an answer gets lost while another program adds exactly the same bytes, the two can be taken for one.

## Locks

```suraes
let lock = shop.hold("report.json", wait: 60.0)?
shop.put("report.json", report, held: lock)?
lock.release()
```

While it is held, Azure itself refuses every write to this blob that comes without the lock, so a program that stood still and does not know yet that others have it does no harm: it gets `.lost`. The lock is renewed until you release it; when your program is gone, others can have it after `seconds:` (30).

## Links

| | |
|---|---|
| `link(name, seconds:, saveAs:)` | to get a blob, without an account |
| `uploadLink(name, seconds:)` | to send one, with `PUT` and the header `x-ms-blob-type: BlockBlob` |
| `containerLink(seconds:, canWrite:)` | for another program: `connect(link)` |

They are made here, without asking the server. Without the key of the account, Azure lends a key for them, and they last at most six days.

## Order

`info(name)`, `list(prefix)`, `each(prefix) { b -> true }` for more than fits in memory, `folder(name)` with the folders in it, `delete`, `deleteAll(prefix)`, `copy(from, to, into: other)`, `setTier(name, .cool)`; for containers `make`, `exists`, `remove`, and `store.containers()`.

## Errors

`BlobError`: `.refused(status, code, message)` with Azure's own code, `.connect`, `.unsure`, `.lost`, `.busy`, `.shape` (the blob does not fit the struct), `.invalid`, `.answer`. What does no harm twice is tried up to five times, with pauses. When the clock of the computer is wrong, that of the server is used.

## What was tried

The tests run against Azurite 3.38, the server that Microsoft publishes for tests, on macOS (arm64 and x86-64) and Linux (arm64). Among them: a line that throws away answers, two programs that send different files to one name, a lock that is broken and taken by another, and blocks that other programs left. By hand: an upload of 300 MB whose program was killed after 13 blocks sent the other 157 MB, and logins with a secret, with a file of Kubernetes and with the identity of an app, over https against Azurite and a page of our own that gives the passes.

Not tried: an account in Azure itself, with its logins, the identity of a virtual machine, and `az login`. The answer to a wrong clock is tried only against a server of our own.

Its speed is not measured yet. Snapshots, versions, tags, page blobs, blobs of folders with rights of their own (Data Lake), queues and tables are not there.

## Trademarks

This is an independent client for [Azure Blob Storage](https://azure.microsoft.com/products/storage/blobs), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Microsoft. Microsoft and Azure are trademarks of the Microsoft group of companies.
