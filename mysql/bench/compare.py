#!/usr/bin/env python3
"""Runs the benchmark programs in turns and prints the median of their best-of-5 times.

    python3 compare.py ROUNDS NAME=COMMAND... [-- WORKLOAD...]

Each COMMAND (run through the shell, with the environment of this script) prints one
line per workload, "name milliseconds"; `ONLY=<workload>` limits it to one workload.
Every round runs each program once per workload, taking turns, so that slow moments of
the machine hit them all; the table has the median over the rounds.
"""
import os, statistics, subprocess, sys

args = sys.argv[1:]
rounds = int(args.pop(0))
only = []
if "--" in args:
    i = args.index("--")
    only = args[i + 1:]
    args = args[:i]
progs = [a.split("=", 1) for a in args]
times = {}
for r in range(rounds):
    for name, cmd in progs:
        env = dict(os.environ)
        out = subprocess.run(cmd, shell=True, env=env, capture_output=True, text=True)
        if out.returncode != 0:
            print(f"{name}: failed: {out.stderr.strip()[:300]}", file=sys.stderr)
            continue
        for line in out.stdout.splitlines():
            w, _, ms = line.partition(" ")
            if only and w not in only:
                continue
            times.setdefault((w, name), []).append(float(ms))
works = []
for (w, _) in times:
    if w not in works:
        works.append(w)
print("| workload | " + " | ".join(n for n, _ in progs) + " |")
print("|---|" + "---|" * len(progs))
for w in works:
    cells = []
    meds = {n: statistics.median(times[(w, n)]) for n, _ in progs if (w, n) in times}
    best = min(meds.values()) if meds else 0
    for n, _ in progs:
        if n in meds:
            m = meds[n]
            s = f"{m:.1f}" if m < 100 else f"{m:.0f}"
            cells.append(f"**{s}**" if m == best else s)
        else:
            cells.append("—")
    print(f"| {w} | " + " | ".join(cells) + " |")
