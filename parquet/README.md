# parquet

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/parquet-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Apache Parquet files as lists of your own structs.** Write a table that Pandas, DuckDB, Spark and BigQuery read, or read theirs. Only the columns that your struct has are read from the file.

```sh
suraes add parquet              # or parquet@0.1.0
```

Needs Suraes 0.7.

```suraes
import std.json
import std.record
import pkg.parquet

@derive(Json, Record)
struct Trip {
    id: Int
    city: String
    km: Double
    tip: Double?
}

fun main() fails {
    parquet.write("trips.parquet", [Trip(id: 1, city: "Oslo", km: 4.2, tip: nil)])?

    let trips: [Trip] = parquet.read("trips.parquet", matching: [parquet.atLeast("km", 4.0)])?
    print(trips[0].city)
}
```

`Json` is for writing, `Record` for reading; a struct that does only one of them needs only one.

## Reading

| | |
|---|---|
| `parquet.open(path)` | a file whose columns are read when you ask for them |
| `openBytes(bytes)`, `openRanges(size) { offset, count -> … }` | a file in memory, or somewhere else |
| `file.rows(matching:, group:)` | the rows as `[T]` |
| `file.forEach { row: Trip -> … }` | one after another, with one row group in memory |
| `file.first(matching:)`, `file.count(matching)` | the first that fits, how many fit |
| `file.doubles("km")`, `ints`, `texts` | one column as a list, all row groups at the same time |
| `file.json()` | rows as JSON, for a table that you do not know |
| `file.columns`, `rowCount`, `groupCount`, `notes`, `writtenBy`, `print(file)` | what it holds |

**Conditions** are `equal`, `unequal`, `below`, `atMost`, `above`, `atLeast`, `among`, `missing` and `present`. All in the list must hold. The file says for each part of it what the least and the greatest value of a column are, so parts that cannot have a fitting row are not read at all. Days and moments are compared with text: `parquet.atLeast("day", "2026-12-01")`.

**A field finds its column by name**; `startedAt` also finds `started_at`. Structs in structs, lists and optional values are read as they are, and a map as a list of `struct { key, value }`. Exact decimals go into a `Decimal` of `std.decimal` or a `String`, days, times and moments into a `String` as ISO 8601 or a `Double` of seconds, UUIDs into a `String`, bytes into `[UInt8]`. A column without a value in some row, read into a field that is not optional, is an error that names the column.

**A file in a bucket** is read in parts, and only the parts that are needed:

```suraes
let bucket = s3.fromEnv()?
let size = (bucket.headObject("data", "trips.parquet")?).size
let file = parquet.openRanges(size) { offset, count ->
    ok(bucket.getBytes("data", "trips.parquet", start: offset, end: offset + count - 1)?)
}?
```

## Writing

| | |
|---|---|
| `parquet.write(path, rows, options)` | a list of structs |
| `parquet.bytes(rows)` | the same, in memory |
| `parquet.writer(path)` | rows that come little by little: `add(rows)`, then `finish()` |
| `parquet.writeColumns(path, ["id": .ints(ids), "km": .doubles(km)])` | columns that are lists already |

**A file has its name only when it is complete**, so nobody reads half of one, and an old file stays until the new one is done.

```suraes
parquet.Options(
    compression: .zstd,                                      // or .snappy, .gzip, .lz4, .none
    rowsPerGroup: 122880,
    kinds: ["startedAt": .timestamp(.micros, utc: true),     // Double seconds, or text
            "day": .date, "price": .decimal(precision: 9, scale: 2), "key": .uuid],
    notes: ["made by": "the nightly job"],
    differences: true                                        // small files for numbers that grow evenly
)
```

`kinds` says what a column is where the type of the field cannot. Nothing is rounded without a word: a price of `19.999` in a column with two digits behind the point is an error.

Enums are written by the names of their cases. What has no form in Parquet, such as a tuple, an enum with data or a `json.Value`, is a column of JSON text. `NaN` and infinite numbers of a struct are written as `NaN`; `writeColumns` keeps both.

## How it was tested

- Files by PyArrow 27 and DuckDB 2.0 with every compression, both page versions and every encoding they write are read, and compared value by value. So are the test files of the Apache project: 65 of 77 are the same as PyArrow reads them. Two with empty pages are read here and come back empty from PyArrow.
- What this package writes is read by PyArrow and DuckDB, with the same values, nested lists and maps included.
- About 100,000 files with damaged bytes: each was read or refused, and none ended the program.

Speed, a laptop with 10 cores that was busy with other work, the best of several runs, 5 million trips with 7 columns (153 MB):

| | this package | |
|---|---|---|
| 5 million rows into structs of 6 fields | 2.4 s | parquet-go 0.34, 7 fields: 4.5 s |
| 500,000 structs into a file | 0.23 s | parquet-go: 0.19 s |
| 5 columns that are lists into a file | 0.5 s | PyArrow: 0.8 s |
| 2 columns of numbers into lists | 31 ms | PyArrow: 7 ms |

Structs with numbers of 16 or 17 digits (`0.1 + 0.2`) are written about six times slower than in the table: such numbers take long to be put into text in Suraes 0.7, and rows go through JSON.

**Not read:** Brotli and LZO, encrypted files, tables whose columns are spread over several files, pages of more than 1 GB, the ALP encoding, and the bit-packed levels of files from before 2014. Checksums of pages and bloom filters are not looked at. It was not tried with Spark or BigQuery themselves.

Apache Parquet is a trademark of The Apache Software Foundation, which has nothing to do with this package.

## Trademarks

This is an independent client for [Apache Parquet](https://parquet.apache.org/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the Apache Software Foundation. Apache Parquet is either a registered trademark or a trademark of the Apache Software Foundation in the United States and/or other countries.
