# Changelog

## Unreleased

- **Structs and lists inside a `@derive(Record)` struct** (with the suraes after 0.6, whose
  derive has them): `findAllRecords` and `allRecords` read a document in a document into a
  struct field and an array into a list field, with no JSON on the way. Reading 10,000
  documents with a nested document and a list into structs takes about a fifth of the time of
  `findAllAs` (measured with all three on one loaded machine: 14.6 ms, the Rust driver 16.9 ms,
  the Go driver 35 ms).
- **`RecordDecoder[T]`** and **`decodeRecord[T]`**: a `@derive(Record)` struct from BSON bytes.
- The reader of records finds the elements of a document once and reads through the address of
  the bytes, after checking that every element ends inside them.
- The fields and methods of `Bson`, `MongoError`, `ReadPreference` and `InsertManyResult` that programs use are marked
  `public`. suraes now refuses the use of a private one from another package, so programs
  need this version with the next suraes. No change in behaviour.

## 0.4.0

Needs suraes 0.6 (`RecordReader.hasField`).

- `findAllRecords` and `allRecords` leave a field with a default at its default when the
  document has no element of its name.

## 0.3.0

Needs suraes 0.5.

- The session ids (`lsid`) are made with `std.uuid.v4()`. No change in behaviour.

## 0.2.0

Needs suraes 0.4.

- BSON's base64 (`bson.base64`/`unbase64`) and the URI's `%xx` decoding (`uri.unescape`) are
  `std.base64` and `std.url`'s now, not copies. Needs suraes 0.4. `unbase64` now refuses base64 whose last
  character has spare bits set, which no server sends.

## 0.1.0

The first release.

- **BSON**: every type (double, string, document, array, binary, ObjectId, bool, date,
  null, regex, int32, int64, timestamp, decimal128 as its 16 raw bytes, min/max key,
  JavaScript, symbol), an encoder and a decoder that check what they read, and an ObjectId
  generator.
- **Extended JSON**, relaxed and canonical, both ways (`$oid`, `$date`, `$numberLong`, …).
- **Your own structs**: `@derive(Json)` types are stored and read back
  (`insertAs`, `findOneAs`, `findAllAs`, `Cursor.nextAs`); a text `_id` of 24 hex digits is
  an ObjectId.
- **The wire**: OP_MSG with a document sequence for inserts, updates and deletes, the
  `hello` handshake, TCP, TLS (`tls=true`, `tlsCAFile`, `tlsInsecure`) and unix sockets.
- **Login**: SCRAM-SHA-256 and SCRAM-SHA-1, with the salted password remembered for the
  next connection of the pool.
- **Connection strings**: hosts, credentials with `%` escapes, database, `authSource`,
  `authMechanism`, `tls`, `replicaSet`, `directConnection`, the timeouts, the pool sizes,
  `w`, `journal`, `wtimeoutMS`, `readPreference`, `readConcernLevel`, `retryWrites`,
  `retryReads`. `mongodb+srv://` is refused with an explanation (suraes has no DNS SRV
  lookup).
- **A pool** of connections for programs with many tasks; the primary of a replica set is
  found and found again after a failover.
- **Reading and writing**: `insertOne`, `insertMany`, `find` (filter, projection, sort,
  skip, limit, batchSize, hint) as a cursor with `getMore` and `killCursors`, `findOne`,
  `updateOne`, `updateMany`, `replaceOne` with `upsert`, `deleteOne`, `deleteMany`,
  `countDocuments`, `estimatedDocumentCount`, `distinct`, `findOneAndUpdate`,
  `findOneAndReplace`, `findOneAndDelete`, `bulkWrite`, `aggregate`.
- **Indexes** (create, list, drop), **collections and databases** (list, create with options,
  drop), and `runCommand` for everything else.
- **Sessions and transactions** on a replica set, with `withTransaction` retrying the
  transient failures and the unknown commit results.
- **Write concern, read concern and read preference**, per client and per collection.
- **Retryable writes and reads**: a network failure or a `not primary` answer is retried
  once, with the same transaction number.
