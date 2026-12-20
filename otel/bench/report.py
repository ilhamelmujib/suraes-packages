#!/usr/bin/env python3
"""Turns results.json into the markdown tables of README.md."""
import json, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results.json")))
order = ["suraes", "otel-go", "otel-rust"]
clients = [c for c in order if any(c in v for v in res.values())]
labels = {"span-off": "span, sampling off", "span-on": "span, sampling on (default batch queue)", "span-on-par": "span, on, 8 threads",
          "export-batch": "export, spans/s (OTLP over HTTP)", "counter-add": "counter add, no attributes",
          "counter-add-attrs": "counter add, 3 attributes", "counter-par": "counter add, 3 attributes, 8 threads",
          "histogram-record": "histogram record, 2 attributes"}


def med(runs, f):
    return statistics.median(f(r) for r in runs)


out = ["| Workload (ns per operation, lower is better) | " + " | ".join(clients) + " |", "|---|" + "---:|" * len(clients)]
for w in ["span-off", "span-on", "span-on-par", "counter-add", "counter-add-attrs", "counter-par", "histogram-record"]:
    if w in res:
        vals = {c: med(res[w][c], lambda r: r["secs"] / r["n"] * 1e9) for c in clients if c in res[w]}
        best = min(vals.values())
        cells = []
        for c in clients:
            if c in vals:
                s = f"{vals[c]:,.1f}"
                cells.append(f"**{s}**" if vals[c] == best else s)
            else:
                cells.append("")
        out.append(f"| {labels[w]} | " + " | ".join(cells) + " |")
out.append("")
if "export-batch" in res:
    out.append("| Export (200,000 spans, 512 per request) | " + " | ".join(clients) + " |")
    out.append("|---|" + "---:|" * len(clients))
    rows = [("spans per second (higher is better)", lambda r: r["n"] / r["secs"], "{:,.0f}"),
            ("bytes sent per span", lambda r: r["sink_bytes"] / r["n"], "{:,.1f}"),
            ("requests", lambda r: r["sink_requests"], "{:,.0f}"),
            ("peak memory, MB (lower is better)", lambda r: r["rss_mb"], "{:,.0f}"),
            ("CPU seconds, user + system (lower is better)", lambda r: r["cpu"], "{:,.2f}")]
    for name, f, fmt in rows:
        out.append(f"| {name} | " + " | ".join(fmt.format(med(res["export-batch"][c], f)) if c in res["export-batch"] else "" for c in clients) + " |")
    out.append("")
out.append("| Dropped by the 2048-span queue (of 1,000,000) | " + " | ".join(clients) + " |")
out.append("|---|" + "---:|" * len(clients))
for w in ["span-on", "span-on-par"]:
    if w in res:
        out.append(f"| {labels[w]} | " + " | ".join(f"{med(res[w][c], lambda r: r.get('dropped', 0)):,.0f}" if c in res[w] else "" for c in clients) + " |")
out.append("")
out.append("| Peak memory, MB | " + " | ".join(clients) + " |")
out.append("|---|" + "---:|" * len(clients))
for w in ["span-off", "span-on", "counter-add-attrs", "histogram-record"]:
    if w in res:
        out.append(f"| {labels[w]} | " + " | ".join(f"{med(res[w][c], lambda r: r['rss_mb']):,.1f}" if c in res[w] else "" for c in clients) + " |")
print("\n".join(out))
