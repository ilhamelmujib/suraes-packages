# toml

Reads TOML into your structs, writes them, and changes one value in a file while its notes and its order stay.

```sh
suraes add toml                 # writes toml = "0.1" in suraes.toml
```

```suraes
import pkg.toml

@derive(Json)
struct Settings {
    name: String
    port: Int = 8080
    tags: [String] = []
}

let settings: Settings = toml.decode(fs.readText("settings.toml")?)?
print(toml.encode(settings)?)
```

A field with a value of its own may be missing in the file; `nil` is left out when writing. An error says the line:
`toml: line 2: "nope" is no value: a text needs quotes`.

## Changing a file

```suraes
var doc = toml.parse(fs.readText("suraes.toml")?)?

let name: String? = doc.get("package.name")
doc.keys("dependencies")                                    // ["web", "redis"]

doc = doc.set("package.version", "0.2.0")?                  // where the old one stood
doc = doc.set("dependencies.redis", "0.4")?                 // new: after the others of its table
doc = doc.set("dependencies.web.tag", "v1")?                // within a { … } too
doc = doc.remove("tools")?                                  // a table, with the notes right above it
fs.writeText("suraes.toml", doc.text)?
```

A path is the keys with dots between them. A key with other signs stands in quotes, `package."a.b"`, and a number is a
place in a list, `servers.0.name`. `set` takes anything with `@derive(Json)`; a struct becomes a table on one line.

## What it reads and writes

- It reads TOML 1.1, and so 1.0 too. It writes only what readers of 1.0 understand.
- All 720 documents of the [official tests](https://github.com/toml-lang/toml-test) for 1.1 give what they should: 218
  that are right, each also written and read again, and 502 that are wrong.
- A date or time is a `String` in your struct, always as `1979-05-27T07:32:00Z`. In `toml.Value` it is `.time`.
- For tables that are no struct of yours there is `doc.value(path)`, `doc.whole()` and `toml.write(value)`.

## What it does not do

- A struct is written with its dates in quotes: they are texts there. Use `toml.Value` for a date without.
- `set` does not put something in place of a whole table with lines of its own; `remove` it first.
- `inf` and `nan` cannot go into a struct.
- After each change the whole text is read again: made for settings, not for files of many megabytes.

[examples/release.sur](examples/release.sur) writes a new version into a `suraes.toml`.
