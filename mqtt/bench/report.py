#!/usr/bin/env python3
"""Turns results.json into the markdown tables of README.md and RESULTS.md.

    python3 report.py [results.json]            print the tables
    python3 report.py results.json --readme     put them between the bench markers of ../README.md
"""
import json, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
res = json.load(open(args[0] if args else os.path.join(HERE, "results.json")))
order = ["suraes", "rumqttc", "paho.mqtt.golang", "paho.golang", "mqtt.js", "paho-mqtt"]
clients = [c for c in order if any(c in v for v in res.values())]


def med(runs, key):
    return statistics.median(r[key] for r in runs)


def rate(runs):
    return statistics.median(r["n"] / r["secs"] for r in runs)


def fmt(x):
    return f"{x:,.0f}"


def table(title, rows, cols, cell, best="max", note=""):
    """rows: workload names; cell(w, c) -> number or None."""
    out = [f"#### {title}\n"]
    out.append("| Workload | " + " | ".join(cols) + " |")
    out.append("|---|" + "---:|" * len(cols))
    for w in rows:
        vals = {c: cell(w, c) for c in cols}
        have = {c: v for c, v in vals.items() if v is not None}
        if not have:
            continue
        pick = max if best == "max" else min
        top = pick(have.values())
        cells = []
        for c in cols:
            v = vals[c]
            if v is None:
                cells.append("")
            else:
                s = cell.fmt(v) if hasattr(cell, "fmt") else fmt(v)
                cells.append(f"**{s}**" if v == top else s)
        out.append(f"| {w} | " + " | ".join(cells) + " |")
    out.append("")
    return out


def get(w, c, f):
    if w in res and c in res[w]:
        return f(res[w][c])
    return None


out = []
tp = [w for w in ["pub-q0-small", "pub-q0-1k", "pub-q1-small", "pub-q1-1k", "pub-q2-small", "pub-q2-1k",
                  "pubsub-q0-small", "pubsub-q0-1k", "pubsub-q1-small", "pubsub-q1-1k"] if w in res]
out += table("Throughput (messages per second, higher is better; median of the rounds)", tp, clients,
             lambda w, c: get(w, c, rate))

out.append("#### Round trip: publish, and wait for the message to come back (microseconds, lower is better)\n")
out.append("| Client | QoS | p50 | p99 | mean |")
out.append("|---|---|---:|---:|---:|")
for q in ["rtt-q0", "rtt-q1"]:
    if q not in res:
        continue
    have = {c: res[q][c] for c in clients if c in res[q]}
    best50 = min(med(r, "p50_us") for r in have.values())
    best99 = min(med(r, "p99_us") for r in have.values())
    bestm = min(med(r, "mean_us") for r in have.values())
    for c, r in have.items():
        p50, p99, mean = med(r, "p50_us"), med(r, "p99_us"), med(r, "mean_us")
        b = lambda v, t: f"**{v:.1f}**" if v == t else f"{v:.1f}"
        out.append(f"| {c} | {q[-1]} | {b(p50, best50)} | {b(p99, best99)} | {b(mean, bestm)} |")
out.append("")

cpu = lambda runs: statistics.median(r["cpu"] / r["n"] * 1e6 for r in runs)
cpu.fmt = lambda v: f"{v:.2f}"
cw = lambda w, c: get(w, c, cpu)
cw.fmt = cpu.fmt
out += table("CPU per message (microseconds of user + system time per message, lower is better)",
             [w for w in tp + ["rtt-q0", "rtt-q1"] if w in res], clients, cw, best="min")

mem = lambda w, c: get(w, c, lambda r: med(r, "rss_mb"))
mem.fmt = lambda v: f"{v:.1f}"
out += table("Peak memory (MB, lower is better)", [w for w in ["pub-q0-small", "pub-q1-1k", "pubsub-q0-1k", "rtt-q0", "conns"] if w in res],
             clients, mem, best="min")

if "startup" in res or "conns" in res:
    out.append("#### Startup and many connections (lower is better)\n")
    out.append("| | " + " | ".join(clients) + " |")
    out.append("|---|" + "---:|" * len(clients))
    rows = []
    if "startup" in res:
        rows.append(("connect + first QoS 1 publish acknowledged (ms)", lambda c: get("startup", c, lambda r: med(r, "secs") * 1000), "{:.2f}"))
        rows.append(("whole process, start to exit (ms)", lambda c: get("startup", c, lambda r: med(r, "wall") * 1000), "{:.0f}"))
    if "conns" in res:
        rows.append(("1,000 connections: time to connect them all (ms)", lambda c: get("conns", c, lambda r: med(r, "secs") * 1000), "{:.0f}"))
        rows.append(("1,000 connections: peak memory (MB)", lambda c: get("conns", c, lambda r: med(r, "rss_mb")), "{:.0f}"))
        rows.append(("1,000 connections: CPU time (s)", lambda c: get("conns", c, lambda r: med(r, "cpu")), "{:.2f}"))
    for name, f, p in rows:
        vals = {c: f(c) for c in clients}
        have = [v for v in vals.values() if v is not None]
        top = min(have)
        cells = ["" if vals[c] is None else (f"**{p.format(vals[c])}**" if vals[c] == top else p.format(vals[c])) for c in clients]
        out.append(f"| {name} | " + " | ".join(cells) + " |")
    out.append("")

text = "\n".join(out)
if "--readme" in sys.argv:
    p = os.path.join(HERE, "..", "README.md")
    s = open(p).read()
    a, b = s.index("<!-- bench:start -->"), s.index("<!-- bench:end -->")
    open(p, "w").write(s[:a] + "<!-- bench:start -->\n" + text + "\n" + s[b:])
else:
    print(text)
