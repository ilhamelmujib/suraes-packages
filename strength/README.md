# strength

How long a password holds against somebody who guesses, why, and what would make it better.

```sh
suraes add strength             # writes strength = "0.1" in suraes.toml
```

```suraes
import pkg.strength

let g = strength.of(password, about: [user.name, user.email, "Warung Kopi"])
if !g.isGood() {
    g.why?.text(.indonesian)                   // Ini mirip kata sandi yang dipakai banyak orang.
    g.advice.map { it.text(.indonesian) }      // Tambahkan satu atau dua kata yang jarang dipakai. …
}
```

"At least 8 characters, a capital and a digit" lets `Password1!` through and turns `lentera biru makan awan` away. This looks at what
one who guesses would try: 30,000 passwords from stolen lists, words of English, Indonesian and Spanish, names, `4` for `a`, words
backwards, rows of keys, repeats, `abc`, years and dates, and what is known about the person.

| score | |
|---|---|
| 0 | guessed at once |
| 1 | by trying a while at the door |
| 2 | by many computers at the door |
| 3 | holds when the list of the server was stolen and is well protected: `isGood()` from here |
| 4 | also when it is not so well |

`guesses` is the number behind it, and `holds()` makes seconds of it. `why` and `advice` are cases of an enum, so an app can say them in
its own words; texts in English, Indonesian and Spanish are there.

## What to know

- The rules and numbers are those of [zxcvbn](https://github.com/dropbox/zxcvbn). With the same word lists both gave the same number
  for all of 3,912 passwords. Two things are different: years after 2019 count as years, and the reason comes from the longest piece that
  is known.
- It looks at the first 64 letters. More make a password only better, and nobody can keep a server busy with a very long one.
- It does not ask anybody whether a password was stolen. The password stays in the program, and the lists make that about 1 MB larger.
- On a server, check it again after the page did. How passwords are kept is the work of `auth`.
- The lists are what people really take as passwords, so they contain rude words. They are never shown.

The lists come from zxcvbn and zxcvbn-ts, both under the MIT License: see [`LICENSE-zxcvbn.txt`](LICENSE-zxcvbn.txt).
[`examples/signup.sur`](examples/signup.sur) shows what a page for signing up would say.
