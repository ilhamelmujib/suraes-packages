# property

Tests with values nobody thought of: you say what has to hold for all of them, and get the simplest one for which it does not.

```sh
suraes add property             # writes property = "0.1" in suraes.toml
```

```suraes
import pkg.property

@test
fun theDiscountIsSplitInFull() {
    property.check { d ->
        let prices = d.list(least: 1) { d.int(1, 500) }
        let discount = d.int(0, 100)
        assertEq(split(discount, prices).sum(), discount)
    }
}
```

`d` gives other values in each of 200 runs. When one fails, simpler ones are tried until nothing simpler fails:

```
property: it does not hold (case 1 of 200, seed 1, made simpler 11 times). With
    list [1, 1]
    int 1
panic: assertEq failed:
    left : 0
    right: 1
 --> tests/basket_test.sur:8:9
To try it first from now on: property.check(first: ["0.1.0.0.1"])
```

It works with any test you have: `assert`, `assertEq`, an index out of bounds, an overflow, and a loop that does not end.

## What `d` gives

| | |
|---|---|
| `d.int()`, `d.int(1, 9)` | the ends and small numbers more often than others; without ends also `Int.MIN` |
| `d.double(0.0, 1.0)` | whole ones and long ones; `odd: true` also gives NaN and infinity |
| `d.text(most: 20)`, `d.text(of: "0123456789")`, `d.char()` | quotes, line ends, accents, parts of an emoji, and other things programs trip over |
| `d.bool()`, `d.bytes()`, `d.maybe { … }` | |
| `d.one(["a", "b"])`, `d.shuffled(xs)` | one of these; these in another order |
| `d.list(most: 5) { … }` | each value made by the block |
| `d.any()` | a struct with `@derive(Record)`: `let o: Order = d.any()` |

There is nothing more to learn: a value of your own is made in a function that takes a `Draw`, and it is made simpler like the others.

```suraes
fun order(d: Draw) -> Order = Order(number: d.int(1, 9999), lines: d.list(least: 1) { line(d) })
```

What is worth checking: that what was written is read back the same, that doing it twice changes nothing more, that a quick way gives what a
slow one gives, that nothing anybody sends makes it panic.

## Good to know

- **The values are the same every time**, so a test that passes for you passes for others. `PROPERTY_SEED=random suraes test` shows
  others, and `PROPERTY_COUNT=100000` looks longer.
- **`first:` keeps a failure.** Its numbers are the choices the test made, so a test that asks for other values makes something else
  of them.
- **The cases run in a second process**, which is how a crash can be looked at. What a test changes in memory is not seen outside of it. On
  Windows and in the browser there is none: there a failure ends the test at once, and is not made simpler.
- **Making it simpler takes 12 seconds at most.** A single case may take 5 (`seconds:`).

It is in `suraes.toml` like any other package: there are no packages for tests alone yet, so a library that adds it passes it on to those who
use the library.

[`examples/basket.sur`](examples/basket.sur) finds a mistake in a discount.
