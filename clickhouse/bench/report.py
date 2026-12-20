#!/usr/bin/env python3
"""Turns results.json into the markdown tables of README.md (medians of the rounds)."""
import json, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results.json")))
order = ["suraes", "ch-go", "rust"]
clients = [c for c in order if any(c in v for v in res.values())]
labels = {
    "ping": "ping round trips (20,000)",
    "select1": "`SELECT 1` round trips (10,000)",
    "par-select1": "`SELECT 1`, 16 tasks on a pool of 16 (16,000)",
    "scan-u64": "scan 10M `UInt64`",
    "scan-u64-lz4": "scan 10M `UInt64`, LZ4",
    "scan-mixed": "scan 1M rows of 5 mixed columns",
    "scan-mixed-lz4": "scan 1M mixed rows, LZ4",
    "insert-u64": "insert 10M `UInt64` (10 blocks)",
    "insert-u64-lz4": "insert 10M `UInt64`, LZ4",
    "insert-mixed": "insert 1M mixed rows (10 blocks)",
    "insert-mixed-lz4": "insert 1M mixed rows, LZ4",
}


def med(runs, f):
    return statistics.median(f(r) for r in runs)


def table(title, f, fmt, lower=True):
    names = {"rust": "klickhouse"}
    out = [f"| {title} | " + " | ".join(names.get(c, c) for c in clients) + " |", "|---|" + "---:|" * len(clients)]
    for w, label in labels.items():
        if w not in res:
            continue
        vals = {c: med(res[w][c], f) for c in clients if c in res[w]}
        best = min(vals.values()) if lower else max(vals.values())
        cells = []
        for c in clients:
            if c in vals:
                s = fmt.format(vals[c])
                cells.append(f"**{s}**" if vals[c] == best else s)
            else:
                cells.append("")
        out.append(f"| {label} | " + " | ".join(cells) + " |")
    return "\n".join(out)


print(table("Workload (seconds, lower is better)", lambda r: r["secs"], "{:,.3f}"))
print()
print(table("Peak memory, MB (lower is better)", lambda r: r["rss_mb"], "{:,.1f}"))
print()
print(table("CPU seconds, user + system (lower is better)", lambda r: r["cpu"], "{:,.2f}"))
