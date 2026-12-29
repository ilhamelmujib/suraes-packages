# qdrant

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/qdrant-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for Qdrant, the vector database:** search by meaning, by words, or by both at once, among things that are structs of yours.

```sh
suraes add qdrant             # or qdrant@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.embed
import pkg.qdrant
import pkg.qdrant.{Point}
import pkg.qdrant.query as q

@derive(Json)
struct Note {
    text: String
}

fun main() -> Result[(), Error] {
    let model = embed.load("intfloat/multilingual-e5-small")?
    let db = qdrant.connect("http://localhost:6333")?
    db.create("notes", size: 384)?

    let texts = ["Kucing perlu air bersih.", "The stock market fell."]
    let vectors = model.passages(texts)
    db.putAll("notes", [for i in 0..<texts.count { Point(id: .number(i), vector: .dense(vectors[i]), doc: Note(text: texts[i])) }])?

    let hits: [qdrant.Hit[Note]] = db.search("notes", q.near(model.query("how do I look after a cat?")), limit: 1)?
    print(hits[0].doc.text)
    ok(())
}
```

The vectors here come from [embed](../embed/), which runs in your own program. Those of [openai](../openai/) and [gemini](../gemini/) work the same.
One client is enough for all tasks of a program.

## By meaning and by words

A model finds what means the same, but overlooks names, codes and rare words. Counting words is the other way round. Together they find more:

```suraes
db.create("docs", spaces: ["meaning": .dense(384), "words": .words])?
db.put("docs", Point(id: qdrant.idOf("guide.md"), vector: .named(["meaning": .dense(v), "words": .text(text, language: "indonesian")]), doc: Note(text: text)))?

let both = q.fuse([q.near(question, on: "meaning"), q.words("galat E-1042", on: "words", language: "indonesian")])
let hits: [qdrant.Hit[Note]] = db.search("docs", both)?
```

The server counts the words (BM25), so there is nothing else to install.

## What to look for

`import pkg.qdrant.query as q`

| | |
|---|---|
| `q.near(vector)`, `q.nearPoint(id)` | near a vector, or near a point that is stored |
| `q.words(text, on:)` | texts with these words |
| `q.fuse([…])` | several searches as one list; `weights:` makes some count more |
| `q.rerank(first, then:)` | a quick search, then a careful look at the best of it |
| `q.like(ids, unlike:)` | like some points, unlike others: suggestions |
| `q.varied(vector, variety:)` | near, but not ten times the same |
| `q.by("year", down: true)`, `q.random()` | by a field, or any |

## Which points count

`import pkg.qdrant.filter`

```suraes
filter.all([
    filter.equals("lang", "id"),
    filter.range("year", from: 2020),
    filter.none([filter.equals("author.name", "Budi")]),
])
```

There are also `oneOf`, `noneOf`, `any` (with `least:`), `words`, `phrase`, `around` (a place), `count` (the items of a list), `isEmpty`, `ids` and
`inside` (one item of a list fits all of it). Name the fields you filter by in `create(fields: ["lang": .keyword])`: then it is fast.

## The client

| | |
|---|---|
| `create` | makes a collection, unless it is there: right at every start. An error if its vectors have another size |
| `put`, `putAll` | stores points, over those with the same id; many are cut into requests of a good size |
| `get`, `delete`, `deleteWhere` | by id, or all that fit a filter |
| `change`, `changeWhere` | some fields only |
| `search`, `searchAll` | one search, or several in one request |
| `searchGroups` | the best few for each value of a field: three passages of each document |
| `count`, `tally` | how many points, and how many for each value of a field |
| `each` | all points, page after page |
| `point` | lets a name stand for a collection: fill a new one, then change over |
| `request` | any other request of the API |

**Ids** are numbers or UUIDs. `qdrant.idOf("guide.md")` makes one from any text, always the same, so storing a file again replaces it.

`create(compact: true)` keeps a quarter of the vectors' size in memory and the exact ones on disk.

A request is sent again when the server is busy or away, if that can do no harm. All changes are finished when the call returns.

## What it does not do

- HTTP only, not gRPC.
- No functions for snapshots and shards: `request` does those.
- Models that Qdrant Cloud runs itself have no function either.

## Tested

With Qdrant 1.21: every kind of query and filter above, vectors of every kind, 5,000 points, 16 tasks at once, ids that need all 64 bits, and a wrong key.
A server that is busy, away or hangs up was played by the tests.

Not tried: Qdrant Cloud, and a cluster. Its speed is not measured yet.

```sh
QDRANT_URL=http://localhost:6333 suraes test     # without it, only the tests that need no server run
```

## Trademarks

This is an independent client for [Qdrant](https://qdrant.tech/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Qdrant. Qdrant is a trademark of Qdrant Solutions GmbH.
