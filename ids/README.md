# ids

Names for things in addresses and databases: short random ones, ones in the order of time, and numbers that do not show.

```sh
suraes add ids                  # writes ids = "0.1" in suraes.toml
```

```suraes
import pkg.ids

ids.random()                                   // V1StGXR8_Z5jdHi6B-myT
ids.random(8, letters: ids.READABLE)           // k7mx2pwr: nothing that is taken for something else, and no words
ids.ordered()                                  // 01KDQ8Z6VQ3M5T7N9X2B4C6D8F: later ones sort after earlier ones
```

| for | take |
|---|---|
| a link that only those who have it may open | `random()`, not shorter |
| the key of a table | `ordered()`, or `uuid.v7()` of the standard library |
| a code that people read out or type | `random(8, letters: ids.READABLE)` |
| the number of an order in an address | `hidden` |

## How short may it be?

```suraes
ids.risk(1_000_000, length: 8, letters: ids.READABLE)         // 0.83: two of a million will surely be the same
ids.lengthFor(1_000_000, letters: ids.READABLE)               // 13 letters: less than one chance in a million
```

`risk` is the chance that any two of so many are the same. With a `unique` column and one more try, shorter ones are fine too.

## Numbers that do not show

`/orders/1024` tells everybody that there were 1024 orders, and that 1023 is the one before.

```suraes
let orders = ids.hidden("a text of yours")     // the same text for ever, or all addresses change
orders.show(1024)                              // six letters, always the same ones
orders.read(req.param("id")) ?? …              // 1024 again; nil for what was not made here
```

`showAll([7, 1024])` puts several numbers into one text. Each number has exactly one text, and no vowels are used, so no words come
out.

**It is no lock.** Somebody with enough of them can work out the order of the letters. Whether a person may see order 1024 has to be
checked as before.

It works as [Sqids](https://sqids.org) does; `ids.sqids(alphabet, shortest:, blocked:)` makes the same texts as its libraries in other
languages, when both have the same alphabet and the same words to avoid.

[`examples/orders.sur`](examples/orders.sur) has one of each.
