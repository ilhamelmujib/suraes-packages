# influxdb

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/influxdb-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for InfluxDB 3:** measurements and events with their time, stored and asked for as structs of yours.

```sh
suraes add influxdb           # or influxdb@0.1.0
```

Needs Suraes 0.7.

```suraes
import std.time
import pkg.influxdb

@derive(Json)
struct Climate {
    time: Double          // seconds since 1970
    room: String
    celsius: Double
}

fun main() fails {
    let db = influxdb.connect("home", address: "http://127.0.0.1:8181", token: "apiv3_…")?
    db.write("climate", [Climate(time: time.now(), room: "kitchen", celsius: 21.0)], tags: ["room"])?

    let warm: [Climate] = db.query("SELECT * FROM climate WHERE room = $room AND celsius > $c", ["room": .text("kitchen"), "c": .number(20.0)])?
    print(warm[0].celsius)
}
```

Without them, the address and the token come from `INFLUXDB3_HOST_URL` and `INFLUXDB3_AUTH_TOKEN`. One client is enough for all tasks of a program.

## Rows

`tags` are the fields that say where a row comes from: the room, the machine, the country. All others are values.

| In the struct | In InfluxDB |
|---|---|
| `time` | the time: a `Double` in seconds, an `Int` in nanoseconds, or a `String` such as `2026-12-27T10:00:00Z` |
| `Int`, `UInt64`, `Double`, `Bool`, `String` | the same |
| `nil` | nothing is stored |

What often goes wrong with InfluxDB, and does not here:

- **21.0 stays a number with a fraction.** Sent as `21i`, it would fix the field to whole numbers for ever. Here the struct decides, not the first value.
- **Rows without a time do not replace each other.** InfluxDB would give all rows of a request the same time, and keep one of them for each set of tags.
- **A request is stored whole or not at all.** Normally InfluxDB keeps the good rows and drops the bad ones. With `partly: true` you get that too; either way the error `.rows` names
  each row it speaks of, with the reason.
- **Sent again, nothing is there twice,** as every row has its time before it leaves.

A row with the time and tags of another takes its place. That is how InfluxDB works, and how a row is corrected.

## Measurements that come one by one

```suraes
let w = db.writer[Climate]("climate", tags: ["room"], failed: { e -> print(e.message()) })?
w.add(Climate(time: time.now(), room: "kitchen", celsius: 21.5))?      // from any task, at once
w.close()?                                                              // at the end: stores what is left
```

It stores them in the background, every second or 5,000 at a time. While InfluxDB is away it keeps up to 100,000 rows and tries again; after that the oldest are lost, and `lost()` counts them.
What still waits when a program is killed is lost too.

## Questions

`query` gives the rows as a list, `each` one after the other for answers larger than the memory. A field that some rows do not have needs `?` or a default. What somebody typed goes
into the values, never into the text. `language: .influxql` asks in InfluxQL.

## The rest

| | |
|---|---|
| `create` | makes the database, unless it is there; `keep: "30d"` deletes rows after that time |
| `databases`, `tables`, `version` | what there is |
| `dropTable`, `drop` | deletes a table, or the whole database |
| `on("other")` | the same client for another database |
| `writeLines` | lines that are already in the line protocol, with nanoseconds |
| `nanos` | a time as text in nanoseconds |
| `call` | any other request of the API |

## What it does not do

- InfluxDB 1 and 2, and Flux. They have other requests.
- Queries over Arrow Flight; they go over HTTP as JSON.
- No functions for tokens, caches and plugins: `call` does those.

## Tested

With InfluxDB 3 Core 3.12.4 itself, on arm64 and x86-64: every kind of field and names with every special character, nanoseconds, the largest numbers, 120,000 rows, refused rows, and
eight tasks with one writer. A server that is busy, away or hangs up was played by the tests.

Not tried: InfluxDB 3 Enterprise and InfluxDB Cloud. Its speed is not measured yet.

```sh
INFLUX_URL=http://127.0.0.1:8181 INFLUX_TOKEN=… suraes test     # without them, only the tests that need no server run
```

## Trademarks

This is an independent client for [InfluxDB](https://www.influxdata.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by InfluxData. InfluxDB is a trademark owned by InfluxData, which is not affiliated with, and does not endorse, this package.
