# cbor

CBOR (RFC 8949): what JSON holds and more, in bytes. Your structs both ways, values of any kind, and the fixed form that
signatures and hashes need.

```sh
suraes add cbor                 # writes cbor = "0.1" in suraes.toml
```

```suraes
import pkg.cbor

@derive(Json)
struct Ticket {
    event: String
    seat: Int
    photo: cbor.Bytes               // bytes as bytes: cbor.bytes(data), photo.bytes()
}

let bytes = cbor.encode(ticket)
let ticket: Ticket = cbor.decode(bytes)?
```

## The same value, always the same bytes

```suraes
let bytes = cbor.encode(ticket, inOrder: true)
let ticket: Ticket = cbor.decode(bytes, isFixed: true)?
```

With `inOrder` the keys of each map are in the order that RFC 8949 fixes ("core deterministic encoding"), so a signature
over the bytes holds. `isFixed` refuses everything that is written in another way: a number longer than it has to be, a
length that is not said, keys in another order.

## Values that are no struct

```suraes
let v = cbor.read(bytes)?
v.get("alg")            // under a text key
v.at(-7)                // under a number
v.asBytes()             // asInt, asText, asList, asBool

cbor.write(.map([(.int(1), .bytes(key)), (.text("at"), .tag(1, .int(1363896240)))]))?
let (first, end) = cbor.readFirst(bytes, from: 37)?     // one that stands within other bytes
```

## Bytes from anybody

A reader of CBOR gets bytes from outside. This one never reads past the end, keeps no room for a length that is only
announced, stops at `levels` values in each other (100), and refuses a map that has a key twice, a text that is not UTF-8
and all that RFC 8949 calls not well-formed. The 81 examples of its appendix A give the value they should, and every one of
their beginnings is refused.

Numbers with a fraction are written in 2, 4 or 8 bytes, the fewest that lose nothing. Whole numbers beyond `Int` are
`.large("18446744073709551615")`.

## What it does not do

- COSE and CWT, which are made of CBOR: [`passkeys`](../passkeys) reads the keys of one of them itself.
- A tag keeps its number and its value; what it means is yours to say. In a struct only its value is left.
- A field of type `[UInt8]` is a list of numbers. Use `cbor.Bytes` for bytes.
- It reads one value that is in memory whole, not a stream.

[examples/signed.sur](examples/signed.sur) seals a ticket. [`passkeys`](../passkeys) and [`surrealdb`](../surrealdb) read
with this package.
