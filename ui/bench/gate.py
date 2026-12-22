#!/usr/bin/env python3
"""Compares a benchmark run with the baseline and fails over the limits of benchmarks.md.

    gate.py <baseline> <current> [--update] [--note TEXT] [--changelog PATH]

`<baseline>` and `<current>` are lines of `name value` (milliseconds) or `name bytes`.

Refused (exit 1):
- a value 15% slower than the baseline (spot the same machine, so this is noise-free);
- a value over its Alpha limit in benchmarks.md#targets;
- library growth over 3% without the `--note` text in ui/CHANGELOG.md.
A refused run never changes the baseline; `--update` writes it when everything passes.
"""
import sys

# Alpha limits from docs/multiplatform/benchmarks.md#targets (reference machine).
LIMITS_MS = {
    "frames_list_scroll": 1.0,   # scroll frame, p99 measured as the median of the runs' p99
    "frames_rotate": 1.0,
    "reload_ms": 2000.0,
}
SLOWER = 1.15
SIZE_NAME = "todo_android_lib"
SIZE_GROWTH = 1.03


def read(path):
    values = {}
    for line in open(path):
        p = line.split()
        if len(p) >= 2:
            values[p[0]] = float(p[1])
    return values


def main():
    args = sys.argv[1:]
    update = "--update" in args
    note = ""
    changelog = ""
    if "--note" in args:
        note = args[args.index("--note") + 1]
    if "--changelog" in args:
        changelog = args[args.index("--changelog") + 1]
    positional = [a for a in args if not a.startswith("--") and a not in (note, changelog)]
    baseline, current = read(positional[0]), read(positional[1])

    failures = []
    for name, value in sorted(current.items()):
        base = baseline.get(name)
        if base:
            if value > base * SLOWER:
                pct = (value / base - 1) * 100
                failures.append(f"{name}: {value:.3f} vs baseline {base:.3f} ({pct:+.0f}% slower, limit 15%)")
            elif name.startswith("todo_") and name.endswith("_lib") and value > base * SIZE_GROWTH:
                pct = (value / base - 1) * 100
                if note and changelog and note in open(changelog).read():
                    print(f"note: {name} grew {pct:.1f}% and CHANGELOG.md says: {note}")
                else:
                    failures.append(f"{name}: {value:.0f} vs baseline {base:.0f} ({pct:+.1f}% larger, limit 3%) needs a line in ui/CHANGELOG.md")
        if name in LIMITS_MS and value > LIMITS_MS[name]:
            failures.append(f"{name}: {value:.3f} over the Alpha limit {LIMITS_MS[name]:.3f} ms")

    if update:
        with open(positional[0], "w") as f:
            for name in sorted(current):
                f.write(f"{name} {current[name]}\n")
        print(f"wrote {positional[0]} (what it is now; refusals below stay refusals)")

    if failures:
        print("REFUSED:")
        for f in failures:
            print("  " + f)
        return 1

    for name in sorted(current):
        base = baseline.get(name)
        if base:
            print(f"ok {name}: {current[name]:.3f} vs {base:.3f} ({(current[name] / base - 1) * 100:+.1f}%)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
