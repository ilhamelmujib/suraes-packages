# grafana

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/grafana-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Dashboards and alerts as Suraes, which never write over what somebody changed by hand.** Also data sources, queries into your own structs, and marks for releases.

```sh
suraes add grafana           # or grafana@0.1.0
```

Needs Suraes 0.7, and Grafana 12 or 13; contacts and alert rules need 13.

```suraes
import pkg.grafana
import pkg.grafana.{Dashboard, Panel, Query}

fun main() fails {
    let g = grafana.connect()?

    g.saveFolder("shop", "Shop")?
    g.save(Dashboard(id: "orders", title: "Orders", folder: "shop", source: .prometheus("prom"), panels: [
        Panel(title: "Now", look: .number, queries: [Query(text: "sum(rate(orders_total[5m]))")], width: 6, unit: "reqps"),
        Panel(title: "By country", queries: [Query(text: "sum by (country) (rate(orders_total[5m]))", legend: "\{\{country\}\}")], width: 18, unit: "reqps", isStacked: true)
    ]))?
}
```

`connect()` reads `GRAFANA_URL` and `GRAFANA_TOKEN`, the token of a service account with the role Editor, or takes `server:` and `token:`. Data sources need the role Admin.

## Dashboards

Run it at every release. `save` returns false when all was as it should be, and then writes nothing.

**When somebody changed the dashboard in the browser, `save` stops** with an error that says who and when, and `e.isChanged()` is true. Take the change over into the code, or write over it with `over: true`. The same happens with a dashboard that your program never saved.

| | |
|---|---|
| `look:` | `.lines`, `.bars`, `.number`, `.gauge`, `.levels`, `.table`, `.heatmap`, `.pie`, `.logs`, `.words`, `.heading`, or `.other("id")` for any plugin |
| `width:`, `height:` | of 24; the panels flow from left to right by themselves |
| `unit:`, `min:`, `max:`, `decimals:` | how values are written |
| `steps:` | colours by value: `[Step(from: 0.05, color: "red")]` |
| `options:` | anything else of a plugin, as JSON |
| `variables:` | choices at the top: fixed `values:`, or a `query:` |

A `Query` is PromQL, LogQL or SQL, by the kind of its source. For other sources it is the JSON that they want.

`saveJson` keeps an exported dashboard in the same way. `dashboard(id)` reads one, `dashboards(folder:)` lists them.

[`examples/shop.sur`](examples/shop.sur) is a whole shop: dashboard, alert, and a mark for each release.

## Alerts

```suraes
g.saveContact(Contact(name: "Ops", ways: [.mail(["ops@example.com"]), .webhook(url: "https://shop.example.com/alerts", secret: secret)]))?

g.saveRule(Rule(id: "shop-errors", title: "The shop fails", folder: "shop", query: Query(text: errors), source: .prometheus("prom"),
    limit: .above(0.05), lasting: "5m", summary: "\{\{ $values.B.Value \}\} of all requests fail", tells: "Ops"))?
```

Each line in the answer of the query is an alert of its own; `$values.B` is its last value. Grafana takes a rule for a data source that does not exist; here that is an error.

`firing()` tells what is on now. In your server, read what the webhook gets:

```suraes
let n = grafana.notice(body, secret: secret, signature: request.header("x-grafana-alerting-signature"), stamp: request.header("x-grafana-alerting-timestamp"))?
for a in n.alerts { print("{a.isFiring} {a.summary}") }
```

It refuses a notice that somebody else sent, and one that is older than five minutes.

## Marks

```suraes
let id = g.mark(Mark(text: "version 12", tags: ["release"]))?
```

They are drawn into every dashboard with `marks: ["release"]`. `endMark(id)` makes a span of it, once the work is over.

## Data sources and queries

```suraes
let prom = g.saveSource(DataSource(uid: "prom", name: "Prometheus", type: "prometheus", url: "http://prometheus:9090"))?
if let wrong = g.trouble("prom")? { print(wrong) }

@derive(Json)
struct Sale { time: Int, country: String, amount: Double }

let sales: [Sale] = g.query(Query(text: "select time, country, amount from sales", isTable: true), source: .postgres("db"), from: "now-7d")?
```

What you leave out of a `DataSource` stays, also its passwords. `frames` gives lines one by one, with their labels.

## Everything else

`call` and `read` take any path of [Grafana's API](https://grafana.com/docs/grafana/latest/developers/http_api/).

## Good to know

- `save` keeps two notes on a dashboard: a hash, and the number of its last change.
- Folders, rules and contacts have no such notes: saving them brings them to what you say, also if somebody changed them by hand.
- What may be done twice is sent again when an answer is lost, for up to `patience` seconds (30). `call`, `query` and `frames` are never sent twice.
- Numbers in the answers are 64-bit floats, so whole numbers beyond 2^53 are rounded.
- An id is made of letters, digits, `-` and `_`.

## How it was checked

**With the real Grafana**, 13.4.1 on ARM and x86-64, and 12.4.18: dashboards changed by hand in the old and in the new API, and moved to another folder; an alert that fired, with its signed webhook; queries against its source for tests. `sh tests/server.sh` does it again.

The example ran with a real Prometheus, and its dashboard was looked at in a browser.

A server of our own loses every second answer.

**Not tried:** Grafana Cloud, mail and Slack, and queries to Loki and to SQL databases.

## Trademarks

This is an independent client for [Grafana](https://grafana.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Grafana Labs or its affiliates. Grafana is a trademark of Grafana Labs.
