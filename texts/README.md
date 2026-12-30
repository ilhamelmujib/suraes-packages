# texts

What a server says, in the language of whoever reads it: pages, mails, errors. With plurals, dates and money as each
language writes them.

```sh
suraes add texts                # writes texts = "0.1" in suraes.toml
```

A file for each language, `texts/en.txt`, `texts/id.txt`, `texts/pl.txt`:

```text
# texts/en.txt
hello = Dear {name},
items.one = you bought {n} thing for {sum}.
items.other = you bought {n} things for {sum}.
```

```suraes
import pkg.texts

let all = texts.open("texts")?                                   // once, when the server starts

let t = all.asked(req.header("accept-language") ?? "")           // what the browser asks for
let t = all.language(user.language)                              // or what the person chose

t.text("hello", ["name": user.name])                             // Halo Ana,
t.counted("items", 3, ["sum": t.money(150000.0, "IDR")])         // Anda membeli 3 barang seharga Rp 150.000.
t.date("2026-12-31")                                             // 31 Desember 2026
```

The files are the same as those of an app made with [`ui`](../ui), so both can share them.

- **A language without texts** gets the nearest one, `pt-BR` for `pt`, and then the base language, `en` unless you say
  another. So does a single text that is missing.
- **Plurals** are those of the language: `one` and `other` in English, only `other` in Indonesian, `one`, `few` and `many` in
  Polish and Russian. Write a line for each form; `{n}` is the number as people write it.
- **Numbers, money, dates and times** follow the region: `1,234.50`, `1.234,50`, `١٬٢٣٤٫٥٠`; `$5.00`, `5,00 €`; `3:05 PM`,
  `15.05`. The table is from [CLDR](https://cldr.unicode.org) 48, for 105 languages and regions. Another language is written
  as English is.
- **What people typed** is read the same way: `t.read("1.234,5")` is 1234.5 in Indonesian, and nil when it is not sure. `t.price` writes an exact
  amount; for more with money, see [`money`](../money). `texts.plain("id")` gives the ways of a language without any texts.
- `t.locale.language` and `t.isFromRight` are for `<html lang="ar" dir="rtl">`.

## Texts that were forgotten

```suraes
@test fun textsAreWhole() {
    assertEq(texts.open("texts").unwrap().faults(), [])
}
```

It finds a text that a language lacks, one that is no longer in the base language, `{nam}` in place of `{name}`, and a plural
form that is missing: ``pl: `items.few` is missing``.

[examples/orders.sur](examples/orders.sur) writes a mail in three languages.

## What it does not do

- Translate.
- Escape: what you fill in stands there as it is. `web`'s templates and `mail`'s blocks do that.
- Choose words by `he` or `she`, or plurals of numbers with a point in them.
- Days in a time zone: give the day as it is where the reader is.
