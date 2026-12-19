# hello

The smallest web program that is still structured properly: one app, two routes, three tests. Start here if you are new to suraes and the [`web`](../../web) package.

## What it shows

- A web app built by `app.build()` and returned as a `web.App`, without opening a socket
- Tests that call routes in-process with `app.handle(web.request(...))`
- A thin `main.sur` that reads the address from the environment and listens
- A smoke script that builds the binary, runs it and checks it with `curl`

Requires **suraes 0.3 or newer** (`suraes = ">=0.3"`). The only dependency is `web`; no database or other server is needed.

## Project structure

```
hello/
├── suraes.toml          # project name, minimum suraes version, dependencies
├── src/
│   ├── main.sur         # reads the address, then listens
│   └── app.sur          # build() -> web.App: all the routes
├── tests/
│   └── app_test.sur     # app.build().handle(web.request(...))
└── smoke.sh             # build, run, check with curl
```

## Quick start

```sh
suraes run
```

```sh
curl localhost:8080/            # Hello, world!
curl localhost:8080/hello/Ana   # {"message":"Hello, Ana!"}
```

Change the address through the environment: `HELLO_ADDR=0.0.0.0:3000 suraes run`.

## How it works

One decision here is worth copying even in a program this small: **`main.sur` stays thin.** Routes are assembled in `app.build()`, which returns a `web.App` without opening a socket. Tests can therefore call `app.handle(web.request("GET", "/"))`: fast, no port, no `sleep`. `main` only reads configuration and calls `listen`.

As an app grows, `build` takes its dependencies (database, cache) as arguments and `main` becomes the only place that chooses them. That is how [notes-service](../notes-service) is structured.

## Tests

```sh
suraes test      # calls the routes without opening a port
sh smoke.sh      # build, run, then check with curl like a real user
```

## Configuration

| Variable     | Default          | Meaning                  |
|--------------|------------------|--------------------------|
| `HELLO_ADDR` | `127.0.0.1:8080` | Address the server binds |

## Make your own project

```sh
suraes new my-app
cd my-app
suraes add web      # writes the git dependency into suraes.toml
```

Then copy `src/app.sur` and `src/main.sur` from here. In this repository `suraes.toml` uses `path = "../../web"` so the example is always tested against the latest package code. In your project, `suraes add` writes the git form pinned to a tag.

## Next steps

- [Cookbook](../README.md#cookbook): one recipe for every package.
- [notes-service](../notes-service): a full API with accounts, a database, a cache and tests.
