# slug

Addresses out of titles, in whatever script they are written: `/ten-ideas-for-a-rainy-day`.

```sh
suraes add slug                 # writes slug = "0.1" in suraes.toml
```

```suraes
import pkg.slug

slug.of("Ten Ideas for a Rainy Day!")            // ten-ideas-for-a-rainy-day
slug.of("Über uns & Kontakt", language: "de")    // ueber-uns-und-kontakt
slug.of("Десять идей")                           // desyat-idey
slug.of("北京欢迎你")                             // bei-jing-huan-ying-ni
slug.of("नमस्ते दुनिया")                          // namaste-duniya
```

When it is taken, it gets a number:

```suraes
slug.free(address) { name -> pages.exists(name) }?         // asks for one after the other: news, news-2, news-3
slug.next(address, taken)                                  // the same with a list of those that are taken
```

Have the column `unique` in the database as well, since two people may ask at the same moment.

- **`language`** makes it better when you know it: `ä` is `ae` in German and `a` elsewhere, `г` is `h` in Ukrainian, `&` becomes the
  word for it.
- **`longest: 80`** cuts after a word.
- **`isLatin: false`** leaves letters of other scripts as they are. Browsers show them, but a copied address is full of `%D0%9F`.

It is near to how a word is said, not a translation, and not made to be turned back. Arabic and Hebrew are written without most
of their vowels, so they come without: `mrhba`. For Chinese it takes the most common way to say each letter in Mandarin, by the
[Unihan](https://www.unicode.org/charts/unihan.html) table of Unicode 17. Some letters stay as they are: those of Thai and its neighbours, and
Japanese with Chinese letters in it, where the sentence decides how they are said.

A title without a letter or a digit, such as `🎉`, gives an empty text. Take the number of the page then.

Keep the address when a title changes, or old links break.

[`examples/titles.sur`](examples/titles.sur) makes one of whatever you type.
