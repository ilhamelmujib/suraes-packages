# pgvector

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.1" src="https://img.shields.io/badge/pgvector-v0.1.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-PostgreSQL%20%2B%20pgvector-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Vectors in PostgreSQL.** Keep embeddings next to the rows they describe and find the
nearest with [pgvector](https://github.com/pgvector/pgvector): `vector`, `halfvec`,
`sparsevec` and bit vectors, in pgvector's binary form both ways, on the
[`postgres`](../postgres/) package. HNSW and IVFFlat indexes, search tuning (`ef_search`,
iterative scans), bulk loading with binary COPY, and reciprocal rank fusion for hybrid
search (vectors and full-text together).

## Benchmarks

The same workloads with [pgvector-go](https://github.com/pgvector/pgvector-go) 0.4.1 on pgx
v5.13 (Go) and [pgvector-rust](https://github.com/pgvector/pgvector-rust) 0.4.2 on
tokio-postgres 0.7.19 (Rust), each in pgvector's binary form both ways, against one
PostgreSQL 18 with pgvector 1.0 in Docker on the same machine (Apple M5, macOS, loopback,
best of 3 runs, each client in a process of its own). [bench/](bench/) has the programs and
how to run them; [bench/RESULTS.md](bench/RESULTS.md) has every table, with latencies.

| Workload | Suraes | Go | Rust |
|---|---:|---:|---:|
| insert a 1536-d vector, one at a time (rows/s) | 4,399 | **4,403** | 4,098 |
| insert a 1536-d vector from 16 tasks (rows/s) | 18,487 | 18,119 | **19,903** |
| COPY 50,000 rows of 768-d vectors (rows/s) | **91,624** | 90,016 | 80,782 |
| read 50,000 rows of 768-d vectors (rows/s) | **97,689** | 90,826 | 89,084 |
| nearest 10 of 100,000 (HNSW, cosine), one at a time (queries/s) | **1,360** | 1,327 | 1,314 |
| nearest 10 of 100,000 from 16 tasks (queries/s) | **7,544** | 7,368 | 6,789 |
| search p99, one at a time (µs, lower is better) | **1,008** | 1,037 | 1,045 |
| encode a 1536-d vector, no server (vectors/s) | 342,466 | **1,311,046** | 906,331 |
| decode a 1536-d vector, no server (vectors/s) | 339,859 | 361,801 | **1,699,813** |
| peak memory, read (MB) | **5** | 19 | 7 |

Where it is behind: the vector codecs. Encoding a 1536-dimension vector takes 2.9 µs here
against 0.8 µs in Go and 1.1 µs in Rust, and decoding 2.9 µs against 0.6 µs in Rust (Go's
is level): a loop of Suraes is slower per number than theirs, even with the float
conversion done with integers. On the wire this is a few µs in a round trip of hundreds,
so it hardly shows, but 16 tasks inserting at once are 7% behind Rust (19,903 rows/s) with a
higher p99 (3.8 ms against 2.8), and Go is level on single inserts (0.1%). In client CPU,
Rust is lower on 16-task inserts and searches, and Go and Rust spend far less on single
inserts (28–38 µs against 206) and on the read (10–13 µs a row against 35): the `postgres`
package looks for a reply for up to 200 µs before it sleeps, which buys latency with CPU.
Rust needs 8 MB with 16 tasks against 27–30 MB here. Suraes is ahead on COPY, the read and
every search row, and in memory for one connection.

## Install

```sh
suraes add pgvector                # or pgvector@0.1.1
```

pgvector 0.1 needs Suraes 0.6 and PostgreSQL with the pgvector extension (0.7 or newer for
`halfvec`, `sparsevec` and bit indexes; 0.8 for iterative scans).

## Quick start

```suraes
import pkg.postgres
import pkg.pgvector
import pkg.pgvector.{Vector, Distance}

fun main() -> Result[(), Error] {
    let db = postgres.poolUrl("postgres://app:secret@127.0.0.1:5432/app")?
    db.with { c -> pgvector.createExtension(c) }?      // needs the right to create it
    pgvector.register(db)?                              // vectors in binary from now on

    db.batch("CREATE TABLE IF NOT EXISTS items (id bigserial PRIMARY KEY, embedding vector(3))")?
    db.execute("INSERT INTO items (embedding) VALUES ($1)", [Vector.of([1.0, 2.0, 3.0]).value()])?
    db.with { c -> pgvector.createIndex(c, "items", "embedding", Distance.l2) }?

    let q = Vector.of([1.0, 2.0, 2.5])
    let rows = db.with { c ->
        c.query("SELECT id, embedding FROM items ORDER BY embedding <-> $1 LIMIT 5", [q.value()])
    }?
    for i in 0..<rows.count {
        let v = pgvector.vectorAt(rows.row(i), 1)?
        print("{rows.row(i).intAt(0)?}: {v.toList()} at {v.l2Distance(q)}")
    }
    ok(())
}
```

More in [examples/](examples/): [search.sur](examples/search.sur) (an index and a search),
[hybrid.sur](examples/hybrid.sur) (vectors and full-text merged by rank fusion),
[load.sur](examples/load.sur) (100,000 vectors by COPY, then the index),
[quantize.sur](examples/quantize.sur) (bit vectors searched first, re-ranked by the full
vectors).

## What it does

| | |
|---|---|
| Types | `Vector` (`vector`), `HalfVector` (`halfvec`, 16-bit floats), `SparseVector` (`sparsevec`), `Bit` (`bit`, for binary quantization) |
| Parameters | `v.value()`: a `postgres.Value` in pgvector's binary form; `$1::vector` where the statement does not say the type |
| Results | `pgvector.vectorAt(row, k)`, `vector(row, "column")`, `optionalVectorAt`, `halfVectorAt`, `sparseVectorAt`, `bitAt`: binary or text, whichever came |
| Registering | `pgvector.register(pool)` / `registerClient(c)`: looks up the types' OIDs (`to_regtype`) and asks for their values in binary |
| COPY | `c.copyRows(table, columns) { w -> … pgvector.write(w, v) … }`: binary COPY after `register`, text before |
| Indexes | `createIndex(c, table, column, Distance.cosine, index=hnsw(m, efConstruction))` or `ivfflat(lists)`; `indexSql` for a migration file |
| Search | `Distance.l2 / cosine / innerProduct / l1 / hamming / jaccard` with `.operator()` (`<=>`, …) and `.ops(type)`; `tune(c, efSearch=, probes=, iterative=)` |
| Hybrid search | `fuse([vectorIds, keywordIds], k=60, limit=10)`: reciprocal rank fusion |
| On the client | `l2Distance`, `cosineDistance`, `innerProduct`, `l1Distance`, `norm`, `normalized`; `hammingDistance`, `jaccardDistance`; `Bit.quantize` |

## Guides

### Binary or text

pgvector's types belong to an extension, so their OIDs differ from one database to the
next. `pgvector.register(pool)` asks the database once (`to_regtype('vector')`, …) and
tells every connection of the pool, now and later, to ask for those types in binary: 4
bytes a number (2 for `halfvec`) rather than its digits, read without parsing, and the same
for COPY. A statement asks for its formats when it is prepared, so the first run of a
statement on a connection still gets text; this package reads both, and gives the same
numbers either way (each rounded to the 32-bit float the server keeps).

Without `register`, everything works in text: parameters still go in binary (the server
reads them by the type the statement needs), results and COPY in text.

### Parameters and types

`v.value()` leaves the type to the server, which finds it from where the parameter goes: a
column (`INSERT … VALUES ($1)`, `embedding <=> $1`). Where the statement does not tell,
say it: `SELECT $1::vector <=> $2::vector`. A `Bit` goes as text: write `$1::bit(n)`.

### Indexes and filters

An HNSW index gives the nearest rows of the whole table, then `WHERE` drops those that do
not match: with a strict filter, too few rows are left. pgvector 0.8's iterative scans keep
reading the index until there are enough; turn them on for a transaction:

```suraes
db.transaction { c ->
    pgvector.tune(c, efSearch=100, iterative="strict_order")?
    c.query("SELECT id FROM chunks WHERE tenant_id = $1 ORDER BY embedding <=> $2 LIMIT 10", [tenant, q.value()])
}?
```

Build an index after loading the rows when you can (`load.sur`): it is faster than keeping
it up row by row. Give the build memory (`SET maintenance_work_mem = '1GB'`).

### Hybrid search

A vector search finds passages that mean the same; a full-text search finds the exact
words, product names and codes that embeddings blur. Run both and merge their id lists with
`fuse`: each id scores `1 / (60 + rank)` in each list it is in (`hybrid.sur`).

## Tests

`suraes test` runs the codec tests on their own. With `PG_URL` set to a database where
pgvector can be created, it also runs the tests against that server (they make and drop
tables of their own).

## Trademarks

This is an independent client for [pgvector](https://github.com/pgvector/pgvector), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the pgvector project. Postgres, PostgreSQL and the Slonik Logo are trademarks or registered trademarks of the PostgreSQL Community Association of Canada.
