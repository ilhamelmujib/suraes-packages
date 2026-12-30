# config

**The settings of a program, from the environment into a struct of yours.** Everything that is missing or wrong is named at once, before the program starts. No other package.

```sh
suraes add config           # or config@0.1.0
```

Needs Suraes 0.7.

## Quick start

```suraes
import pkg.config
import pkg.config.{Invalid}

struct Settings {
    addr: String
    databaseUrl: String
    pool: Int
    key: String
    worker: String
}

fun load() fails Invalid -> Settings = config.read("SHOP", file: ".env") { c ->
    Settings(
        addr: c.text("ADDR", or: "127.0.0.1:8080"),
        databaseUrl: c.secret("DATABASE_URL"),
        pool: c.int("DB_POOL", or: 16, least: 1, most: 100),
        key: c.secret("KEY", least: 32),
        worker: c.among("WORKER", ["inline", "off"], or: "inline"),
    )
}
```

The names begin with `SHOP_`. With `or:` a setting may be left out; without it, it is needed. When something is wrong, the message has a line for each:

```
SHOP_DATABASE_URL is not set
SHOP_DB_POOL is "abc": a whole number is needed
SHOP_KEY needs at least 32 characters
```

[`examples/shop.sur`](examples/shop.sur) is a whole program.

## What it reads

| | |
|---|---|
| `text` | a text as it stands |
| `secret` | the same for passwords, keys, and addresses with a password in them: the value is in no message. `least:` characters |
| `int` | a whole number; `least:` and `most:` |
| `double` | a number, as `0.3` |
| `flag` | `true`, `yes`, `on`, `1`, or `false`, `no`, `off`, `0` |
| `among` | one of the texts you name |
| `list` | texts with commas between them |

- **A rule of your own:** `c.check("CERT", cert.isEmpty == key.isEmpty, "goes with SHOP_KEY")`.
- **Names that go on:** `c.within("DB").int("POOL")` reads `SHOP_DB_POOL`.
- **Names without your prefix:** `c.shared().text("S3_ENDPOINT", or: "")`.

## The `.env` file

For your own computer: lines `NAME=value`, comments with `#`, and quotes for values with spaces around them or over several lines. What the environment sets comes first, and a file that is missing is no mistake. Put it in `.gitignore`.

`$NAME` inside a value is not filled in. Only `config` sees the file: a package that reads the environment by itself, as `openai.fromEnv()` does, does not.

## In a test

```suraes
let s = config.read("SHOP", values: ["SHOP_KEY": "…"], make: settings)
```

`values` stand in for the environment, so tests do not disturb each other.

## Good to know

- An empty value is as if it was not set, as Docker Compose passes on what you leave out.
- The function runs to its end also when something is wrong, with `""`, `0` or `false` for what is missing. Let it only read, and connect afterwards.
- `secret` keeps a value out of the messages of this package. Your struct holds it as a plain text: do not print the struct.
- A name that nobody asked for, as one with a typing mistake, is not noticed when the setting has an `or:`.
