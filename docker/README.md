# docker

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/docker-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Containers that are ready when you get them, and gone when you are done:** a real database for a test, a tool that runs in its own box, images, logs and events.

```sh
suraes add docker           # or docker@0.1.0
```

Needs Suraes 0.7, and Docker 25 or newer.

```suraes
import pkg.docker

fun main() fails {
    let dk = docker.connect()?

    let db = dk.run("postgres:17-alpine", env: ["POSTGRES_PASSWORD": "secret"], ports: [5432])?
    print(db.address(5432)?)                    // 127.0.0.1:55012, and it answers

    let r = db.exec(["psql", "-U", "postgres", "-tA"], input: "select 6 * 7;")?
    print(r.text())                             // 42

    let sorted = dk.once("alpine", command: ["sort", "/in"], files: [docker.file("/in", "b\na\n")])?
    print(sorted.text())
}                                               // the database is removed here
```

## Where Docker is

`connect()` finds what the command `docker` uses: `DOCKER_HOST`, the chosen context (Docker Desktop, Colima, …), or the socket in its usual place. `host:` names another one, as
`tcp://build-server:2376`; with `DOCKER_TLS_VERIFY` and `DOCKER_CERT_PATH` it goes over TLS, for which the key of the client has to be of the kind P-256.

A program that runs in a container itself and gets the socket of Docker says `connect(portsAt: "host.docker.internal")`, as the ports of others are not at its own `127.0.0.1`.

## Ready means ready

`run` pulls the image when it is not there, starts the container and waits. How it knows:

| `ready:` | |
|---|---|
| `.auto` (if you say nothing) | the image's own health check, else each of `ports` answers |
| `.port(5432)` | something listens there. Docker takes every connection by itself, also when nobody does: this looks closer |
| `.log("ready to accept", 2)` | it wrote this text, twice |
| `.http(80, "/health")` | the page gives 200 to 399 |
| `.command(["pg_isready"])` | the command ends with 0 |
| `.all([…])`, `.healthy`, `.started` | |

When it ends or takes longer than `patience` (60 s), the error has its last lines:

```
docker: postgres:17-alpine ended with 1 before it was ready. It wrote:
Error: Database is uninitialized and superuser password is not specified.
…
```

## Gone means gone

A container belongs to its variable. It is removed when nobody has it any more, also when a function fails half-way; so are networks. When the program is killed, the next one on this
computer that uses this package removes what was left. It needs no helper container for it, and leaves those of programs that still run alone. After a restart of the computer,
after a program that ran in a container itself, or when nothing uses the package again, they stay: `docker rm -f $(docker ps -aq --filter label=suraes.owner)`.

`keeps: true` leaves a container running. `dk.container("name")` gets one that is there, and never removes it by itself.

## Running

| | |
|---|---|
| `run(image, …)` | a container that goes on |
| `once(image, command:)` | runs to the end; gives `code`, `text()` and `errorText()` |
| `ports: [80]` | on a free port here, which `address(80)` tells |
| `fixed: [80: 8080]` | on this one |
| `files: [docker.file(…)]` | put into it before it starts |
| `mounts: ["/data": "/home/me/data"]` | a folder here, or the name of a volume |
| `network:`, `alias:` | see below |
| `memory:`, `cpus:`, `user:`, `env:`, `name:` | |
| `more: "…"` | anything else of the API, as JSON |

Ports are open to this computer only, and not to the whole network as with `docker run -p`.

A container has `exec`, `log`, `follow` (line by line, as it comes), `write` and `read` for files, `files` for a folder, `usage`, `stop`, `start`, `pause`, `resume`, `kill`, `wait` and
`remove`. The `input` of a command goes through a file in the container's `/tmp`, and needs a shell there.

```suraes
let net = dk.network()?
let web = dk.run("nginx:1.27-alpine", network: net.name, alias: "web", ready: .log("start worker process", 1))?
let page = dk.once("alpine", command: ["wget", "-qO-", "http://web/"], network: net.name)?
```

## Images

```suraes
dk.build("shop", tag: "shop:dev", args: ["VERSION": "3"], onProgress: { p -> print(p.text) })?
dk.push("ghcr.io/me/shop:3")?
```

`build` reads a folder and its `.dockerignore`; `buildText` takes the Dockerfile as text. A step that fails is an error with what it wrote. `pull` and `push` use the account that
`docker login` left. `images`, `tag` and `removeImage` do what they say.

Images are built by the older of Docker's two builders: `RUN --mount` and other parts of BuildKit are not possible.

`dk.events { e -> … }` tells what happens, and `dk.call("GET", "/info")` sends any other request.

## What was tried

The tests run against Docker 29.8 on a Mac (Docker Desktop), on macOS and from Linux, over the socket and over TLS with a certificate of the client, with a registry that asks for a
password. **Podman, Colima and Windows were not tried.** Named pipes of Windows are not possible: there, let Docker listen on `tcp://`.

## Trademarks

This is an independent client for [Docker](https://www.docker.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Docker, Inc.. Docker and the Docker logo are trademarks or registered trademarks of Docker, Inc. in the United States and/or other countries.
