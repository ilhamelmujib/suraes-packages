#!/usr/bin/env python3
"""Turns results.json into the tables of RESULTS.md (medians)."""
import json, statistics, sys

data = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "results.json"))
order = ["suraes", "franz-go", "librdkafka"]


def med(runs, f):
    return statistics.median(f(r) for r in runs)


names = {
    "startup": "connect, one metadata call, close",
    "prod-small-a1": "produce 2,000,000 x 16 B, acks=1",
    "prod-small-all": "produce 2,000,000 x 16 B, acks=all, idempotent",
    "prod-1k-a1": "produce 300,000 x 1 KiB, acks=1",
    "prod-1k-all": "produce 300,000 x 1 KiB, acks=all, idempotent",
    "consume-small": "consume 2,000,000 x 16 B",
    "consume-1k": "consume 300,000 x 1 KiB",
}
for w, per in data.items():
    cs = [c for c in order if c in per]
    print(f"\n### {w}: {names.get(w, w)}\n")
    if w == "latency":
        print("| client | p50 (us) | p99 (us) | CPU s | RSS MB |\n|---|---:|---:|---:|---:|")
        for c in cs:
            r = per[c]
            print(f"| {c} | {med(r, lambda x: x['p50_us']):.0f} | {med(r, lambda x: x['p99_us']):.0f} | {med(r, lambda x: x['cpu']):.1f} | {med(r, lambda x: x['rss_mb']):.0f} |")
    elif w == "startup":
        print("| client | ms | RSS MB |\n|---|---:|---:|")
        for c in cs:
            r = per[c]
            print(f"| {c} | {med(r, lambda x: x['secs'] * 1000):.0f} | {med(r, lambda x: x['rss_mb']):.0f} |")
    else:
        print("| client | records/s | MB/s | CPU s per 1M records | RSS MB | rounds (records/s) |\n|---|---:|---:|---:|---:|---|")
        size = 16 if "small" in w else 1024
        for c in cs:
            r = per[c]
            rate = med(r, lambda x: x["n"] / x["secs"])
            cpu = med(r, lambda x: x["cpu"] / x["n"] * 1e6)
            rounds = ", ".join(f"{x['n'] / x['secs']:.0f}" for x in r)
            print(f"| {c} | {rate:.0f} | {rate * size / 1e6:.1f} | {cpu:.1f} | {med(r, lambda x: x['rss_mb']):.0f} | {rounds} |")
