#!/usr/bin/env python3
"""Prints the medians of one or more results.json files (as run.py writes them) as tables.

    python3 report.py results-net.json results-local.json
"""
import json
import statistics
import sys

ORDER = ["suraes", "suraes (no verify)", "python", "python (xet, high-perf)", "python (no xet)", "rust sync", "rust tokio"]


def med(runs, key):
    return statistics.median([r[key] for r in runs if key in r])


def main():
    merged = {}
    for f in sys.argv[1:]:
        for wl, per in json.load(open(f)).items():
            for n, runs in per.items():
                merged.setdefault(wl, {}).setdefault(n, []).extend(runs)
    for wl, per in merged.items():
        print("\n### " + wl)
        keys = [k for k in ("wall", "cpu", "rss", "lookup_ms", "mbps") if k in next(iter(per.values()))[0]]
        print("| client | " + " | ".join(keys) + " | n |")
        print("|---|" + "---:|" * (len(keys) + 1))
        for n in sorted(per, key=lambda x: ORDER.index(x) if x in ORDER else 99):
            runs = per[n]
            cells = []
            for k in keys:
                v = med(runs, k)
                cells.append("%.3f" % v if k in ("wall", "cpu", "lookup_ms") else "%.1f" % v)
            print("| %s | %s | %d |" % (n, " | ".join(cells), len(runs)))


main()
