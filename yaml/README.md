# yaml

YAML 1.2 for suraes, written in suraes: read and write documents as values or as your own
`@derive(Json)` structs.

- Block and flow collections, every scalar style (plain, quoted, literal `|`, folded `>` with
  chomping and indentation indicators), anchors and aliases, core-schema tags, several documents
  in one text, comments.
- The YAML 1.2 core schema: `yes`, `no`, `on` and `off` are text, not booleans.
- Conformance: passes **402 of 402** cases of the [yaml-test-suite](https://github.com/yaml/yaml-test-suite)
  (every valid document gives the expected value, every invalid one is refused).
- Safe on hostile input: an alias bomb stops at `MAX_NODES`, deep nesting at `MAX_DEPTH`.

## Install

```sh
suraes add yaml            # or yaml@0.1.0
```

## Quick start

```suraes
import std.fs
import pkg.yaml

@derive(Json)
struct Config {
    name: String
    port: Int = 8080
    hosts: [String] = []
}

fun main() -> Result[(), Error] {
    let cfg = yaml.decode[Config](fs.readText("config.yaml")?)?
    print(yaml.encode(cfg))
    ok(())
}
```

Without a struct, read a `Value` and walk it:

```suraes
let doc = yaml.parse(text)?
let host = doc.path("servers.0.host")?.asStr()
```

## API

| | |
|---|---|
| `parse(text)` | the one document of `text` as a `Value` (several documents are refused) |
| `parseAll(text)` | every document, separated by `---` and ended by `...` |
| `decode[T](text)` | the document as a `T: Json`, with its defaults and optional fields; errors name the place (`$.servers[1].port: …`) |
| `encode[T](value)` | a `T: Json` as a YAML document |
| `emit(v)`, `emitAll(docs)` | a `Value`, or several, as YAML text |
| `toJson(v)`, `fromJson(text)` | between a `Value` and JSON text |

`Value` is an enum: `null`, `bool`, `int`, `float`, `str`, `seq([Value])`, `map([(Value, Value)])`
(a mapping keeps the order of the text).

| `Value` method | |
|---|---|
| `get(key)` | the value of a text key in a mapping, or `nil` |
| `at(i)` | item `i` of a sequence, or `nil` |
| `path("servers.0.host")` | a node by dotted keys and indexes, or `nil` |
| `asStr()`, `asInt()`, `asDouble()`, `asBool()`, `asList()` | the node as that type, or `nil` |
| `isNull()`, `count()` | |
| `toString()` | the node as YAML text |

Errors read `yaml: line 3 column 5: …`.

## Limits

- `MAX_NODES` (10,000,000): the nodes a text may make, each use of an alias counted again, so a
  "billion laughs" document is refused instead of exhausting memory.
- `MAX_DEPTH` (512): the deepest nesting of collections.
- Duplicate keys in a mapping are an error.
- Comments are dropped when a document is read; `emit` does not write them.
- Tags other than the core schema's are accepted and ignored; there is no custom-type hook.
