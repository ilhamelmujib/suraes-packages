#!/usr/bin/env python3
"""Runs the workloads of bench/README.md for each client against the PostgreSQL in PG_URL
(with pgvector).

    python3 run.py [--runs 5] [--no-setup] [client] [workload]

First the tables are made (`pgvbench setup`: the rows to read and search, made by the
server, the same for every client). Each (client, workload) is then a process of its
own, run under /usr/bin/time -l so that its CPU time and peak memory are known. Each
program empties the table it writes before it starts.
Timed runs hold the lock directory named in BENCH_LOCK (default: none), so benchmarks of
several programs do not disturb each other. Writes results.json and RESULTS.md.
"""
import json, os, re, shutil, signal, statistics, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = os.environ.get("BENCH_PYTHON", sys.executable)
CLIENTS = {
    "suraes pgvector": [os.path.join(HERE, "suraes", "build", "pgvbench")],
    "pgvector-go (pgx)": [os.path.join(HERE, "go", "gobench")],
    "pgvector-rust (tokio-postgres)": [os.path.join(HERE, "rust", "target", "release", "pgvbench")],
}
WORKLOADS = ["insert1", "insert16", "copy", "read", "knn", "knn16", "encode", "decode"]
HEADS = {
    "insert1": "insert a 1536-d vector, one at a time (rows/s)",
    "insert16": "insert a 1536-d vector from 16 tasks (rows/s)",
    "copy": "COPY 50,000 rows of 768-d vectors (rows/s)",
    "read": "read 50,000 rows of 768-d vectors (rows/s)",
    "knn": "nearest 10 of 100,000 (HNSW, cosine), one at a time (queries/s)",
    "knn16": "nearest 10 of 100,000 from 16 tasks (queries/s)",
    "encode": "encode a 1536-d vector, no server (vectors/s)",
    "decode": "decode a 1536-d vector, no server (vectors/s)",
}


def run_once(cmd, workload, env):
    t0 = time.perf_counter()
    p = subprocess.run(["/usr/bin/time", "-l"] + cmd + [workload], env=env, capture_output=True, text=True)
    wall = time.perf_counter() - t0
    if p.returncode != 0:
        raise RuntimeError(f"{cmd} {workload}: {p.stderr[-600:]}")
    line = [l for l in p.stdout.splitlines() if "\t" in l][-1].split("\t")
    m = re.search(r"([\d.]+)\s+real\s+([\d.]+)\s+user\s+([\d.]+)\s+sys", p.stderr)
    rss = int(re.search(r"(\d+)\s+maximum resident set size", p.stderr).group(1)) / 1048576
    return {"ops": int(line[1]), "secs": float(line[2]), "p50": float(line[3]), "p99": float(line[4]), "check": int(line[5]),
            "cpu": float(m.group(2)) + float(m.group(3)), "rss": rss, "wall": wall}


def main():
    runs = 5
    if "--runs" in sys.argv:
        runs = int(sys.argv[sys.argv.index("--runs") + 1])
    picks = [a for a in sys.argv[1:] if a in CLIENTS]
    works = [a for a in sys.argv[1:] if a in WORKLOADS]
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
        env = dict(os.environ, PG_URL=os.environ.get("PG_URL", "postgres://postgres:vec@127.0.0.1:15500/vec"))
        if "--no-setup" not in sys.argv:
            subprocess.run(CLIENTS["suraes pgvector"] + ["setup"], env=env, check=True, capture_output=True)
        out = {}
        checks = {}
        for name, cmd in CLIENTS.items():
            if picks and name not in picks:
                continue
            out[name] = {}
            for w in WORKLOADS:
                if works and w not in works:
                    continue
                n = runs
                rs = [run_once(cmd, w, env) for _ in range(n)]
                best = min(rs, key=lambda r: r["secs"])
                best["cpu"] = min(r["cpu"] for r in rs)
                best["rss"] = max(r["rss"] for r in rs)
                best["wall"] = min(r["wall"] for r in rs)
                out[name][w] = best
                checks.setdefault(w, {})[name] = best["check"]
                print(f"{name:24} {w:8} {best['ops'] / best['secs']:11.1f}/s {best['secs']:8.4f}s p50 {best['p50']:7.0f}us p99 {best['p99']:7.0f}us cpu {best['cpu']:.2f}s rss {best['rss']:.0f}MB", flush=True)
        for w, c in checks.items():
            vals = set(c.values())
            if len(vals) > 1:
                print(f"WARNING: the clients decoded different data in {w}: {c}")
        sizes = {}
        for name, cmd in CLIENTS.items():
            if name in out and os.path.exists(cmd[0]) and cmd[0].startswith(HERE):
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


def cell(res, name, w):
    r = res.get(name, {}).get(w)
    if not r:
        return None
    return r["ops"] / r["secs"]


def fmt(v):
    return f"{v:,.1f}" if v < 100 else f"{v:,.0f}"


def bold(vals, lower=False):
    good = [v for v in vals if v is not None]
    if not good:
        return None
    best = min(good) if lower else max(good)
    return best


def report(res):
    sizes = res.pop("_sizes", {})
    names = list(res)
    lines = ["# Results", "", "Best of the runs; PostgreSQL 18 with pgvector 1.0 in Docker and the client on one machine "
             "(loopback). The server's work is not in the CPU column: only the client's process.", ""]
    lines.append("| Workload | " + " | ".join(names) + " |")
    lines.append("|---|" + "---:|" * len(names))
    for w in WORKLOADS:
        vals = [cell(res, n, w) for n in names]
        best = bold(vals)
        if best is None:
            continue
        cs = [("" if v is None else (f"**{fmt(v)}**" if v == best else fmt(v))) for v in vals]
        lines.append(f"| {HEADS[w]} | " + " | ".join(cs) + " |")
    lines += ["", "## Latency (µs, lower is better)", "",
              "| | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
    for w, label in (("insert1", "insert, one at a time"), ("insert16", "insert from 16 tasks"),
                     ("knn", "search, one at a time"), ("knn16", "search from 16 tasks")):
        for key in ("p50", "p99"):
            vals = [res[n].get(w, {}).get(key) for n in names]
            best = bold(vals, lower=True)
            if best is None:
                continue
            lines.append(f"| {label}, {key} | " + " | ".join("" if v is None else (f"**{fmt(v)}**" if v == best else fmt(v)) for v in vals) + " |")
    lines += ["", "## Client CPU time per operation (µs, lower is better) and peak memory", "",
              "CPU is user+sys of the client's process divided by the rows, queries or vectors; memory is its peak "
              "resident size.", "",
              "| Workload | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
    for w in WORKLOADS:
        vals = []
        for n in names:
            r = res[n].get(w)
            vals.append(None if not r else r["cpu"] * 1e6 / r["ops"])
        best = bold(vals, lower=True)
        if best is None:
            continue
        lines.append(f"| {w} | " + " | ".join("" if v is None else (f"**{v:,.1f}**" if v == best else f"{v:,.1f}") for v in vals) + " |")
    for w in ("read", "copy", "insert16", "knn16"):
        vals = [res[n].get(w, {}).get("rss") for n in names]
        best = bold(vals, lower=True)
        if best is None:
            continue
        lines.append(f"| peak memory, {w} (MB) | " + " | ".join("" if v is None else (f"**{v:.0f}**" if v == best else f"{v:.0f}") for v in vals) + " |")
    row = []
    for n in names:
        row.append(f"{sizes[n] / 1048576:.1f}" if n in sizes else "")
    lines.append("| binary size (MB) | " + " | ".join(row) + " |")
    open(os.path.join(HERE, "RESULTS.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
