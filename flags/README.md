# flags

A new thing for a few people first, then for more, and off again at once when it goes wrong: without a release.

```sh
suraes add flags                # writes flags = "0.1" in suraes.toml
```

```toml
# flags.toml
[newEditor]
groups = ["staff"]                    # our own people
share = 10                            # and a tenth of all others

[buyButton]
split = { buy = 1, basket = 1 }       # two forms, half of the people each

[chat]
on = false                            # off for everybody
```

```suraes
import pkg.flags

@derive(Json)
enum Feature: Equatable { newEditor, buyButton, chat }

let features = flags.open[Feature]("flags.toml")?        // once, when the program starts

if features.isOn(.newEditor, person: user.id, groups: user.groups) { … }
if features.form(.buyButton, person: user.id) == "buy" { … }
```

The names are an enum of yours, so a misspelt one does not compile. What has no rule is off.

| | |
|---|---|
| `[x]` alone, or `on = true` | for everybody |
| `on = false` | for nobody, whatever else is there |
| `people = ["42"]` | for these |
| `groups = ["staff"]` | for whoever is in one of these |
| `share = 2.5` | for so many of a hundred people |
| `split = { a = 1, b = 3 }` | which form those get who have it: a quarter `a`, the others `b` |

`people`, `groups` and `share` add up: one of them is enough.

- **The same person always gets the same answer**, on each server and after each start: it is computed from the name and the
  person, and kept nowhere. Those who had a thing keep it when its share grows. When the parts of a `split` change, some
  people change their form.
- **A person is any text that stays the same**: the id of a user, or a random one in a cookie for somebody not signed in.
  Without a person, only what is on for everybody is on.
- **The file is read again** every 10 seconds, or as often as `every:` says. A broken file changes nothing and is told in the
  log. A word that the package does not know makes a file broken: `shares = 10` would otherwise be on for everybody.
- `features.unknown()` gives the rules that the program does not know, to clean up.

## From a table

Several servers share a table better than a file. `from` takes whatever gives the rules:

```suraes
let features = flags.from[Feature](every: 30) {
    let rows = db.query("select name, rule from flags", []).mapErr { flags.FlagsError(text: it.message()) }?
    …
}?
```

`flags.read(text)` makes rules out of TOML, `flags.Rule(share: 10)` out of values. When it fails later on, the rules stay as
they were.

## Apps and tests

An app gets what is on for its person when they sign in, `features.allOn(person: id)`, a list of your enum, so it never sees
the rules or the names of other people.

In a test, `flags.only([Feature.newEditor])` has exactly these on.

A flag is no lock: who may do what is for [`access`](../access). [`examples/shop.sur`](examples/shop.sur) shows the rest.
