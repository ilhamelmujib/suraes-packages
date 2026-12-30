# protobuf

Protocol Buffers: `.proto` files become structs that go to bytes, to JSON and back.

```sh
suraes add protobuf             # writes protobuf = "0.1" in suraes.toml
```

```proto
syntax = "proto3";
package shop;
message Order {
  enum State { STATE_UNSPECIFIED = 0; STATE_PAID = 1; }
  int64 id = 1;
  State state = 2;
  optional string note = 3;
}
```

Write the code once, and again when the file changes, with [examples/make.sur](examples/make.sur) or in a program of
yours:

```suraes
import pkg.protobuf

protobuf.generate("protos/shop.proto", to: "src/shop.sur")?
```

Then:

```suraes
import pkg.protobuf
import shop.{Order}

let bytes = Order(id: 7, state: .paid).encode()
let order = Order.decode(bytes)?
let text = protobuf.toJson(order)?                      // {"id":"7","state":"STATE_PAID"}
let again: Order = protobuf.fromJson(text)?
```

## What becomes what

| In the file | In Suraes |
|---|---|
| a message `Order`, and `Line` in it | the structs `Order` and `Order_Line`; a class when it holds itself |
| `user_id` | `userId` |
| all whole numbers | `Int`; a `uint64` above `Int.MAX` is the negative number with the same bits |
| `optional`, messages, and all single fields of proto2 | `T?` |
| `repeated`, `map` | `[T]`, `[K: V]` |
| `oneof paid_with` in `Order` | an optional enum `Order_PaidWith`: `paidWith: .card("visa")` |
| `STATE_PAID` of `enum State` | `.paid`; a number that the file does not name is `.unrecognized(9)` |

Fields that your code does not know, because the sender is newer, are kept in `unknownFields` and go out again.

proto2, proto3 and edition 2023 are read. The files of `google/protobuf` for times, durations, `Any`, `Struct`,
wrappers, field masks and `Empty` are in the package, and have their own forms in JSON: a `Timestamp` is
`"2026-12-30T08:15:00Z"`.

`fromJson` takes a name that the message does not have as an error. With `ignoreUnknown: true` it passes over it.

## Without generated code

```suraes
let types = protobuf.read("shop.proto") { name -> fs.readText("protos/{name}").ok() }?
types.toJson("shop.Order", bytes)?
types.fromJson("shop.Order", text)?
```

## Checked

The official conformance suite of protobuf 36.1, with its recommended tests, on 2026-12-30: 5,644 right and 1 wrong, for
proto2, proto3 and edition 2023, in bytes and JSON. The wrong one is an extension with a text that is not UTF-8: in
bytes, extensions are kept as they came and not looked into.

## What it does not do

- Extensions of proto2 have no fields in the generated code. They are kept, and are there in JSON.
- A `required` field that is missing is `nil` and no error, and defaults of proto2 are not filled in.
- The text format and editions after 2023 are not read.
- Calls to services: that is [`grpc`](../grpc), whose code generator is this one.
