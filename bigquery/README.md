# bigquery

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/bigquery-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A lost answer never loads or changes anything twice:** Google BigQuery with your own structs for rows, a limit on what a query may cost, and structs loaded into tables as Parquet, which BigQuery takes for free.

```sh
suraes add bigquery           # or bigquery@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.bigquery

@derive(Record, Json)
struct Trip {
    id: Int
    city: String
    km: Double?
    tags: [String]
}

fun main() fails {
    let db = bigquery.connect(location: "EU")?

    db.load("shop.trips", [Trip(id: 1, city: "Oslo", km: 2.5, tags: ["new"])])?

    let trips: [Trip] = db.query("select * from shop.trips where city = @city", ["city": .text("Oslo")])?
    for t in trips {
        print("{t.id}: {t.km ?? 0.0} km")
    }
}
```

`connect()` finds who is logged in, as Google's own libraries do: the key file in `GOOGLE_APPLICATION_CREDENTIALS`, the person who ran `gcloud auth application-default login`, or the account of the computer in Google's cloud. By hand: `connect(project: "ann-shop", account: "key.json")`. With `BIGQUERY_EMULATOR_HOST` it talks to a server for tests.

## Queries

| | |
|---|---|
| `query(sql, values)` | all rows |
| `first(sql, values)` | the first row, or nil |
| `each(sql, values) { row -> … }` | one after another, page by page, for more than fits in memory |
| `run(sql, values)` | `insert`, `update`, `merge`, `create table`, a script: how many rows changed, how many bytes were read, and the id of the job |

A field gets the column of its name, also when one is written `startedAt` and the other `started_at`. A field that is not optional and finds NULL is an error that names the column. Structs in structs, lists, `Decimal` and `[UInt8]` work; a `String` takes every column that is no struct or list, and a TIMESTAMP becomes `2026-12-28T10:30:00.25Z` in a `String` and seconds since 1970 in a `Double`. `Decimal` holds 18 digits; for more, take a `String`.

Values go beside the SQL as `@names`, never into it: `.int`, `.double`, `.bool`, `.text`, `.day("2026-12-28")`, `.moment(time.now())`, `.decimal`, `.bytes`, `.ints`, `.doubles`, `.texts`, and `.missing("STRING")` for NULL.

An error in the SQL shows where it is:

```
bigquery: 400 invalidQuery: Unrecognized name: cityy; Did you mean city? at [2:3]
    cityy from t
    ^
```

## What it costs

BigQuery takes money for the bytes that a query reads.

```suraes
let db = bigquery.connect(most: 1000000000)?          // no query may read more than 1 GB
print(db.wouldRead("select * from shop.trips")?)      // in bytes; the query is not run
let all: [Trip] = db.read("shop.trips")?              // a whole table, without a query and its price
```

A query that would read more is refused before it runs (`e.isTooExpensive()`). `query(…, most:)` sets another limit for one.

## Rows into tables

`load(table, rows)` writes the rows as Parquet and lets BigQuery load them: all of them or none. It makes the table when it is not there.

| | |
|---|---|
| `into: .replace` | in place of the rows that were there, all at once; `.append` is the default, `.create` wants an empty table or none |
| `partition: "day"`, `cluster: ["city"]` | how a new table is divided and sorted, so that queries read less |
| `kinds: ["day": .date]` | what a column is where the type of the field does not say it |
| `mayGrow: true` | new fields become new columns |

`loadFile(table, path)` loads a file: `.parquet`, `.csv`, `.jsonl`, `.avro`, `.orc`. More than 4 MB go in pieces, and when the line breaks, only what is missing is sent. The file, or the rows, must fit in memory.

`insert(table, rows)` is for a few rows that must be there at once; BigQuery takes money for it. When some do not fit the table, the others go in, and the error `.rows` says which did not and why. A table that was just made may take some minutes until it accepts such rows.

## When an answer gets lost

Everything is tried up to six times, with pauses. Each query and each load has an id that is made here, so BigQuery knows the second try of one that already ran, and does not run it again. For `insert` BigQuery promises this only for about a minute, and not strictly.

## Tables

`table(name)` with its columns, rows and bytes, or nil; `tables(dataset)`, `remove(table)`. A name is `dataset.table`, or `project.dataset.table`.

## Errors

`BigQueryError`: `.refused(status, reason, message)` with Google's own words, `.rows`, `.connect`, `.shape` (the rows do not fit the struct), `.invalid`, `.answer`; and `isMissing()`, `isForbidden()`, `isTooExpensive()`.

## Speed

200,000 rows of five columns, 20 MB, from a server on the same laptop into structs: 0.28 s. Google's library for Python takes about 4 s to go through the same answer.

## What was tried

**Not the real BigQuery: there was no account.** The tests run against an [emulator](https://github.com/goccy/bigquery-emulator) (queries, values, inserts, loads as Parquet, tables), and against a server of our own that answers as Google's documents say, for what the emulator does not have: pages, queries that take long, lost answers, loads that are asked twice, a large load that breaks in the middle, and limits of bytes. The values for queries are written as Google's library for Python writes them; the two were compared.

The emulator loads only into a table that is there, does not know `wouldRead`, and takes lists of numbers, bytes and decimals for text.

Not there: the Storage Read and Write APIs, making datasets, exports to Cloud Storage and loads from there (`run("export data …")` and `run("load data …")` do both in SQL), values that are structs, and stopping a query that runs.

## Trademarks

This is an independent client for [Google BigQuery](https://cloud.google.com/bigquery), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Google. Google Cloud and BigQuery are trademarks of Google LLC.
