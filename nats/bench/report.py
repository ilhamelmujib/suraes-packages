#!/usr/bin/env python3
"""Turns results.json into the markdown tables of README.md and RESULTS.md."""
import json, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results.json")))
order = ["suraes", "nats.go", "async-nats", "nats-py"]
clients = [c for c in order if any(c in v for v in res.values())]


def med(runs, key):
    return statistics.median(r[key] for r in runs)


def rate(runs):
    return statistics.median(r["n"] / r["secs"] for r in runs)


def fmt(x):
    return f"{x:,.0f}"


out = []
out.append("### Throughput (messages per second, higher is better; median of the rounds)\n")
out.append("| Workload | " + " | ".join(clients) + " |")
out.append("|---|" + "---:|" * len(clients))
for w in ["pub-small", "pub-1k", "pubsub-small", "pubsub-1k"]:
    if w in res:
        cells = [fmt(rate(res[w][c])) if c in res[w] else "" for c in clients]
        best = max((rate(res[w][c]), c) for c in clients if c in res[w])[1]
        cells = [f"**{x}**" if c == best else x for x, c in zip(cells, clients)]
        out.append(f"| {w} | " + " | ".join(cells) + " |")
out.append("")
if "reqrep" in res:
    out.append("### Request/reply, one at a time (microseconds, lower is better)\n")
    out.append("| Client | p50 | p99 | mean | requests/s |")
    out.append("|---|---:|---:|---:|---:|")
    for c in clients:
        if c in res["reqrep"]:
            r = res["reqrep"][c]
            out.append(f"| {c} | {med(r, 'p50_us'):.1f} | {med(r, 'p99_us'):.1f} | {med(r, 'mean_us'):.1f} | {fmt(rate(r))} |")
    out.append("")
out.append("### CPU per message (microseconds of user + system time per message, lower is better)\n")
out.append("| Workload | " + " | ".join(clients) + " |")
out.append("|---|" + "---:|" * len(clients))
for w in ["pub-small", "pub-1k", "pubsub-small", "pubsub-1k", "reqrep"]:
    if w in res:
        cells = []
        for c in clients:
            if c in res[w]:
                r = res[w][c]
                cells.append(f"{statistics.median(x['cpu'] / x['n'] for x in r) * 1e6:.2f}")
            else:
                cells.append("")
        out.append(f"| {w} | " + " | ".join(cells) + " |")
out.append("")
out.append("### Peak memory (MB, lower is better) and startup\n")
out.append("| | " + " | ".join(clients) + " |")
out.append("|---|" + "---:|" * len(clients))
for w in ["pub-small", "pubsub-1k"]:
    if w in res:
        out.append(f"| memory, {w} | " + " | ".join(f"{med(res[w][c], 'rss_mb'):.1f}" if c in res[w] else "" for c in clients) + " |")
if "startup" in res:
    out.append("| connect + first round trip (ms) | " + " | ".join(f"{med(res['startup'][c], 'secs') * 1000:.1f}" if c in res["startup"] else "" for c in clients) + " |")
    out.append("| whole process, connect to exit (ms) | " + " | ".join(f"{med(res['startup'][c], 'wall') * 1000:.0f}" if c in res["startup"] else "" for c in clients) + " |")
print("\n".join(out))
