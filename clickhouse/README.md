<h3 align="center">clickhouse — a ClickHouse client in pure Suraes</h3>

<p align="center">
  The native TCP protocol: columnar blocks in and out, LZ4 and ZSTD, query parameters, a pool for tasks, TLS.<br>
  On <code>std.net</code> and <code>std.tls</code>: no C library, no HTTP.
</p>

## Install

```sh
suraes add clickhouse               # or clickhouse@0.2.2
```

Needs Suraes 0.7. Checked on ClickHouse 26.12.

## Quick start

```suraes
import pkg.clickhouse
import pkg.clickhouse.{Options, Block, Column}

fun main() -> Result[(), Error] {
    let db = clickhouse.connect(Options(addr: "127.0.0.1:9000", password: "secret"))?
    db.exec("CREATE TABLE IF NOT EXISTS hits (id UInt64, url String) ENGINE = MergeTree ORDER BY id")?
    db.insert("hits", Block.of([
        Column.ofInts("id", [1, 2]),
        Column.ofStrings("url", ["/", "/about"]),
    ]))?
    let b = db.query("SELECT id, url FROM hits WHERE id > \{min:UInt64\}", params: ["min": "0"])?
    for i in 0..<b.rows {
        print("{b.columns[0].intAt(i)} {b.columns[1].stringAt(i)}")
    }
    db.close()
    ok(())
}
```

More in [examples/](examples/): [query.sur](examples/query.sur) (types, parameters),
[stream.sur](examples/stream.sur) (a million rows in and out, LZ4), [pool.sur](examples/pool.sur)
(tasks sharing connections).

## What it does

