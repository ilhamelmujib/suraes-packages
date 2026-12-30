# diff

What changed between two texts, lists or values; patches; and two changed copies made into one.

```sh
suraes add diff                 # writes diff = "0.1" in suraes.toml
```

```suraes
import pkg.diff

for p in diff.words("the red fox", "the quick fox") {
    when p.kind {
        .same -> show(p.text)                                   // "the ", " fox"
        .gone -> showStruck(p.text)                             // "red"
        .came -> showUnderlined(p.text)                         // "quick"
    }
}
```

`diff.lines` does the same line by line, `diff.letters` for a word with a mistake, and `diff.changes(old, new)` for any two
lists: it gives the places, as few as there can be. (When thousands of lines differ, there may be a few more than that.)

## What somebody changed in a value

```suraes
for f in diff.fields(before, after) { note("{user} changed {f}") }
// ana changed address.city: "Bandung" → "Solo"
// ana changed items[2]: nothing → {"name":"oil","price":3}
```

For a history, or a mail about an order. It takes any value with `@derive(Json)`; `f.path`, `f.old` and `f.new` give the
parts. An element put into a list is one difference, not a change of all that follow. Whole numbers beyond 2^53 are not told
apart: keep such ids as text.

## Patches

```suraes
let patch = diff.patch(old, new, name: "src/app.sur")
fs.writeText("fix.patch", patch.toString())?                    // as `git diff` writes it

for p in diff.readPatches(text)? {                              // from `git diff` or `diff -u`
    let changed = p.apply(fs.readText(p.from)?)?
}
```

A place that has moved is found by the lines around it. What does not fit is an error, with nothing changed. `patch.back()`
is the way back. **Names in a patch from others can lead anywhere**: look at `p.from` and `p.to` before you write a file.

## Two copies made into one

```suraes
let both = diff.merge(base, mine, theirs)                       // what both began with, and what each has now
if both.hasConflicts { ask(both.parts) } else { save(both.text()) }
```

Changes in different places are all made. Where both changed the same place, each in another way, `both.parts` has what was
there, mine and theirs; `both.text()` shows it between `<<<<<<<` and `>>>>>>>` as git does, and
`both.settled { _, mine, theirs -> mine + theirs }` settles it.

[examples/letter.sur](examples/letter.sur) shows it all.

## What it does not do

- Show it: `ui` has a view for differences.
- Merge while several people type: that is [`merge`](../merge), which needs no common beginning.
- Pictures and other files that are no text, and renames in a patch.
