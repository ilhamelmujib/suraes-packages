# countries

The countries of the world for a form: codes, names in 26 languages, currencies, calling codes.

```sh
suraes add countries            # writes countries = "0.1" in suraes.toml
```

```suraes
import pkg.countries

let c = countries.find("ID")                      // also "IDN"; nil when there is no such code
c.name("en")                                      // Indonesia
c.name("ja")                                      // インドネシア
(c.currency, c.callingCode, c.flag)               // IDR, 62, 🇮🇩
```

For a field in which somebody chooses:

```suraes
let mine = req.header("accept-language") ?? ""
countries.home(mine)                              // where they live, by the languages of their browser: a first choice
countries.list(mine, first: ["ID", "MY"])         // all by name, in the order of the alphabet, those two before
countries.search("cote", mine)                    // Côte d’Ivoire: accents do not matter, and English works too
```

- **Store the code** of two letters. Names change and differ by language.
- Any language can be asked for as browsers write it; one without names here gets the English ones. They are in English,
  Indonesian, Malay, Filipino, Vietnamese, Thai, Korean, Japanese, Chinese in both scripts, Hindi, Bengali, Urdu, Arabic, Persian,
  Turkish, Spanish, Portuguese, French, German, Italian, Dutch, Polish, Ukrainian, Russian and Swedish.
- The list is that of ISO 3166, with 249 entries, and Kosovo as `XK`, which most programs use. Many of them are territories and no
  states. The names, currencies and order are from [CLDR](https://cldr.unicode.org) 48, the calling codes from libphonenumber 9.0.45.
- `currency` is the one most used. A few countries have a second one.

Phone numbers are read by [`phone`](../phone), which takes the code as its `home:`; amounts are for [`money`](../money).

[`examples/form.sur`](examples/form.sur) shows a field.