| | |
|---|---|
| Protocol | the native protocol of `clickhouse-client` (revision 54460; port 9000, or 9440 with TLS); settings per query or per connection; server-side parameters (`\{name:Type\}`, sent apart from the SQL); progress and profile counts in `Conn.summary`; server logs and profile events read and dropped; cancel |
| Results | `query` gathers the blocks; `stream` hands each block over as it arrives, and cancels the query when the callback returns an error |
| Columns | one flat list per column, as ClickHouse sends them: numbers in one `[Int]` or `[Double]` (copied in one piece), strings in one byte buffer with their ends; `intAt`, `doubleAt`, `stringAt`, `bytesOf`, `arrayAt`, `isNull`; `value(i)` gives any type as a `Value`, `text(i)` as the server's `toString` would |
| Types | `Int8`…`Int256`, `UInt8`…`UInt256`, `Float32/64`, `Bool`, `Decimal(P, S)` (up to 256 bits), `String`, `FixedString`, `UUID`, `IPv4`, `IPv6`, `Date`, `Date32`, `DateTime`, `DateTime64` with time zones, `Enum8/16`, `Nullable`, `LowCardinality`, `Array`, `Map`, `Tuple` (named or not, nested to any depth), `Nothing`, `SimpleAggregateFunction` |
| Inserts | `insert` (a block), `insertStream` (blocks from a function, one `INSERT`); columns matched by name and converted to the table's types: `ofInts` into any integer, date or decimal column, `ofStrings` into strings, enums, UUIDs, IP addresses, decimals and wide integers |
| Compression | LZ4 or ZSTD with ClickHouse's CityHash128 checksum on every frame (`Options(compress: true)`, and `method="zstd"` for ZSTD through the [zstd](../zstd/) package), in Suraes; frames of either kind are read, whatever the server picks |
| Pool | `connect` gives a `Client` that tasks share: a free connection per call, up to `size`; a broken or old one is replaced; `with` runs several calls on one connection |
| Security | TLS through `std.tls` (the system's roots, a PEM file, or no check), password login |

**Not done** (errors, named, or absent; never faked): the `JSON`, `Variant`, `Dynamic` and
`Object` types and sparse columns (reading one is an error and closes the connection, as the
rest of the answer is still on it; a pool opens another); global LowCardinality
dictionaries; external tables; the totals and extremes of `WITH TOTALS` (read and dropped);
the HTTP interface.

**Known issue in Suraes 0.6.0.** A `stream` callback that binds columns of the block
(`let tags = b.columns[4]`) and then indexes into them can keep every block alive until the
query ends. Do the work in a function of your own and call it from the callback, as
[stream.sur](examples/stream.sur) does. The compiler bug is reported.

## Errors

Every call that can fail returns `Result[_, clickhouse.ChError]`, an enum you can match:

```
when e {
    .server(code, name, message) -> print("the server said {name} ({code}): {message}")
    .timeout(_) -> print("too slow")
    .connect(_) -> print("cannot reach the server")
    else -> print(e.message())
}
```

The cases are `.connect`, `.io`, `.protocol`, `.server(code, name, message)`, `.timeout`,
`.closed`, `.unsupported` and `.invalid` (all but `.server` carry a text). `e.code()` is the
server's code (`60` UNKNOWN_TABLE, `62` SYNTAX_ERROR, `516` AUTHENTICATION_FAILED, …) or 0;
`e.isFatal()` says whether the connection may be gone, and `Conn.isBroken()` says for sure. A
server exception leaves the connection usable.

## Benchmarks

Ten workloads, the same in Suraes, **ch-go** 0.76.0 (Go, the columnar client under clickhouse-go
v2) and **klickhouse** 0.17.0 (Rust, native protocol), against one ClickHouse 26.12 server in
Docker on the same machine (macOS, Apple M5, 10 cores). Median of 5 runs, each in a process of its
own; [bench/](bench/) has the programs, the settings and the raw results. klickhouse always
compresses and has no ping, so it runs only some of them.

| Workload (seconds, lower is better) | Suraes | ch-go | klickhouse |
|---|---:|---:|---:|
| ping round trips (20,000) | **3.699** | 4.123 |  |
| `SELECT 1` round trips (10,000) | 5.247 | 5.673 | **4.954** |
| scan 10M `UInt64` | **0.344** | 0.397 |  |
| scan 10M `UInt64`, LZ4 | 0.212 | **0.197** | 0.215 |
| scan 1M rows of 5 mixed columns | 0.187 | **0.184** |  |
| scan 1M mixed rows, LZ4 | **0.099** | 0.132 | 0.256 |
| insert 10M `UInt64` (10 blocks) | 0.351 | **0.335** |  |
| insert 10M `UInt64`, LZ4 | 0.307 | **0.242** | 0.296 |
| insert 1M mixed rows (10 blocks) | 0.199 | **0.193** |  |
| insert 1M mixed rows, LZ4 | 0.145 | **0.115** | 0.232 |

| Peak memory, MB (lower is better) | Suraes | ch-go | klickhouse |
|---|---:|---:|---:|
| ping round trips (20,000) | **2.4** | 13.0 |  |
| `SELECT 1` round trips (10,000) | **2.7** | 19.8 | 4.0 |
| scan 10M `UInt64` | **4.0** | 13.7 |  |
| scan 10M `UInt64`, LZ4 | **4.1** | 14.8 | 8.1 |
| scan 1M rows of 5 mixed columns | **7.7** | 20.8 |  |
| scan 1M mixed rows, LZ4 | **9.5** | 23.1 | 44.3 |
| insert 10M `UInt64` (10 blocks) | 170.6 | **90.9** |  |
| insert 10M `UInt64`, LZ4 | 202.3 | **106.7** | 542.4 |
| insert 1M mixed rows (10 blocks) | **131.6** | 183.9 |  |
| insert 1M mixed rows, LZ4 | **156.3** | 197.0 | 396.7 |

| CPU seconds, user + system (lower is better) | Suraes | ch-go | klickhouse |
|---|---:|---:|---:|
| ping round trips (20,000) | **0.14** | 0.47 |  |
| `SELECT 1` round trips (10,000) | **0.43** | 1.37 | 0.85 |
| scan 10M `UInt64` | **0.05** | 0.09 |  |
| scan 10M `UInt64`, LZ4 | 0.11 | **0.10** | 0.20 |
| scan 1M rows of 5 mixed columns | **0.06** | 0.11 |  |
| scan 1M mixed rows, LZ4 | **0.07** | 0.12 | 0.35 |
| insert 10M `UInt64` (10 blocks) | 0.04 | **0.03** |  |
| insert 10M `UInt64`, LZ4 | 0.25 | **0.21** | 0.31 |
| insert 1M mixed rows (10 blocks) | **0.13** | 0.19 |  |
| insert 1M mixed rows, LZ4 | **0.22** | 0.24 | 0.34 |

Suraes is ahead on round trips (ping, and `SELECT 1` against ch-go), on uncompressed `UInt64`
scans and on mixed LZ4 scans; it uses the least memory on every scan (30 to 40% of ch-go's)
and the least CPU on three of the four. **klickhouse is faster at `SELECT 1`** (by 6%). **ch-go is faster at
inserting**: 3 to 5% faster uncompressed, 26 to 27% faster with LZ4, and Suraes holds
about twice ch-go's memory when inserting 10M `UInt64`. ch-go is also 8% faster at the LZ4
`UInt64` scan. The machine was shared with other work during the runs; the spread between
rounds is in [bench/results.json](bench/results.json). Workloads with 16 tasks on a pool were
too noisy to report this time.

## Tests

`suraes test` runs the offline tests (CityHash128 and LZ4 against reference vectors, types,
the reader and every column type through a socket). The live tests need a server:
`CLICKHOUSE_ADDR=127.0.0.1:19000 CLICKHOUSE_PASSWORD=… suraes test`; without `CLICKHOUSE_ADDR`
they pass by doing nothing. They insert 29 column types and compare them with the server's own
`toString`. The TLS test also needs `CLICKHOUSE_TLS_ADDR` (the server's port 9440) and
`CLICKHOUSE_TLS_CA` (a PEM file of the certificate it trusts); see the header of
[tests/live_test.sur](tests/live_test.sur).

## Trademarks

This is an independent client for [ClickHouse](https://clickhouse.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by ClickHouse, Inc.. ClickHouse is a registered trademark of ClickHouse, Inc.
