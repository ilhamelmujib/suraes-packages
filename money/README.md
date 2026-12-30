# money

Amounts of money: exact, with their currency, split without losing a cent.

```sh
suraes add money                # writes money = "0.1" in suraes.toml
```

```suraes
import pkg.money

let price = money.of("19.90", "EUR")?
let all = price.times(3) + money.of("4.90", "EUR")?       // 64.60 EUR
all.shown("en")                                           // €64.60
all.shown("de")                                           // 64,60 €
all.minor                                                 // 6460, to store
```

`0.1 + 0.2` is not `0.3` in the numbers that computers like best. A `Money` counts the smallest part of its currency in whole
numbers: cents for euros, yen for yen, a thousandth for Kuwaiti dinars. More digits than a currency has are an error, never
rounded in silence. Two currencies cannot be added or compared: that stops the program, since no answer would be right.

## Splitting

```suraes
(money.of("100.00", "EUR")?).split(among: 3)    // 33.34, 33.33, 33.33
(money.of("100.00", "EUR")?).shared([2, 1])     // 66.67, 33.33: two thirds and one third
```

The parts always add up to the whole.

## Taxes, tips, hours

```suraes
price.percent("11")                  // a tax on top of a price
total.taxWithin("11")                // the tax that is in a price already
rate.scaled("1.75")                  // for an hour and three quarters
```

Each rounds once, at the end, half a cent up; `by: .halfEven` is what some accounts want. Rates are texts, so `"0.1"` is a
tenth and nothing near it.

## What people read and type

```suraes
price.shown(language)                                  // Rp 150.000, ¥1,250, 12,50 €
price.shown(language, hasSign: false)                  // for a table
money.read(field.text, "IDR", language: "id")          // "Rp 150.000", "150.000", "150000"
```

`read` gives nil when it is not sure: `1.50` typed in Indonesian, where the point stands between thousands, may be one and a
half or a hundred and fifty. Ask again; do not guess with somebody's money.

The rupiah and some others are written without their cents. They appear when they are not 0, so nothing is hidden.

## Storing and sending

Keep `minor` and `currency` in two columns, or the whole value as JSON, `{"minor":1250,"currency":"EUR"}`. `price.amount` is
`12.50`, which most services take. Services that take payments may count in a way of their own: Stripe counts Icelandic
kronur with two digits, though they have none, so give [`stripe`](../stripe) the text: `stripe.amount(price.amount, price.currency)`.

What one currency is worth in another changes by the minute, and is not here.

[`examples/bill.sur`](examples/bill.sur) splits a dinner and a rent.
