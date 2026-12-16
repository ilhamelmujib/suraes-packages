# suraes packages

The official packages of [suraes](https://github.com/ilhamelmujib/suraes): libraries a
project adds when it needs them, written and checked by the suraes project to the same
rules as the standard library. The standard library holds what nearly every program
needs; anything named after a product (Redis, Postgres, S3) is a package here.

| Package | What | Add it |
|---|---|---|
| [redis](redis/) | Redis client: strings, hashes, lists, sets, pipelines | `suraes add redis --git https://github.com/ilhamelmujib/suraes-packages.git --tag redis-v0.1.0 --dir redis` |
| [postgres](postgres/) | PostgreSQL client: parameters, transactions, migrations, pipelines, COPY, LISTEN/NOTIFY | `suraes add postgres --git https://github.com/ilhamelmujib/suraes-packages.git --tag postgres-v0.1.0 --dir postgres` |

Then `import pkg.redis` in your program.

## Rules every package follows

- **Layout:** `suraes.toml` (with the oldest suraes it works with: `suraes = ">=0.3"`),
  `src/lib.sur`, `tests/`, `examples/`, `README.md` (starting with its `suraes add` line),
  `CHANGELOG.md`.
- **Names:** after what the package talks to (`redis`); public names are lowerCamelCase,
  as in the standard library.
- **Errors:** failures of the environment (network, server, input) are `Result` with the
  package's own error enum; only a caller's bug panics. A library never prints.
- **Resources:** connections close themselves; every network call has a timeout with a
  default. Tests end with no leaks.
- **No global state:** a client is a value you create.
- **Docs:** every public item has a doc comment.
- **Pure suraes first:** a protocol is written in suraes; a C library only when
  rewriting it makes no sense, and then loaded from the system.
- **Dependencies:** the standard library and other official packages only.
- **Versions:** semver per package, tags `<name>-v<version>` (`redis-v0.1.0`); `0.x`
  until the API has had a real user.

`sh .ci/check.sh [package…]` runs the checks the CI runs: formatting, tests (live tests
read a server's address from the environment, as `REDIS_ADDR` and `PG_URL`), the README's `suraes
add` line, and every example built from a new project that adds the package.

License: Apache 2.0 (`LICENSE`).
