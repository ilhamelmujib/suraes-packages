#!/usr/bin/env python3
"""Runs each client several times and prints the median of each workload.

    python3 compare.py ROUNDS name=command [name=command …] [-- workload …]

Each client is a program that runs every workload once and prints `name ms checksum`
lines (and `# …` lines that say which SQLite it uses). The checksums of a workload must
agree between clients, or the comparison is refused.
"""
import shlex
import statistics
import subprocess
import sys


def main():
    rounds = int(sys.argv[1])
    args = sys.argv[2:]
    only = []
    if "--" in args:
        i = args.index("--")
        only = args[i + 1:]
        args = args[:i]
    clients = [a.split("=", 1) for a in args]
    times = {}
    sums = {}
    notes = {}
    for r in range(rounds):
        for name, cmd in clients:
            out = subprocess.run(shlex.split(cmd), capture_output=True, text=True)
            if out.returncode != 0:
                print(f"{name}: failed\n{out.stdout}\n{out.stderr}", file=sys.stderr)
                sys.exit(1)
            for line in out.stdout.splitlines():
                if line.startswith("#"):
                    notes[name] = line[1:].strip()
                    continue
                w, ms, check = (line.split() + ["", ""])[:3]
                if only and w not in only:
                    continue
                times.setdefault((name, w), []).append(float(ms))
                sums.setdefault(w, {}).setdefault(name, set()).add(check)
    bad = False
    for w, per in sums.items():
        values = {tuple(sorted(v)) for v in per.values()}
        if len(values) > 1:
            print(f"checksums of {w} differ: {per}", file=sys.stderr)
            bad = True
    if bad:
        sys.exit(1)
    workloads = []
    for (n, w) in times:
        if w not in workloads:
            workloads.append(w)
    print("| workload | " + " | ".join(n for n, _ in clients) + " |")
    print("|---|" + "---|" * len(clients))
    for w in workloads:
        cells = []
        best = min(statistics.median(times[(n, w)]) for n, _ in clients if (n, w) in times)
        for n, _ in clients:
            if (n, w) in times:
                m = statistics.median(times[(n, w)])
                cells.append(f"**{m:.1f}**" if m == best else f"{m:.1f}")
            else:
                cells.append("—")
        print(f"| {w} | " + " | ".join(cells) + " |")
    print()
    for n, _ in clients:
        print(f"- {n}: {notes.get(n, '')}")


main()
