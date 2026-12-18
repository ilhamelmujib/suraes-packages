#!/usr/bin/env python3
"""results.json -> markdown tables."""
import json, sys
r = json.load(open(sys.argv[1]))
names = list(r["servers"])
wls = list(r["workloads"])
m = r["machine"]
print("Machine: %s, %d cores, macOS %s; %s" % (m["cpu"], m["cores"], m["os"], r["versions"]["wrk"]))
print("wrk -t%d, %ds warm-up (discarded), %d x %ds rounds taking turns, median by req/s\n" % (r["wrk_threads"], r["warmup"], r["rounds"], r["duration"]))
def table(title, key, fmt):
    print("### %s\n" % title)
    print("| server | " + " | ".join(wls) + " |")
    print("|---|" + "---:|" * len(wls))
    for n in names:
        row = []
        for w in wls:
            e = r["workloads"][w].get(n)
            row.append(fmt(e["median"][key]) if e else "-")
        print("| %s | %s |" % (n, " | ".join(row)))
    print()
table("Requests/s (median)", "rps", lambda v: "{:,.0f}".format(v))
table("Latency avg (ms)", "lat_avg_ms", lambda v: "%.2f" % v)
table("Latency p99 (ms)", "lat_p99_ms", lambda v: "%.2f" % v)
if all("cpu_us_per_req" in r["workloads"][w][n]["median"] for w in wls for n in names):
    table("Server CPU per request (microseconds, user+system, all threads; lower is better)", "cpu_us_per_req", lambda v: "%.1f" % v)
print("### Rounds (req/s, each of the timed rounds)\n")
print("| server | " + " | ".join(wls) + " |")
print("|---|" + "---|" * len(wls))
for n in names:
    print("| %s | %s |" % (n, " | ".join(" / ".join("{:,.0f}".format(x["rps"]/1000) + "k" for x in r["workloads"][w][n]["runs"]) if n in r["workloads"][w] else "-" for w in wls)))
print()
print("### Memory, start-up, size\n")
print("| server | idle RSS (MB) | peak RSS, 512 conns (MB) | start to first answer (ms) | binary (MB) |")
print("|---|---:|---:|---:|---:|")
for n in names:
    s = r["servers"][n]
    if "idle_rss_kb" not in s: continue
    print("| %s | %.1f | %.1f | %.1f | %s |" % (n, s["idle_rss_kb"]/1024, s["peak_rss_kb"]/1024, s["startup_ms"],
          "%.2f" % (s["binary_bytes"]/1048576) if s["binary_bytes"] else "n/a (interpreter)"))
print()
print("### Rank of suraes per workload (1 = fastest req/s)\n")
for w in wls:
    order = sorted(names, key=lambda n: -r["workloads"][w][n]["median"]["rps"])
    print("- %s: suraes #%d of %d; best %s" % (w, order.index("suraes") + 1, len(order), order[0]))
print()
print("### Load average (1 min) before each round set\n")
for w in wls:
    print("- %s: %s" % (w, ", ".join("%.2f" % x["load_before"][0] for x in r["load"][w])))
