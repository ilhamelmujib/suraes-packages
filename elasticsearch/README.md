# elasticsearch

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/elasticsearch-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="works with" src="https://img.shields.io/badge/works%20with-Elasticsearch%209%20%C2%B7%20OpenSearch%203-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for Elasticsearch and OpenSearch:** your structs in, your structs back, and queries without writing JSON. No other package.

```sh
suraes add elasticsearch         # or elasticsearch@0.1.0
```

Needs Suraes 0.7.

## Searching

```suraes
import pkg.elasticsearch
import pkg.elasticsearch.{Found}
import pkg.elasticsearch.query as q

@derive(Json)
struct Book {
    title: String
    year: Int
}

fun main() -> Result[(), Error] {
    let es = elasticsearch.connect("http://127.0.0.1:9200", user: "elastic", password: "secret")?
    es.put("books", "1", Book(title: "The old man and the sea", year: 1952), refresh: true)?

    let found: Found[Book] = es.search("books", q.match("title", "sea"), highlight: ["title"])?
    print("{found.total} found")
    for h in found.hits {
        print("{h.doc.year}: {h.pieces.get("title")}")      // The old man and the <em>sea</em>
    }
    ok(())
}
```

Queries go into each other:

```suraes
q.within(q.matchAny(["title^3", "body"], "old sea", typos: true), [
    q.equals("language", "en"),
    q.range("year", from: 1950, below: 2000),
])
```

| | |
|---|---|
| Words | `match`, `matchAny`, `phrase`, `typing` (while somebody types) |
| Exact | `equals`, `oneOf`, `range`, `prefix`, `like`, `has`, `ids` |
| Together | `all`, `any`, `none`, `within` (filters, which are faster) |
| Anything else | `raw("…")` with the server's JSON |

`search` takes `size`, `from`, `sort=["-year"]`, `highlight`, `groups` and `countAll`. For everything, however much, there is `each`:

```suraes
es.each[Book]("books", q.everything()) { h -> out.write(h.doc) }?
```

It reads the index as it was at the beginning, also while others write.

## Counting

```suraes
import pkg.elasticsearch.group

let found: Found[Book] = es.search("books", q.everything(), size: 0, groups: [
    "languages": group.values("language", inside: ["cheapest": group.min("price")]),
])?
for b in found.groups.buckets("languages") {
    print("{b.key}: {b.count}, from {b.groups.number("cheapest")}")
}
```

`values`, `steps`, `dates`, `sum`, `average`, `min`, `max`, `distinct`, and `raw`.

## Writing

```suraes
let w = es.writer("books")                     // many documents in few requests
for b in books {
    w.put(b.isbn, b)?
}
let r = w.finish()?
print("{r.written} written, {r.failed.count} failed")      // each with its id and the reason

let got = es.get[Book]("books", "1")? ?? return ok(())
es.put("books", "1", changed, over: got)?       // a conflict, if somebody was faster
```

`put`, `add`, `create`, `change`, `delete` and `deleteWhere` write single documents. What is written is found after a second at most, or at once with
`refresh=true`.

`es.createIndex("books-2", fields: ["title": "text", "language": "keyword"])` makes an index, and `es.point("books", "books-2")` changes a name over to it
in one step.

## Good to know

- Errors are an `EsError`: `.connect`, `.server(status, kind, reason)`, `.answer`, `.invalid`; `isConflict()` and `isMissing()` for the frequent ones.
- When the server is busy a request is sent again, three times by default. After a connection that broke, only if a second time does no harm: `add` and
  `create` are not repeated then.
- Several nodes of a cluster go into one address with commas, and take turns: `connect("https://a:9200,https://b:9200")`.
- `connect(…, apiKey: "…")` for API keys. For the certificate that Elasticsearch makes itself: `roots=x509.parsePem(…)`.
- Whole numbers keep all their digits; the numbers of groups are `Double`.

## Limits

- No typed functions for vectors, geography, ES|QL, or managing the cluster: `raw` and `request` reach them.
- No sign-in for Amazon's OpenSearch Service with IAM keys.
- The answer to a search is in memory as a whole: keep `page` of `each` small for large documents.

## How it was checked

The same tests ran against Elasticsearch 9.6.0 and OpenSearch 3.10.1, each a single server on one machine: every query and group above, 10,000 documents
written by four tasks and read while others changed them. What happens when a server is busy or hangs up was tried with one played by the tests. Not tried:
a cluster of several nodes, TLS, API keys, Elasticsearch 8. The speed was not measured.

## Trademarks

This is an independent client for [Elasticsearch](https://www.elastic.co/elasticsearch), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Elastic. Elasticsearch is a trademark of elasticsearch B.V., registered in the U.S. and in other countries.
