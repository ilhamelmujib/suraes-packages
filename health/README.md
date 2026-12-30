# health

What the host of a server asks it: are you alive, can you work, and please stop. A new version then goes out without a
request that fails.

```sh
suraes add health               # writes health = "0.1" in suraes.toml
```

```suraes
import pkg.health

let state = health.checks()
state.add("database") { pool.execute("select 1") }
state.add("cache", isNeeded: false) { redis.ping() }       // shown, but the server works without it

state.serve(&app, "0.0.0.0:8080")?                         // in place of app.listen
```

| Address | says | for |
|---|---|---|
| `/livez` | 200 while the program answers | starting it again when it hangs. It looks at nothing else, since a new start does not bring a database back |
| `/readyz` | 200 while it can work, otherwise 503 | sending it requests or not |

`/readyz` gives the parts as JSON, with a name, whether it is well, and how long the look took. **Why** something is away is
only in the log, since it may name addresses that are nobody's business; the log tells it once when it goes and once when it
is back.

Checks run at the same time, each `within: 2` seconds unless you say another. What was seen is true for one second, so many
who ask do not become many questions to the database. A check that panics is one that failed.

## Stopping

`serve` returns when the host asks the program to end, or after Ctrl-C:

1. `/readyz` says 503, and for `pause: 3` seconds all goes on as before: those who send requests need a moment to hear of it.
2. No new connection is taken, and what is being answered gets `grace: 6` seconds to end.
3. `serve` returns, and you close what else is open.

Both together have to be shorter than the host waits before it ends a program by force: 10 seconds with `docker stop`, 30 in
Kubernetes. For a server that you start yourself, `state.routes(&app)` adds the addresses, and `state.stop(server)` does the
three steps. Windows has no such signal in Suraes yet, so there `serve` fails; use these two.

```yaml
# Kubernetes
livenessProbe: { httpGet: { path: /livez, port: 8080 } }
readinessProbe: { httpGet: { path: /readyz, port: 8080 }, periodSeconds: 2 }
```

How busy a server is, is for [`otel`](../otel) or [`prometheus`](../prometheus).

[`examples/server.sur`](examples/server.sur) is one to try with `curl` and Ctrl-C.
