# meilisearch

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/meilisearch-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for Meilisearch:** search that forgives typing mistakes and answers while people type, among things that are structs of yours.

```sh
suraes add meilisearch        # or meilisearch@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.meilisearch
import pkg.meilisearch.{Found}
import pkg.meilisearch.filter as f

@derive(Json)
struct Book {
    id: Int
    title: String
    genre: String
    year: Int
}

fun main() -> Result[(), Error] {
    let server = meilisearch.connect("http://127.0.0.1:7700", key: "the master key")?
    let books = server.index("books")?
    books.setup(key: "id", words: ["title"], filters: ["genre"], sorts: ["year"])?
    books.putAll([Book(id: 1, title: "The old man and the sea", genre: "novel", year: 1952)])?

    let found: Found[Book] = books.search("old mna", filter: f.equals("genre", "novel"))?
    print(found.hits[0].doc.title)
    ok(())
}
```

One client is enough for all tasks of a program.

## Writes that did not work are errors

Meilisearch accepts a write first and does it later, so a mistake in it normally goes unnoticed. Here `put`, `putAll`, `change`, `delete` and `setup` wait until
the server is done, and what it could not do is an error with its reason. When speed matters more, go on at once and wait for the last one:

```suraes
var last = 0
for part in parts {
    last = books.putAll(part, wait: false)?
}
server.wait(last)?
```

That waits for all of them, but tells only whether the last one worked. `server.task(id)` tells it for any other.

## Searching

| | |
|---|---|
| `filter:` | which documents count, see below |
| `sort: ["-year"]` | by a field; `-` for the largest first |
| `limit:`, `from:` | how many, and after how many |
| `page:` | pages instead: then `total` is exact, otherwise it is an estimate |
| `counts: ["genre"]` | how many of what was found have each value, in `found.counts`; for numbers also the smallest and largest, in `found.ranges` |
| `highlight: ["title"]` | the text with `<em>` around the found words, in `hit.marked`. Everything else in it is escaped, so it can go into a page as it is |
| `crop: 20` | only so many words around what was found |
| `strict: true` | all words must be there |
| `least: 0.5` | only what fits this well, from 0 to 1 |
| `meaning:`, `blend:`, `vector:` | also by meaning, with an embedder of the index |

`similar` finds what is like a document, `values` looks among the values of a field.

## Filters

`import pkg.meilisearch.filter as f`

```suraes
f.all([
    f.oneOf("genre", ["novel", "poetry"]),
    f.range("year", from: 1950.0, below: 2000.0),
    f.none(f.equals("author", name)),
])
```

There are also `is` (numbers and yes or no), `any`, `begins`, `near` (a place), `has`, `isNull` and `isEmpty`. What somebody typed is always a value and never becomes a part of the
filter; only `raw` takes the language of Meilisearch itself.

## New content without a gap

```suraes
books.rebuild { fresh -> fresh.putAll(allBooks()) }?
```

Until everything is in, the old documents are found; then the new ones, in one step. If something fails, the old ones stay.

## Everyone sees only their own

A browser may ask Meilisearch itself, with a ticket that your server makes for one person:

```suraes
let key = server.makeKey("web", indexes: ["orders"])?     // once
let ticket = meilisearch.ticket(key, ["orders": f.is("customer", .int(17))], seconds: 3600)?
```

Whatever is asked with it, only the orders of customer 17 are found. An empty `Filter()` lets everything through.

## The rest

| | |
|---|---|
| `setup` | makes the index and its settings, right at every start: what is as it was is not done again |
| `get`, `each`, `count` | one document, all of them, how many |
| `change` | some fields only |
| `delete`, `deleteWhere`, `clear` | by id, by filter, all |
| `drop` | the index itself |
| `indexes`, `swap`, `version` | of the server |
| `makeKey`, `keys`, `dropKey` | keys that may do only some things |
| `request` | any other request of the API |

Many documents are cut into requests of a good size. A request is sent again when the server is busy or away, if that can do no harm.

## What it does not do

- No functions for snapshots, dumps, webhooks, chats, and searching several indexes in one request: `request` does those.
- It starts no server.

## Tested

With Meilisearch 1.60.2 itself, on arm64 and x86-64: every kind of search and filter above, 20,000 documents, a rebuild while others search,
keys and tickets, and vectors that the program brings along. A server that is busy or hangs up was played by the tests.

Not tried: Meilisearch Cloud, and embedders that ask a model somewhere else. Its speed is not measured yet.

```sh
MEILI_URL=http://127.0.0.1:7700 MEILI_KEY=… suraes test     # without them, only the tests that need no server run
```

## Trademarks

This is an independent client for [Meilisearch](https://www.meilisearch.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Meilisearch. Meilisearch is a trademark of Meili SAS.
