<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-root-dark.svg?v=3">
  <img alt="suraes packages" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-root-light.svg?v=3" width="100%">
</picture>
</p>

<p align="center">
  <img alt="written in pure suraes" src="https://img.shields.io/badge/written%20in-pure%20suraes-c9a45c?style=flat-square">
  <img alt="no C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="TLS 1.3" src="https://img.shields.io/badge/TLS-1.3-0e1512?style=flat-square">
  <a href="LICENSE"><img alt="license Apache 2.0" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

<p align="center">
  The official packages of <a href="https://github.com/ilhamelmujib/suraes">suraes</a>: database clients, a web framework<br>
  and protocol libraries written in suraes, with no C library and no OpenSSL,<br>
  each measured against the best libraries of C, Go and Rust.
</p>

## Packages

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-postgres.svg?v=3" width="48" align="left" alt="">
      <h3><a href="postgres/">postgres</a></h3>
      PostgreSQL: rows into your structs, transactions, migrations, pools, pipelines,
      COPY, LISTEN/NOTIFY, TLS 1.3 with SCRAM.
      <br><br>
      <b>Up to 1.9× faster than libpq</b>, and faster than the clients of C, Rust, Go,
      JavaScript and Python in every workload on Linux.
      <br><br>
      <code>v0.2.0</code> · <a href="postgres/#benchmarks">benchmarks</a> · <a href="postgres/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-mysql.svg?v=3" width="48" align="left" alt="">
      <h3><a href="mysql/">mysql</a></h3>
      MySQL: prepared statements, rows into your structs, transactions, migrations, pools,
      pipelines, LOAD DATA, TLS 1.2/1.3, caching_sha2 and native logins, unix sockets.
      <br><br>
      <b>Up to 4.6× faster than libmysqlclient and the clients of Rust, Go, JavaScript
      and Python</b> where the client is the cost; level where the server is.
      <br><br>
      <code>v0.2.0</code> · <a href="mysql/#benchmarks">benchmarks</a> · <a href="mysql/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-redis.svg?v=3" width="48" align="left" alt="">
      <h3><a href="redis/">redis</a></h3>
      Redis: every data type, pools, pipelines, transactions, publish/subscribe, Lua
      scripts, scans, TLS and unix sockets.
      <br><br>
      <b>At least 1.3× faster than the clients of C, Rust and Go</b>, in every
      workload on Linux.
      <br><br>
      <code>v0.2.1</code> · <a href="redis/#benchmarks">benchmarks</a> · <a href="redis/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-sqlite.svg?v=3" width="48" align="left" alt="">
      <h3><a href="sqlite/">sqlite</a></h3>
      SQLite: rows into your structs, prepared statements, transactions, migrations, a pool for
      tasks, functions in suraes. Loads the system's <code>libsqlite3</code> at run time: no
      header, no linking.
      <br><br>
      <b>Level with rusqlite</b>, and 2–4.5× ahead of the Go, JavaScript and Python clients
      on scans.
      <br><br>
      <code>v0.1.0</code> · <a href="sqlite/#benchmarks">benchmarks</a> · <a href="sqlite/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-mcp.svg?v=3" width="48" align="left" alt="">
      <h3><a href="mcp/">mcp</a></h3>
      The Model Context Protocol: a server (stdio and HTTP) and a client, for both eras
      of the protocol, tools, resources, prompts, progress, cancellation.
      <br><br>
      <b>More calls a second than the official SDKs of Rust, Go, TypeScript and Python</b>
      in every workload measured on macOS.
      <br><br>
      <code>v0.1.0</code> · <a href="mcp/#benchmarks">benchmarks</a> · <a href="mcp/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-web.svg?v=3" width="48" align="left" alt="">
      <h3><a href="web/">web</a></h3>
      A web framework: routes with parameters, middleware, JSON into your structs, forms and
      uploads, cookies, static files and server-sent events, on its own HTTP/1.1 server.
      <br><br>
      <b>Level with actix-web and axum in requests a second</b>, with half the idle memory of
      actix-web and a 0.47 MB binary.
      <br><br>
      <code>v0.1.0 · not tagged yet</code> · <a href="web/#benchmarks">benchmarks</a> · <a href="web/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-websocket.svg?v=3" width="48" align="left" alt="">
      <h3><a href="websocket/">websocket</a></h3>
      WebSocket (RFC 6455): a client for <code>ws://</code> and <code>wss://</code>, and the server
      side on its own or behind <a href="web/">web</a>; pings, fragments, the close handshake,
      the right close code for a peer that breaks the protocol.
      <br><br>
      Benchmarks and the Autobahn test suite are still to come.
      <br><br>
      <code>v0.1.0 · not tagged yet</code> · <a href="websocket/CHANGELOG.md">changes</a>
    </td>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-mongodb.svg?v=3" width="48" align="left" alt="">
      <h3><a href="mongodb/">mongodb</a></h3>
      MongoDB: BSON, typed documents, cursors, bulk writes, aggregation, indexes, sessions and
      transactions, retryable writes, pools, SCRAM logins, TLS.
      <br><br>
      <b>Faster than the official Go and Rust drivers on inserts, lookups and BSON</b>, with about
      3× less CPU per operation; behind them on start-up with a password login and on decoding
      into nested structs.
      <br><br>
      <code>v0.1.0 · not tagged yet</code> · <a href="mongodb/#benchmarks">benchmarks</a> · <a href="mongodb/CHANGELOG.md">changes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/icon-yaml.svg?v=3" width="48" align="left" alt="">
      <h3><a href="yaml/">yaml</a></h3>
      YAML 1.2: documents as values or as your <code>@derive(Json)</code> structs, every scalar
      style, anchors and aliases, tags, several documents in one text, and an emitter.
      <br><br>
      <b>Passes all 402 cases of the yaml-test-suite</b>, and stops alias bombs and deep nesting
      at set limits.
      <br><br>
      <code>v0.1.0 · not tagged yet</code> · <a href="yaml/CHANGELOG.md">changes</a>
    </td>
  </tr>
