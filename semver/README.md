# semver

Versions such as `1.4.2`: which one is newer, which ones a range allows, and what the next one is called.

```sh
suraes add semver               # writes semver = "0.1" in suraes.toml
```

```suraes
import pkg.semver

let have = semver.read("1.4.2") ?? …
let allowed = semver.range("^1.2") ?? …
allowed.has(have)                              // true
allowed.newest(released)                       // the one to take
have < newer                                   // 1.4.2 comes before 1.10.0
have.next(.minor)                              // 1.5.0
have.next(.minor, named: "beta")               // 1.5.0-beta.0
newer.isSafeAfter(have)                        // what the numbers promise; below 1.0.0 a new minor promises nothing
```

A version from somewhere else is best looked for: `semver.find("git version 2.39.5 (Apple Git-154)")` is `2.39.5`. `read` takes nothing
but a whole version.

## Ranges

| written | allows |
|---|---|
| `^1.2.3` | from 1.2.3, before 2.0.0; `^0.2.3` before 0.3.0 |
| `~1.2.3` | from 1.2.3, before 1.3.0 |
| `>=1.2 <2` or `>=1.2, <2` | both have to hold |
| `1.2 - 1.4` | from 1.2.0 through the last 1.4 |
| `1.x`, `1.*`, `*` | any at that place |
| `^1.2 \|\| ^2` | one of them |

**`1.2` alone means two things.** In npm it is any `1.2.…`; in Cargo and in `suraes.toml` it is the same as `^1.2`. This package reads it as
npm does, unless you write `semver.range("1.2", bare: .compatible)`.

**Previews are left out** (`2.0.0-beta.1`), so that nobody gets one unasked. A range that names a preview allows the others of the same
version; `previews: true` allows all that lie in between.

It answers as the `semver` of npm does, in 82,834 random cases without one difference. It does not work out which versions of many
packages go together.

[`examples/updates.sur`](examples/updates.sur) finds what can be brought up to date.
