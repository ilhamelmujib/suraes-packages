#!/usr/bin/env python3
"""Turns results.txt (client workload ms cpu_ms rss_kb wall_ms, per run) into the tables of RESULTS.md."""
import sys, statistics
from collections import defaultdict

rows = defaultdict(list)
for line in open(sys.argv[1] if len(sys.argv) > 1 else "results.txt"):
    p = line.split()
    if len(p) != 6:
        continue
    rows[(p[0], p[1])].append([float(x) for x in p[2:]])

clients = ["suraes", "gomail", "netsmtp", "lettre-sync", "lettre-tokio", "nodemailer", "smtplib"]
names = {"suraes": "suraes", "gomail": "go-mail", "netsmtp": "net/smtp", "lettre-sync": "lettre (sync)",
         "lettre-tokio": "lettre (tokio)", "nodemailer": "nodemailer", "smtplib": "smtplib"}
ROUNDS = 3  # the rounds inside each process (best of)

def med(c, w, i):
    v = rows.get((c, w))
    if not v or v[0][0] <= 0 and i == 0:
        return float("nan")
    return statistics.median(r[i] for r in v)

def isnan(x):
    return x != x

counts = {"seq_small_5000": 5000, "seq_rich_2000": 2000, "pool_small_c16_20000": 20000,
          "build_small_100k": 100000, "build_rich_20k": 20000}

def table(title, header, rowsf, better_low):
    print(title)
    print()
    print("| %s | %s |" % (header, " | ".join(names[c] for c in clients)))
    print("|---|%s|" % "|".join("---:" for _ in clients))
    for label, vals, fmt in rowsf:
        good = [v for v in vals if not isnan(v)]
        target = (min if better_low else max)(good) if good else None
        cells = []
        for v in vals:
            if isnan(v):
                cells.append("—")
            else:
                s = fmt % v
                cells.append("**%s**" % s if v == target else s)
        print("| %s | %s |" % (label, " | ".join(cells)))
    print()

# throughput
tp = []
for w, n in counts.items():
    tp.append((w, [n / med(c, w, 0) * 1000.0 for c in clients], "%.0f"))
table("#### Messages per second (higher is better; median of the runs, each the best of %d rounds)" % ROUNDS,
      "workload", tp, False)

# times
tm = [("large_10mb (ms)", [med(c, "large_10mb", 0) for c in clients], "%.1f"),
      ("startup, first message sent, in the program (ms)", [med(c, "startup", 0) for c in clients], "%.2f"),
      ("startup, the whole process (ms)", [med(c, "startup", 3) for c in clients], "%.0f")]
table("#### Times (milliseconds, lower is better)", "workload", tm, True)

# cpu per message: process CPU minus that of the startup process, per message and round
cp = []
for w, n in counts.items():
    vals = []
    for c in clients:
        cpu = med(c, w, 1)
        base = med(c, "startup", 1)
        if isnan(cpu) or isnan(base) or isnan(med(c, w, 0)):
            vals.append(float("nan"))
        else:
            vals.append(max(cpu - base, 0) * 1000.0 / (n * ROUNDS))
    cp.append((w, vals, "%.1f"))
vals = []
for c in clients:
    cpu, base = med(c, "large_10mb", 1), med(c, "startup", 1)
    vals.append(float("nan") if isnan(cpu) or isnan(base) or isnan(med(c, "large_10mb", 0)) else max(cpu - base, 0) / ROUNDS)
cp.append(("large_10mb (ms of CPU per message)", vals, "%.1f"))
table("#### CPU per message (microseconds of user + system time, startup subtracted; lower is better)", "workload", cp, True)

# memory
mem = []
for w in ["seq_small_5000", "pool_small_c16_20000", "large_10mb", "build_rich_20k"]:
    mem.append((w, [med(c, w, 2) / 1024.0 if not isnan(med(c, w, 0)) else float("nan") for c in clients], "%.0f"))
table("#### Peak memory (MB, lower is better)", "workload", mem, True)

# suraes against the best other, per workload
print("#### suraes against the best of the others")
print()
print("| workload | suraes | best other | ratio |")
print("|---|---:|---|---:|")
for w in list(counts) + ["large_10mb", "startup"]:
    mine = med("suraes", w, 0)
    others = [(med(c, w, 0), c) for c in clients[1:] if not isnan(med(c, w, 0))]
    if isnan(mine) or not others:
        continue
    if w in counts:
        val = counts[w] / mine * 1000.0
        bo = max(counts[w] / v * 1000.0 for v, c in others)
        who = [names[c] for v, c in others if abs(counts[w] / v * 1000.0 - bo) < 1e-9][0]
        ratio = val / bo
        print("| %s | %.0f msg/s | %s %.0f msg/s | %.2f× %s |" % (w, val, who, bo, ratio, "faster" if ratio >= 1 else "SLOWER"))
    else:
        bv, who = min(others)
        ratio = bv / mine
        print("| %s | %.2f ms | %s %.2f ms | %.2f× %s |" % (w, mine, names[who], bv, ratio, "faster" if ratio >= 1 else "SLOWER"))
