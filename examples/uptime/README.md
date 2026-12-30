# uptime

A command-line monitor for websites and services. It tells you when something goes down and when it comes back: a shop, an API, a database port. One binary, no extra server. History is kept in SQLite, and alerts are printed or sent by email. Uses the [`yaml`](../../yaml), [`sqlite`](../../sqlite) and [`smtp`](../../smtp) packages.

Requires **Suraes 0.7 or newer**.

## What it shows

- A pure core with an I/O shell: the up/down rules are a pure function, tested without network or clock.
- Parallel checks with timeouts: one `scope`, one task per target.
- Alerts on changes, not on states, and no alert for a single blip.
- State persisted in SQLite, so a restart does not repeat an alert.
- A `protocol` for things with several implementations (print, email, in-memory for tests).
- Exit codes for automation (`uptime check` in cron or CI) and a long-running mode (`uptime watch`).

## Quick start

```sh
suraes build
./build/uptime check           # one round; exit 1 when a target is down
./build/uptime watch           # a round every `interval` seconds, alerts only on changes
./build/uptime report          # uptime, p50 and p95 per target, last 24 hours
./build/uptime report --hours 168 --config prod.yaml --db prod.db
```

Example `check` output:

```
  example site             ok    212 ms  [UP]
  local postgres           FAIL  0 ms  [DOWN] cannot connect to 127.0.0.1:5432: Connection refused (os error 61)
```

To try email without a real server, run Mailpit from [`../compose.yaml`](../compose.yaml) and open its inbox at http://127.0.0.1:8025.

## Project structure

```
uptime/
├── uptime.yaml
├── src/
│   ├── main.sur      # options (@derive(Args)) and the check / watch / report commands
│   ├── config.sur    # reads and validates the YAML
│   ├── check.sur     # one HTTP or TCP check; one round, all targets at once
│   ├── state.sur     # up/down rules: a pure function, no I/O
│   ├── monitor.sur   # wiring: check -> state -> save -> alert
│   ├── history.sur   # SQLite: check results, last state, summaries
│   └── alert.sur     # protocol Alerter: print, email, memory (for tests)
└── tests/
    ├── state_test.sur    # rules and configuration validation, no network
    └── monitor_test.sur  # against a pretend server (pkg.pretend); down, up, restart
```

The layout is flat: one file per role. The most important rule, when a target counts as down, lives in `state.sur` as the pure function `next(state, up, reason, failures) -> (State, Change?)`.

## How it works

| Pattern | Where | Why |
|---|---|---|
| **Pure core, I/O shell** | `state.sur` vs `monitor.sur` | The rules ("down after N failures in a row, up again on the first success, alert only on a change") are easy to test and read. `Monitor` only wires things together |
| **No alert for one blip** | `failures` | One timeout is not an outage. Alerts that fire too often get ignored |
| **Alert on change, not on state** | `next` | A target that is down for an hour produces one email, not 120 |
| **Parallel checks with timeouts** | `check.round` | Each target gets its own task inside a `scope`. A slow target only uses its own timeout, and a round takes no longer than the slowest target |
| **State is stored** | `states` table | After a restart or deploy, `uptime` remembers which targets are down, so there is no second "DOWN" alert |
| **A failed alert does not stop monitoring** | `Monitor.once` | If SMTP is down, the error is logged and the next round still runs |
| **Protocol where there are several implementations** | `Alerter` | Print, email and memory for tests. Storage is a plain class, since there is only SQLite |
| **Exit code for automation** | `check` | Cron, CI or a container health check only needs the exit code |
| **Validate configuration up front** | `config.check` | Duplicate names, a target without `url`/`tcp`, or `interval` 0 are rejected before starting, naming the offending target |

## Tests

```sh
suraes test     # rules, configuration, and real rounds against a test server
sh smoke.sh     # build, watch ../hello, stop it, and wait for the alert
```

## Configuration

What to watch is written in [`uptime.yaml`](uptime.yaml):

```yaml
interval: 30          # seconds between rounds
timeout: 5            # seconds a check may take
failures: 2           # failed checks in a row before a target is down

email:                # optional; without it alerts are only printed
  smtp: smtp://127.0.0.1:1025?starttls=none
  from: Uptime <uptime@localhost>
  to: [ops@example.com]

targets:
  - name: example site
    url: https://example.com/
    expect: 200                 # expected status (default 200)
    contains: Example Domain    # text the page must contain (optional)
  - name: local postgres
    tcp: 127.0.0.1:5432         # being able to connect is enough
```

| Setting | Default | Meaning |
|---|---|---|
| `interval` | 30 | Seconds between rounds (at least 1) |
| `timeout` | 5 | Seconds one check may take |
| `failures` | 2 | Failed checks in a row before a target is down |
| `email` | none | SMTP settings for alerts |
| `--config` | `uptime.yaml` | Configuration file |
| `--db` | `uptime.db` | SQLite history file |
| `--rounds` | 0 | For `watch`: stop after this many rounds (0: never) |
| `--hours` | 24 | For `report`: how far back to look |

## Next steps

- **Other notifications** (Slack, Telegram, webhook): add a class that satisfies `Alerter`, for example with `std.http.post`.
- **Run as a service**: `uptime watch` under systemd or in a container, with `--db` on a persistent volume.
- **Status page**: read the `states` and `checks` tables from a web app. SQLite in WAL mode is safe to read while `uptime` is writing.
