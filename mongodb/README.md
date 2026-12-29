# mongodb

A MongoDB driver for [Suraes](https://github.com/ilhamelmujib/suraes), written in
Suraes: BSON, the OP_MSG wire protocol, SCRAM-SHA-256 and SCRAM-SHA-1 logins, TLS, a pool
of connections, cursors, bulk writes, aggregation, indexes, sessions and transactions,
retryable writes. No C library, no OpenSSL.

```sh
suraes add mongodb        # then: import pkg.mongodb
```

```
import pkg.mongodb
import pkg.mongodb.bson.{Bson}

fun main() -> Result[(), Error] {
    let client = mongodb.connect("mongodb://user:password@127.0.0.1:27017/?authSource=admin")?
    let people = client.database("app").collection("people")
    people.insertOne([("name", Bson.string("Ani")), ("age", Bson.int32(31))])?
    for doc in (people.find(filter=[("age", Bson.doc([("$gte", Bson.int32(18))]))])?).all()? {
        print(Bson.doc(doc).toJson())
    }
    ok(())
}
```

## Benchmarks

The same workloads in Suraes, in Go (the official `mongo-go-driver` v2) and in Rust (the
official `mongodb` crate 3.x, tokio), against one MongoDB 7 in a Docker container on the
same machine (a MacBook Air, Apple silicon, macOS; a replica set of one member, with a
login, over the port Docker publishes), each client with the pool it has by default.
Best of 5 runs inside a program, then the median of 3 programs, in milliseconds; lower is
better. [bench/](bench/) has the programs, how to run them, and `RESULTS.md` with the
details.

| workload | Suraes | Go | Rust | Suraes vs the best other |
|---|---:|---:|---:|---|
| startup | 19.4 | **4.5** | 5.4 | 0.23× SLOWER |
| startup_noauth | 3.0 | **1.6** | 2.5 | 0.52× SLOWER |
| insert_one_c1_2000 | **674.7** | 718.0 | 775.6 | 1.06× faster |
| insert_one_c32_6400 | **471.3** | 473.7 | 810.4 | 1.00× faster |
| insert_many_10k | **31.9** | 41.1 | 38.7 | 1.21× faster |
| find_one_by_id_c1_3000 | **378.8** | 426.3 | 509.2 | 1.13× faster |
| find_10k_struct | 34.4 | 19.9 | **9.4** | 0.27× SLOWER |
| find_10k_flat | **6.0** | 13.9 | 8.4 | 1.42× faster |
| find_10k_doc | **10.5** | 28.2 | 17.3 | 1.64× faster |
| bson_encode_100k | **19.4** | 55.5 | 23.7 | 1.22× faster |
| bson_decode_100k | **57.0** | 209.8 | 93.8 | 1.65× faster |
| bson_decode_struct_100k | 228.0 | 185.1 | **43.4** | 0.19× SLOWER |

Peak memory of the process that loaded 10,000 documents and read them back: **17 MB** (Suraes), 38 MB (Go), 46 MB (Rust). CPU per operation (µs of user + system time) for the single operations: `insertOne` 39 (Suraes), 136 (Go), 125 (Rust); `findOne` 19, 50, 71. Suraes loses the startup, which is mostly the 15,000 SHA-256 rounds of the SCRAM login, and the reading of documents with nested parts into a `@derive(Json)` struct (a flat `@derive(Record)` struct is read fastest in Suraes); see [bench/RESULTS.md](bench/RESULTS.md).

## Install

```sh
suraes add mongodb        # adds it to suraes.toml
```

Needs Suraes 0.7 (with Suraes 0.6, use mongodb 0.4.0: `suraes add mongodb@0.4.0`). Then `import pkg.mongodb`. The types of BSON are in
`pkg.mongodb.bson` (`import pkg.mongodb.bson.{Bson, ObjectId}`), the parts of a connection
string in `pkg.mongodb.uri`.

## Connecting

```
let client = mongodb.connect("mongodb://app:s3cret@db1:27017,db2:27017/shop?replicaSet=rs0&tls=true")?
```

`connect` opens one connection to check the string, finds the primary, and logs in. A
[`Client`](#the-client) keeps a pool of connections (100 at most, `maxPoolSize`) and is shared
by all the tasks of a program.

| Option | Meaning |
|---|---|
| `user:password@` | credentials (`%40` and so on are decoded) |
| `/db` | the database of [`client.defaultDatabase()`], and the default `authSource` |
| `authSource`, `authMechanism` | where the user is defined (`admin` by default); `SCRAM-SHA-256` or `SCRAM-SHA-1` (otherwise the best the server lists for the user) |
| `tls`, `tlsCAFile`, `tlsInsecure` | TLS 1.3 and 1.2 with `std.tls`; the certificate is checked against the system's roots or the PEM file; `tlsInsecure=true` checks nothing |
| `replicaSet`, `directConnection` | find the primary among the hosts the servers name; or use the first host as it is |
| `connectTimeoutMS`, `socketTimeoutMS`, `serverSelectionTimeoutMS` | seconds to wait: for a connection (10), for a reply (0: forever), for a primary (30) |
| `maxPoolSize`, `minPoolSize`, `maxIdleTimeMS`, `waitQueueTimeoutMS` | the pool |
| `w`, `journal`, `wtimeoutMS` | the write concern of every write |
| `readConcernLevel`, `readPreference` | the read concern and preference of every read |
| `retryWrites`, `retryReads` | on by default |
| `appName` | shown in the server's log |

A unix socket is a host written with escapes: `mongodb://%2Ftmp%2Fmongodb-27017.sock`.
`connectWith(Settings(…))` takes the same options as a value.

## Documents

A document is a list of fields: `[("name", Bson.string("Ani")), ("age", Bson.int32(31))]` (the
fields keep their order, which a command needs). A `Bson` is one of `.double .string .doc
.array .binary .objectId .bool .date .null .regex .int32 .int64 .timestamp .decimal128 .minKey
.maxKey .undefined .javascript .javascriptScope .symbol`, with `get`, `at`, `path("a.0.b")`,
`asString`, `asInt`, … to read it.

```
let doc = [("_id", Bson.objectId(ObjectId.generate())), ("when", Bson.date(1700000000000))]
let bytes = bson.encode(doc)
let back = bson.decode(bytes)?
```

Extended JSON, relaxed or canonical, both ways: `bson.toJson(doc)`,
`bson.toJson(doc, canonical: true)`, `bson.fromJson(text)`, `bson.parseJson(text)`. An
ObjectId is `{"$oid": "…"}`, a date `{"$date": "2023-11-14T22:13:20.123Z"}`.

### Your own structs

A `@derive(Json)` struct is stored and read back as it is:

```
@derive(Json)
struct User {
    _id: String = ""        // the ObjectId as 24 hex digits; empty: the server makes it
    name: String
    age: Int
    tags: [String] = []
}

users.insertAs(User(name="Ani", age=31))?
let ani = users.findOneAs[User]([("name", Bson.string("Ani"))])?     // User?
let all = users.findAllAs[User](sort=[("age", Bson.int32(1))])?      // [User]
let cursor = users.find()?
while let some(u) = cursor.nextAs[User]()? { print(u.name) }
```

A struct can be `@derive(Record)` instead, and read with `findAllRecords[T]()`, with no JSON on
the way: the fastest way to read. Its fields may be text, integers, numbers, booleans, other
`@derive(Record)` structs (a document in the document), lists of any of these (an array), or
optionals of them; an ObjectId field is read as its hex text. Structs and lists inside need the
Suraes after 0.6; flat structs work with 0.6. `mongodb.RecordDecoder[T]()` reads such a struct
from BSON bytes you have (`decoder.read(bytes)`), and `mongodb.decodeRecord[T](bytes)` one
document.

A text field named `_id` of 24 hex digits is stored as an ObjectId, and an ObjectId is read
as such text; dates are milliseconds (`Int`), binary data is base64 text, a nested struct, a
list or an optional is what you would expect. A field the struct has and the document lacks
needs a default.

## The client

```
let db = client.database("shop")
let orders = db.collection("orders")
```

| Call | |
|---|---|
| `connect(uri)`, `connectWith(settings)` | → `Client` |
| `client.database(name)`, `defaultDatabase()` | |
| `client.ping()`, `listDatabaseNames()`, `dropDatabase(name)` | |
| `client.runCommand(db, [("hello", .int32(1))])` | any command → the reply's fields |
| `client.withSession { s -> … }`, `startSession()` | [sessions](#transactions) |
| `client.poolStats()`, `client.close()` | |
| `db.collection(name)`, `db.listCollections()`, `listCollectionNames()` | |
| `db.createCollection(name, capped: , size: , max: , validator: )`, `db.drop()`, `db.runCommand(cmd)` | |

## Collections

| Call | Returns |
|---|---|
| `insertOne(doc)`, `insertMany(docs, ordered: true)` | `InsertOneResult(insertedId)`, `InsertManyResult(insertedIds, insertedCount)`. A missing `_id` is made. |
| `insertAs(value)`, `insertManyAs(values)` | the same, from structs |
| `find(filter, projection, sort, skip, limit, batchSize, hint, maxTimeMs, allowDiskUse, comment, collation)` | a `Cursor` |
| `findOne(filter, projection, sort, skip)`, `findOneAs[T](…)` | `Doc?`, `T?` |
| `findAllAs[T](filter, projection, sort, skip, limit, batchSize)` | `[T]` |
| `findAllRecords[T](…)`, `Cursor.allRecords[T]()` | `[T]`, for a `@derive(Record)` struct: read from the bytes, without JSON (the fastest) |
| `RecordDecoder[T]().read(bytes, at)`, `decodeRecord[T](bytes)` | a `@derive(Record)` struct from the BSON bytes of a document |
| `updateOne(filter, update, upsert: , arrayFilters: )`, `updateMany(…)`, `replaceOne(filter, doc, upsert: )`, `replaceOneAs` | `UpdateResult(matchedCount, modifiedCount, upsertedId, upsertedCount)` |
| `deleteOne(filter)`, `deleteMany(filter)` | `DeleteResult(deletedCount)` |
| `countDocuments(filter, skip, limit)`, `estimatedDocumentCount()` | `Int` |
| `distinct(field, filter)` | `[Bson]` |
| `findOneAndUpdate(filter, update, upsert: , returnNew: , sort: , projection: )`, `findOneAndReplace`, `findOneAndDelete` | `Doc?` |
| `bulkWrite([WriteModel.insertOne(doc), .updateOne(filter, update, upsert), .deleteMany(filter), …], ordered: true)` | `BulkWriteResult` |
| `aggregate(pipeline, batchSize, allowDiskUse, hint)` | a `Cursor` |
| `createIndex(keys, unique: , sparse: , expireAfterSeconds: , partialFilter: , name: )`, `createIndexes([IndexModel])`, `listIndexes()`, `dropIndex(name)`, `dropIndexes()` | |
| `drop()` | a collection that is not there is not an error |
| `withWriteConcern(w, journal: , timeoutMs: )`, `withReadConcern(level)`, `withReadPreference(p)` | the collection with other concerns |

A `Cursor` is read with `next()`, `all()`, or typed with `nextAs[T]()`, `allAs[T]()`;
it asks the server for the next batch (`getMore`) as it needs it, and `close()` sends
`killCursors` (a cursor read to its end, or dropped, is closed).

```
let top = (orders.aggregate([
    [("$match", Bson.doc([("status", Bson.string("paid"))]))],
    [("$group", Bson.doc([("_id", Bson.string("$customer")), ("total", Bson.doc([("$sum", Bson.string("$amount"))]))]))],
    [("$sort", Bson.doc([("total", Bson.int32(-1))]))],
    [("$limit", Bson.int32(10))]
])?).all()?
```

## Errors

Every call returns `Result[T, MongoError]`:

| | |
|---|---|
| `.connect(msg)` | a host could not be reached, no primary was found, or the login failed |
| `.io(msg)` | the connection failed or timed out (the call is tried again once when it is a read or a retryable write) |
| `.server(code, msg, labels)` | the server refused the command (`e.code()`, `e.hasLabel("TransientTransactionError")`) |
| `.duplicateKey(msg)` | a unique index was broken (code 11000) |
| `.protocol(msg)`, `.decode(msg)`, `.invalid(msg)`, `.pool(msg)` | bad bytes from the server, a document that is not a `T`, a wrong call, a pool that is closed or full |

## Transactions

On a replica set (or a `mongos`), inside a session:

```
client.withSession { s ->
    let accounts = s.database("bank").collection("accounts")
    s.withTransaction { _ ->
        accounts.updateOne([("_id", Bson.string("a"))], [("$inc", Bson.doc([("balance", Bson.int32(-30))]))])?
        accounts.updateOne([("_id", Bson.string("b"))], [("$inc", Bson.doc([("balance", Bson.int32(30))]))])?
        ok(())
    }
}?
```

`withTransaction` commits when the closure returns `ok`, rolls back when it returns `err`, and runs
the closure again (up to 120 seconds) after a transient failure such as a write conflict,
so the closure must be safe to run twice. By hand: `s.startTransaction()?`, `s.commit()?`, `s.abort()?`.
The collection of a transaction must exist (`db.createCollection`), as the server demands.
A `Collection` made from `s.database(…)` runs its calls in the session; one made from
`client.database(…)` does not.

## Write and read concerns, retries

`w`, `journal` and `wtimeoutMS` of the URL apply to every write; `collection.withWriteConcern("majority",
journal=true)` to one collection. A single-statement write (`insertOne`, `insertMany`,
`updateOne`, `replaceOne`, `deleteOne`, `findOneAnd…`, a bulk of those) carries a session and a
transaction number on a replica set, so that after a network failure or a `not primary`
answer it is sent once more on a new connection (and the server does it only once).
Reads (`find`, `aggregate`, `count`, `distinct`) are retried once too. `retryWrites=false` and
`retryReads=false` turn it off.

## Not supported

- `mongodb+srv://` needs a DNS SRV lookup, which Suraes does not have: list the hosts. The
  URI is refused with that message.
- Client certificates for TLS (mutual TLS, `MONGODB-X509`), `GSSAPI`, `PLAIN`, `MONGODB-AWS`
  and `MONGODB-OIDC` logins, wire compression, change streams, GridFS, client-side
  encryption, the legacy `OP_QUERY`/`OP_INSERT` messages (servers before 3.6).
- Reads go to the primary: a `readPreference` is sent along, which a `mongos` follows, but
  the driver does not route reads to a secondary itself.
- The decimal128 type is kept as its 16 raw bytes: it is not converted to or from text.
- Passwords are not run through SASLprep.

## Tests

```sh
suraes test                                   # BSON, SCRAM and URI tests: no server
MONGO_URL='mongodb://root:pw@127.0.0.1:27017/?authSource=admin&replicaSet=rs0' suraes test
```

The tests that need a server read `MONGO_URL` and do nothing when it is not set or does not answer;
they use databases of their own (`suraes_t_…`) and drop them. `MONGO_URL_SHA1` (a user that has only
SCRAM-SHA-1), `MONGO_TLS_URL` and `MONGO_TLS_CA` (a server with TLS) turn on the login and TLS tests. The
transaction tests need a replica set: start `mongod --replSet rs0` and run `rs.initiate()`.

## Trademarks

This is an independent client for [MongoDB](https://www.mongodb.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by MongoDB, Inc.. MongoDB® is a registered trademark of MongoDB, Inc.

## License

Apache 2.0.
