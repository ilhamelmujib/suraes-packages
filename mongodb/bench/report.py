#!/usr/bin/env python3
"""Turns results.txt (client workload ms cpu_ms rss_mb wall_ms, per round) into tables."""
import sys, statistics
from collections import defaultdict

rows = defaultdict(list)
for line in open(sys.argv[1] if len(sys.argv) > 1 else "results.txt"):
    p = line.split()
    if len(p) != 6:
        continue
    rows[(p[0], p[1])].append([float(x) for x in p[2:]])

def med(c, w, i):
    v = rows.get((c, w))
    return statistics.median(r[i] for r in v) if v else float("nan")

clients = ["suraes", "go", "rust"]
ops = {"insert_one_c1_2000": 2000, "insert_one_c32_6400": 6400, "insert_many_10k": 10000,
       "find_one_by_id_c1_3000": 3000, "find_10k_struct": 10000, "find_10k_flat": 10000, "find_10k_doc": 10000,
       "bson_encode_100k": 100000, "bson_decode_100k": 100000, "bson_decode_struct_100k": 100000}
print("| workload | suraes | Go | Rust | suraes vs best |")
print("|---|---:|---:|---:|---|")
for w in ["startup", "startup_noauth"] + list(ops):
    t = [med(c, w, 0) for c in clients]
    best_other = min(t[1], t[2])
    ratio = best_other / t[0] if t[0] else float("nan")
    cells = ["**%.1f**" % x if x == min(t) else "%.1f" % x for x in t]
    print("| %s | %s | %s | %s | %.2f× %s |" % (w, *cells, ratio, "faster" if ratio >= 1 else "SLOWER"))
print()
print("CPU per operation (microseconds of user+system time, setup subtracted) and peak memory (MB):")
print("| workload | suraes µs/op | Go µs/op | Rust µs/op |")
print("|---|---:|---:|---:|")
for w in ops:
    seed = w in ("find_one_by_id_c1_3000", "find_10k_struct", "find_10k_flat", "find_10k_doc")
    cells = []
    for c in clients:
        cpu = med(c, w, 1)
        if seed:
            cpu -= med(c, "seed", 1)
        # the workload runs best-of-5 inside the process: 5 times the operations
        cells.append("%.1f" % (max(cpu, 0) * 1000.0 / (ops[w] * 5)))
    print("| %s | %s |" % (w, " | ".join(cells)))
print()
print("| | suraes | Go | Rust |")
print("|---|---:|---:|---:|")
print("| peak memory, seeded 10k docs (MB) | %s |" % " | ".join("%.0f" % (med(c, "seed", 2) / 1024) for c in clients))
print("| peak memory, find 10k decoded (MB) | %s |" % " | ".join("%.0f" % (med(c, "find_10k_struct", 2) / 1024) for c in clients))
print("| startup, whole process wall (ms) | %s |" % " | ".join("%.0f" % med(c, "startup", 3) for c in clients))
