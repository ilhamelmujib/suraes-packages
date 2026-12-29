# Changelog

## Unreleased

- LZ4 compression is about 35% faster on data with a stride (counters, times, fixed-size records): the offset of the last match is tried first, before the hash table is searched. The hash table keeps 32-bit positions (half the memory).

## 0.2.1

- Uses zstd 0.2.0. Nothing else changes: blocks are still written at level 1.

## 0.2.0

Needs Suraes 0.7.

- **ZSTD.** `Options(compress=true, method="zstd")` compresses blocks both ways with
  Zstandard (level 1, as ClickHouse's own `network_zstd_compression_level`) instead of LZ4:
  smaller, and somewhat slower. It uses the [zstd](../zstd/) package, which this package
  now depends on. A ZSTD frame from the server is read with any options, where 0.1.0 gave
  an error. Checked on ClickHouse 26.12, whose own default method is ZSTD: a million rows
  in and out.
- An unknown `method` is an error of `dial`.

## 0.1.0

The first release. Needs Suraes 0.6 (`suraes = ">=0.6, <0.7"`). Checked on ClickHouse 26.12;
an older server is spoken to at its own protocol revision, but none was tested.

- **Native protocol.** The TCP protocol of `clickhouse-client` at revision 54460 (port 9000,
  or 9440 with TLS): the handshake with the password and the quota key, queries with settings
  and server-side parameters (`\{name:Type\}`), progress, profile and log packets read and
  dropped, server exceptions with their code, name and nested causes, cancel. `Summary` holds
  the rows and bytes the server read and wrote for the last query.
- **Blocks of columns.** Rows come and go in ClickHouse's blocks: a `Block` of `Column`s, one
  flat list per column (numbers in one `[Int]` or `[Double]`, strings in one byte buffer with
  their ends), read with one copy per column. `query` gathers the blocks; `stream` hands each
  one over as it arrives and cancels the query when the callback fails.
- **Types.** Integers of 8 to 64 bits; 128- and 256-bit integers and wide decimals (as text);
  `Float32`/`Float64`; `Bool`; `Decimal(P, S)`; `String`, `FixedString(N)`; `UUID`; `IPv4`,
  `IPv6`; `Date`, `Date32`, `DateTime`, `DateTime64` with time zones; `Enum8`/`Enum16`;
  `Nullable`, `LowCardinality`, `Array`, `Map`, `Tuple` (named or not, nested to any depth);
  `Nothing`; `SimpleAggregateFunction`. `Column.value(i)` gives any of them as a `Value`;
  `Column.text(i)` as the server's `toString` would.
- **Inserts.** `insert` sends a block; `insertStream` sends blocks from a function, in one
  `INSERT`. The values are converted to the table's types: numbers into any integer, date or
  decimal column, text into strings, enums, UUIDs, IP addresses, decimals and wide integers.
- **Compression.** LZ4 on the wire (`Options(compress=true)`), with ClickHouse's CityHash128
  checksum on every frame, both written in Suraes.
- **Pool.** `connect` makes a `Client` that tasks share: a connection per call, up to `size`,
  replaced when it breaks or grows old; `with` runs several calls on one connection.
- **TLS.** Through `std.tls`, with the system's roots, a PEM file, or none checked.

Not done: the `JSON`, `Variant`, `Dynamic` and `Object` types, and sparse columns (these are
errors, named); ZSTD; global LowCardinality dictionaries; external tables; the totals and
extremes of `WITH TOTALS` (read and dropped); the HTTP interface.
