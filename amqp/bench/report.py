#!/usr/bin/env python3
"""Turns results.json into a markdown table per workload (printed, and saved as RESULTS.md
next to the JSON). Usage: report.py [results.json]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LABEL = {"suraes": "suraes", "go": "amqp091-go", "amqprs": "amqprs", "lapin": "lapin",
         "pika": "pika", "node": "amqplib"}


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "results.json")
    d = json.load(open(src))
    clients = d["clients"]
    keys = []
    for c in clients.values():
        for k in c:
            if k not in keys:
                keys.append(k)
    out = ["Median of %d rounds, scale %g. CPU = user+sys of the whole process per message; "
           "RSS = peak resident set." % (d["rounds"], d["scale"]), ""]
    for k in keys:
        out.append("### " + k)
        out.append("")
        if k == "startup":
            out.append("| client | connect+channel+declare+close (ms) | RSS (MB) |")
            out.append("|---|---:|---:|")
        else:
            out.append("| client | msgs/s | p50 (µs) | p99 (µs) | CPU µs/msg | RSS (MB) |")
            out.append("|---|---:|---:|---:|---:|---:|")
        for n, c in clients.items():
            r = c.get(k)
            if r is None:
                continue
            if "error" in r:
                cells = ["error"] * (2 if k == "startup" else 5)
            elif k == "startup":
                cells = ["%.1f" % (r["secs"] * 1000), "%.1f" % r["rss_mb"]]
            else:
                lat = k.startswith("rpc")
                cells = ["%.0f" % r["rate"], "%.0f" % r["p50_us"] if lat else "–",
                         "%.0f" % r["p99_us"] if lat else "–", "%.2f" % r["cpu_us_per_msg"], "%.1f" % r["rss_mb"]]
            out.append("| %s | %s |" % (LABEL.get(n, n), " | ".join(cells)))
        out.append("")
    text = "\n".join(out)
    print(text)
    open(os.path.splitext(src)[0] + ".md", "w").write(text + "\n")


if __name__ == "__main__":
    main()