</table>

## Install

Add a package to your project, then import it:

```sh
suraes add postgres
suraes add mysql
suraes add redis
suraes add sqlite
suraes add mcp
suraes add mongodb
suraes add web
suraes add websocket
suraes add yaml
```

`suraes add` picks the newest release that works with your suraes (`suraes add redis@0.2.1`
picks one), and pins it in `suraes.toml`. Adding by name needs suraes 0.4; with suraes 0.3,
give the source: `suraes add redis --git https://github.com/ilhamelmujib/suraes-packages.git --tag redis-v0.2.1 --dir redis`.
mongodb, web, websocket and yaml have no release tag yet.

```suraes
import pkg.postgres
import pkg.mysql
import pkg.redis
import pkg.sqlite
import pkg.mcp
import pkg.mongodb
import pkg.web
import pkg.websocket
import pkg.yaml
```

## Why packages

The standard library holds what nearly every program needs; anything named after a
product (Redis, Postgres, S3) is a package here: a library a project adds when it needs
it, written and checked by the suraes project to the same rules as the standard library.

## Rules every package follows

- **Layout:** `suraes.toml` (with the suraes versions it was checked with:
  `suraes = ">=0.4, <0.5"`; a package for suraes 0.3 writes `>=0.3`, since 0.3 reads no bound),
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
- **Versions:** semver per package, tags `<name>-v<version>` (`redis-v0.2.0`); `0.x`
  until the API has had a real user. A patch release never breaks code; a change that
  does needs a new minor version and a `### Breaking` entry in the package's CHANGELOG,
  with how to move. When a new suraes minor comes out, every package is tested with it
  (suraes's own CI runs them with each `-dev` build) and released again with its bound
  raised.

`sh .ci/check.sh [package…]` runs the checks the CI runs: formatting, tests (live tests
read a server's address from the environment, as `REDIS_ADDR` and `PG_URL`), the README's `suraes
add` line, and every example built from a new project that adds the package.

`python3 assets/make_assets.py` redraws the banners and charts in `assets/`;
`python3 assets/make_glyph_icons.py` the icons of mongodb, web, websocket and yaml.

## License

Apache 2.0 (`LICENSE`).

<sub>PostgreSQL is a trademark of the PostgreSQL Community Association, MySQL a trademark
of Oracle and/or its affiliates, Redis a trademark of Redis Ltd., SQLite a trademark of Hipp, Wyrick & Company, Inc., and
MongoDB a trademark of MongoDB, Inc. These packages are not made, endorsed or supported by them; the
logos are shown only to say what each package talks to. The suraes logo belongs to the
suraes project.</sub>
