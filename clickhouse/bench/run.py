#!/usr/bin/env python3
"""Benchmark driver for pkg.clickhouse. See README.md. Standard library only.

Every client runs the same workloads against the same ClickHouse server (native protocol,
CH_ADDR, default 127.0.0.1:19000; CH_PASSWORD). One process per run; each prints a line
`RESULT workload=… n=… secs=… check=…`, and the checks of all clients must agree.

Environment: BENCH_LOCK (a directory made with mkdir while a timed run is going; others
wait), ROUNDS (default 3), ONLY (comma list of clients), WORKLOADS (comma list), OUT (json
file).
"""
import json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
LOCK = os.environ.get("BENCH_LOCK") or os.path.join(os.environ.get("TMPDIR", "/tmp"), "chbench.lock")
ROUNDS = int(os.environ.get("ROUNDS", "3"))
OUT = os.environ.get("OUT", os.path.join(HERE, "results.json"))

CLIENTS = {
    "suraes": [os.path.join(HERE, "suraes/build/chbench")],
    "ch-go": [os.path.join(HERE, "go/bin/chbench")],
    "rust": [os.path.join(HERE, "rust/target/release/chbench")],
}
# klickhouse compresses every block (0.17.0 builds only with LZ4) and has no ping
SKIP = {"rust": {"ping", "scan-u64", "scan-mixed", "insert-u64", "insert-mixed"}}
WORKLOADS = ["ping", "select1", "scan-u64", "scan-u64-lz4", "scan-mixed", "scan-mixed-lz4",
             "insert-u64", "insert-u64-lz4", "insert-mixed", "insert-mixed-lz4", "par-select1"]


def sel(env, names):
    v = os.environ.get(env)
    return [n for n in names if not v or n in v.split(",")]


def take_lock():
    while True:
        try:
            os.mkdir(LOCK)
            return
        except FileExistsError:
            time.sleep(5)


def drop_lock():
    try:
        os.rmdir(LOCK)
    except OSError:
        pass


def run_once(cmd, workload):
    """One process: its RESULT fields, peak memory (MB) and CPU seconds (user + sys)."""
    p = subprocess.run(["/usr/bin/time", "-l"] + cmd + [workload], capture_output=True, text=True, timeout=900)
    if p.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)} {workload}: {p.stdout[-300:]} {p.stderr[-400:]}")
    m = re.search(r"RESULT (.*)", p.stdout)
    fields = dict(kv.split("=") for kv in m.group(1).split())
    rss = int(re.search(r"(\d+)\s+maximum resident set size", p.stderr).group(1)) / 1048576.0
    t = re.search(r"([\d.]+)\s+real\s+([\d.]+)\s+user\s+([\d.]+)\s+sys", p.stderr)
    return {"n": int(fields["n"]), "secs": float(fields["secs"]), "check": fields.get("check", ""),
            "rss_mb": rss, "cpu": float(t.group(2)) + float(t.group(3))}


def main():
    clients = [c for c in sel("ONLY", list(CLIENTS)) if os.path.exists(CLIENTS[c][0]) or
               print(f"skipping {c}: {CLIENTS[c][0]} is not built", file=sys.stderr)]
    workloads = sel("WORKLOADS", WORKLOADS)
    results = json.load(open(OUT)) if os.path.exists(OUT) and os.environ.get("MERGE") else {}
    take_lock()
    try:
        for w in workloads:
            for r in range(ROUNDS):
                # interleaved: a change in the machine's load hits every client alike
                for c in clients:
                    if w in SKIP.get(c, ()):
                        continue
                    x = run_once(CLIENTS[c], w)
                    results.setdefault(w, {}).setdefault(c, [])
                    if r == 0:
                        results[w][c] = []
                    results[w][c].append(x)
                    print(f"{w:18s} {c:8s} round {r + 1}: {x['secs']:9.4f} s  rss {x['rss_mb']:7.1f} MB  cpu {x['cpu']:6.2f} s  check {x['check']}", flush=True)
            checks = {c: results[w][c][-1]["check"] for c in clients if c in results[w]}
            if len(set(checks.values())) > 1:
                print(f"CHECK MISMATCH in {w}: {checks}", file=sys.stderr)
    finally:
        drop_lock()
    json.dump(results, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
