#!/usr/bin/env python3
"""Runs the workloads of bench/README.md for each cache.

    python3 run.py [--runs 5] [client] [workload]

First the key files are written (gen.py: Zipf keys, the same for every client). Each
(client, workload) is then a process of its own, run under /usr/bin/time -l so that its
CPU time and peak memory are known. Timed runs hold the lock directory named in
BENCH_LOCK (default: none), so benchmarks of several programs do not disturb each other.
Writes results.json and RESULTS.md.
"""
import json, os, re, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
CLIENTS = {
    "suraes cache": [os.path.join(HERE, "suraes", "build", "cachebench")],
    "otter v2 (Go)": [os.path.join(HERE, "go", "gobench")],
    "quick_cache (Rust)": [os.path.join(HERE, "rust", "target", "release", "cachebench"), "quick"],
    "moka (Rust)": [os.path.join(HERE, "rust", "target", "release", "cachebench"), "moka"],
}
WORKLOADS = ["read1", "read8", "mixed8", "write1", "hits10k", "hits100k", "memory"]
HEADS = {
    "read1": "read, 1 task (M ops/s)",
    "read8": "read, 8 tasks (M ops/s)",
    "mixed8": "75% read, 25% write, 8 tasks (M ops/s)",
    "write1": "write with eviction, 1 task (M ops/s)",
    "hits10k": "replay with 10,000 entries: get, set on a miss (M ops/s)",
    "hits100k": "replay with 100,000 entries (M ops/s)",
    "memory": "insert 1,000,000 entries (M ops/s)",
}


def run_once(cmd, workload):
    t0 = time.perf_counter()
    p = subprocess.run(["/usr/bin/time", "-l"] + cmd + [workload, DATA], capture_output=True, text=True)
    wall = time.perf_counter() - t0
    if p.returncode != 0:
        raise RuntimeError(f"{cmd} {workload}: {p.stderr[-600:]}")
    line = [l for l in p.stdout.splitlines() if "\t" in l][-1].split("\t")
    m = re.search(r"([\d.]+)\s+real\s+([\d.]+)\s+user\s+([\d.]+)\s+sys", p.stderr)
    rss = int(re.search(r"(\d+)\s+maximum resident set size", p.stderr).group(1)) / 1048576
    return {"ops": int(line[1]), "secs": float(line[2]), "check": int(line[5]),
            "cpu": float(m.group(2)) + float(m.group(3)), "rss": rss, "wall": wall}


def main():
    runs = 5
    if "--runs" in sys.argv:
        runs = int(sys.argv[sys.argv.index("--runs") + 1])
    picks = [a for a in sys.argv[1:] if a in CLIENTS]
    works = [a for a in sys.argv[1:] if a in WORKLOADS]
    subprocess.run([sys.executable, os.path.join(HERE, "gen.py")], check=True)
    lock = os.environ.get("BENCH_LOCK")
    if lock:
        while True:
            try:
                os.mkdir(lock)
                break
            except FileExistsError:
                time.sleep(10)
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, lambda *a: sys.exit(1))
    try:
        out = {}
        for name, cmd in CLIENTS.items():
            if picks and name not in picks:
                continue
            out[name] = {}
            for w in WORKLOADS:
                if works and w not in works:
                    continue
                rs = [run_once(cmd, w) for _ in range(runs)]
                best = min(rs, key=lambda r: r["secs"])
                best["cpu"] = min(r["cpu"] for r in rs)
                best["rss"] = max(r["rss"] for r in rs)
                out[name][w] = best
                print(f"{name:20} {w:9} {best['ops'] / best['secs'] / 1e6:8.2f} M/s {best['secs']:8.4f}s "
                      f"check {best['check']} cpu {best['cpu']:.2f}s rss {best['rss']:.0f}MB", flush=True)
        sizes = {}
        for name, cmd in CLIENTS.items():
            if name in out and os.path.exists(cmd[0]):
                sizes[name] = os.path.getsize(cmd[0])
        out["_sizes"] = sizes
        if not picks and not works:
            with open(os.path.join(HERE, "results.json"), "w") as f:
                json.dump(out, f, indent=1)
            report(out)
    finally:
        if lock:
            try:
                os.rmdir(lock)
            except OSError:
                pass


def mark(vals, lower=False, f=lambda v: f"{v:,.1f}"):
    good = [v for v in vals if v is not None]
    if not good:
        return None
    best = min(good) if lower else max(good)
    return ["" if v is None else (f"**{f(v)}**" if v == best else f(v)) for v in vals]


def report(res):
    sizes = res.pop("_sizes", {})
    names = list(res)
    head = "| | " + " | ".join(names) + " |\n|---|" + "---:|" * len(names)
    lines = ["# Results", "", "Best of the runs, each client in a process of its own, `Int` keys and values. "
             "8 tasks are 8 threads in Go and Rust.", "", "## Throughput (million operations a second)", "", head]
    for w in WORKLOADS:
        vals = [res[n][w]["ops"] / res[n][w]["secs"] / 1e6 if w in res[n] else None for n in names]
        cs = mark(vals)
        if cs:
            lines.append(f"| {HEADS[w]} | " + " | ".join(cs) + " |")
    lines += ["", "## Hit ratio (%, higher is better)", "",
              "The replay of 4,000,000 Zipf (s = 0.99) keys over 1,000,000; on a miss the key is set.", "", head]
    for w, label in (("hits10k", "10,000 entries"), ("hits100k", "100,000 entries")):
        vals = [100.0 * res[n][w]["check"] / res[n][w]["ops"] if w in res[n] else None for n in names]
        cs = mark(vals, f=lambda v: f"{v:.2f}")
        if cs:
            lines.append(f"| {label} | " + " | ".join(cs) + " |")
    lines += ["", "## CPU time per operation (ns, lower is better) and memory", "",
              "CPU is user+sys of the whole process (loading the keys included) over the operations; memory is its "
              "peak resident size.", "", head]
    for w in WORKLOADS:
        vals = [res[n][w]["cpu"] * 1e9 / res[n][w]["ops"] if w in res[n] else None for n in names]
        cs = mark(vals, lower=True)
        if cs:
            lines.append(f"| {w} | " + " | ".join(cs) + " |")
    for w, label in (("memory", "peak memory, 1,000,000 entries (MB)"), ("hits100k", "peak memory, replay with 100,000 (MB)")):
        vals = [res[n][w]["rss"] if w in res[n] else None for n in names]
        cs = mark(vals, lower=True, f=lambda v: f"{v:.0f}")
        if cs:
            lines.append(f"| {label} | " + " | ".join(cs) + " |")
    row = [f"{sizes[n] / 1048576:.1f}" if n in sizes else "" for n in names]
    lines.append("| binary size (MB) | " + " | ".join(row) + " |")
    open(os.path.join(HERE, "RESULTS.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
