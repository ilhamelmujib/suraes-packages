# phone

Telephone numbers of all countries: read as people type them, checked, kept in one form, and shown as people know them.

```sh
suraes add phone                # writes phone = "0.1" in suraes.toml
```

```suraes
import pkg.phone

let n = phone.read("0812-3456-7890", home: "ID")?
n.text              // +6281234567890: what to keep, and to send to
n.national          // 0812-3456-7890
n.international     // +62 812-3456-7890
n.country           // ID
n.kind              // .mobile
n.isMobile          // whether a message can reach it
```

`home` is the country of the person who types. Without `+` nobody can know which country is meant. These are all the same
number: `0812 3456 7890`, `+62 812 3456 7890`, `62812-34567890`, `+62 (0) 812 …`, `tel:+62-812-3456-7890`, and the same in
Arabic or other digits. An extension, as in `(650) 253-0000 ext. 12`, is in `n.ext`.

**Keep `n.text`.** Two people who write their number in two ways have the same one there, so it can be the key of an account.

When it is no number, the error says what is wrong: `.noNumber`, `.noCountry`, `.unknownCode`, `.tooShort`, `.tooLong` or
`.notInUse`.

## In a field, while somebody types

```suraes
phone.typing("08123456", home: "ID")        // 0812-3456
phone.typing("+4420794", home: "ID")        // +44 20 794
```

Give it what is in the field after each key, and show what comes back. For a list of countries there are
`phone.countries()`, `phone.codeOf("ID")` and, as a hint in an empty field, `phone.example("ID")`.

## New numbers

The countries give out new ranges every month, and the numbers data in this package is that of libphonenumber 9.0.45
(`phone.dataVersion()`). A number from a newer range is `.notInUse`. Where turning somebody away is worse than a wrong
number, take it with `anyRange: true`, and send a code to find out.

## Checked

Against the library of Google with the same data (`google-libphonenumber` 3.2.49), on 2026-12-30: 101,110 numbers of all
countries, right ones, changed ones and random ones. Each gave the same answer: whether it is one, its country, what it
is for, and how it looks at home and abroad. Reading and showing one takes about 4 µs.

## What it does not do

- Know whether a number is in use, or whose it is: send a code.
- Short numbers such as 112, and words in place of digits (`1-800-FLOWERS`).
- Names of countries, networks, or places.

The data is by the authors of [libphonenumber](https://github.com/google/libphonenumber), under the Apache License 2.0.
[tools/data.sur](tools/data.sur) makes it anew from a later version.
