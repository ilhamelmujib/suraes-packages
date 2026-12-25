#!/usr/bin/env python3
"""Runs the workloads of bench/README.md with each implementation.

    python3 run.py [--runs 3]

gen.py must have written data/ first. Each program times every workload itself (the best
of the runs that fit in a second, at least three) in one thread; this script runs each
program `--runs` times, keeps the best time of each workload, and writes results.json and
RESULTS.md.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
CLIENTS = {
    "suraes zstd": [os.path.join(HERE, "suraes", "build", "zstdbench"), DATA],
    "libzstd 1.6.0 (C, through Rust's zstd crate)": [os.path.join(HERE, "rust", "target", "release", "zstdbench"), "zstd", DATA],
    "klauspost/compress 1.21.0 (Go)": [os.path.join(HERE, "go", "gobench"), DATA],
    "ruzstd 0.8.3 (Rust)": [os.path.join(HERE, "rust", "target", "release", "zstdbench"), "ruzstd", DATA],
}
FILES = ["log.txt", "rows.json", "code.txt", "nums.bin"]
HEADS = {
    "c1": "Compress, level 1 (MB/s, and how many times smaller)",
    "c3": "Compress, level 3 (MB/s, and how many times smaller)",
    "d": "Decompress the frame of `zstd -3` (MB/s)",
}


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"{cmd}: {p.stderr[-600:]}")
    rows = {}
    for line in p.stdout.splitlines():
        w, name, a, b, secs, check = line.split("\t")
        rows[(w, name)] = {"in": int(a), "out": int(b), "secs": float(secs), "check": int(check)}
    return rows


def main():
    runs = int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 3
    results = {}
    for client, cmd in CLIENTS.items():
        best = {}
        for _ in range(runs):
            for key, row in run(cmd).items():
                if key not in best or row["secs"] < best[key]["secs"]:
                    best[key] = row
        results[client] = {f"{w} {name}": row for (w, name), row in best.items()}
        print(client, "done", flush=True)
    # every decoder gave the same bytes
    for name in FILES:
        checks = {r[f"d {name}"]["check"] for r in results.values()}
        assert len(checks) == 1, f"decoders disagree on {name}"
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(results, f, indent=1)
    out = ["# Results", "", "Written by `run.py`; one thread, the best time of each workload.", ""]
    for w, head in HEADS.items():
        out += [f"## {head}", "", "| | " + " | ".join(FILES) + " |", "|---|" + "---:|" * len(FILES)]
        for client, rows in results.items():
            cells = []
            for name in FILES:
                r = rows.get(f"{w} {name}")
                if r is None:
                    cells.append("")
                elif w == "d":
                    cells.append(f"{r['out'] / r['secs'] / 1e6:,.0f}")
                else:
                    cells.append(f"{r['in'] / r['secs'] / 1e6:,.0f} ({r['in'] / r['out']:.2f}×)")
            out.append(f"| {client} | " + " | ".join(cells) + " |")
        out.append("")
    out += ["## 20,000 JSON messages of about 190 bytes, a frame each", "",
            "| | compress, level 1 (messages/s) | level 3 | bytes of all frames (level 3) | decompress (messages/s) |", "|---|---:|---:|---:|---:|"]
    for client, rows in results.items():
        def rate(key):
            r = rows.get(key)
            return f"{r['check'] / r['secs']:,.0f}" if r else ""
        size = rows.get("mc3 msgs.json") or rows.get("mc1 msgs.json")
        out.append(f"| {client} | {rate('mc1 msgs.json')} | {rate('mc3 msgs.json')} | {size['out']:,} | {rate('md msgs.json')} |")
    out.append("")
    with open(os.path.join(HERE, "RESULTS.md"), "w") as f:
        f.write("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()
