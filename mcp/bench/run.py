#!/usr/bin/env python3
"""Runs the benchmark: every server, both eras, stdio and HTTP, several runs each; writes
results/raw.jsonl and RESULTS.md (medians). See README.md.

    python3 bench/run.py [--runs 5] [--only suraes,go] [--lock DIR]

`--lock DIR` takes the directory as a lock (mkdir) for the whole run, for a machine that
other benchmarks share.
"""
import argparse, json, os, shutil, statistics, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(ROOT)
PY = os.path.join(PKG, "tests/interop/py/venv/bin/python")
SERVERS = {
    "suraes": ("build/bench/suraes-server", 1.0),
    "rust": ("build/bench/rust-server", 1.0),
    "go": ("build/bench/go-server", 1.0),
    "typescript": ("node bench/ts/server.mjs", 0.5),
    "python": (PY + " bench/python/server.py", 0.2),
}
# name, transport, workload, mode, n, conc
SCENARIOS = [
    ("stdio sequential", "stdio", "add", "seq", 5000, 1),
    ("stdio pipelined", "stdio", "add", "pipe", 20000, 32),
    ("stdio pipelined, 10 KB", "stdio", "big", "pipe", 5000, 16),
    ("http sequential", "http", "add", "seq", 2000, 1),
    ("http 16 connections", "http", "add", "pipe", 10000, 16),
    ("http 16 connections, 10 KB", "http", "big", "pipe", 3000, 16),
]


def one(label, cmd, era, sc, scale, port):
    name, transport, workload, mode, n, conc = sc
    n = max(200, int(n * scale))
    args = [os.path.join(ROOT, "../build/bench/driver"), "-label", label, "-cmd", cmd, "-transport", transport, "-era", era,
            "-workload", workload, "-mode", mode, "-n", str(n), "-conc", str(conc), "-port", str(port)]
    out = subprocess.run(args, cwd=PKG, capture_output=True, text=True, timeout=300)
    if out.returncode != 0:
        raise RuntimeError(f"{label} {era} {name}: {out.stderr.strip()}")
    r = json.loads(out.stdout)
    r["scenario"] = name
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--only", default="")
    ap.add_argument("--lock", default="")
    a = ap.parse_args()
    if a.lock:
        while True:
            try:
                os.mkdir(a.lock)
                break
            except FileExistsError:
                time.sleep(30)
    try:
        os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
        raw = open(os.path.join(ROOT, "results/raw.jsonl"), "w")
        names = [s for s in SERVERS if not a.only or s in a.only.split(",")]
        port = 18900
        env = {"date": time.ctime(), "uname": subprocess.run(["uname", "-a"], capture_output=True, text=True).stdout.strip(),
               "cpu": subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()}
        for era in ["modern", "legacy"]:
            for sc in SCENARIOS:
                for rep in range(a.runs + 1):
                    for s in names:
                        cmd, scale = SERVERS[s]
                        port += 1
                        if port > 19900:
                            port = 18900
                        r = one(s, cmd, era, sc, scale, port)
                        r["rep"] = rep  # rep 0 is a warm-up of the machine and the files, not counted
                        raw.write(json.dumps(r) + "\n")
                        raw.flush()
                print("done", era, sc[0], flush=True)
        raw.close()
        summarize(env, a.runs)
    finally:
        if a.lock:
            os.rmdir(a.lock)


def bold(v, best, fmt):
    t = fmt % v
    return "**%s**" % t if abs(v - best) < 1e-9 else t


def summarize(env, runs):
    rows = [json.loads(l) for l in open(os.path.join(ROOT, "results/raw.jsonl"))]
    rows = [r for r in rows if r["rep"] > 0]
    servers = list(SERVERS)

    def med(era, scenario, server, key):
        v = [r[key] for r in rows if r["era"] == era and r["scenario"] == scenario and r["server"] == server]
        return statistics.median(v) if v else None

    out = ["# Results", "", f"{env['date']} · {env['cpu']} · `{env['uname']}`", "",
           f"Median of {runs} runs of each cell, after one run that is not counted. Calls a second, higher is better;",
           "start-up in milliseconds and peak memory in MB, lower is better. The driver (`bench/driver`) is one program for every server.", ""]
    for era, title in [("modern", "Protocol 2026-07-28 (modern)"), ("legacy", "Protocol 2025-11-25 (legacy, with `initialize`)")]:
        out += [f"## {title}", "", "| calls a second | " + " | ".join(servers) + " |", "|---|" + "---:|" * len(servers)]
        for sc in SCENARIOS:
            vals = [med(era, sc[0], s, "per_second") for s in servers]
            best = max(v for v in vals if v)
            cells = [("**%s**" % f"{v:,.0f}" if v == best else f"{v:,.0f}") if v else "–" for v in vals]
            out.append(f"| {sc[0]} | " + " | ".join(cells) + " |")
        cold = [med(era, SCENARIOS[0][0], s, "cold_ms") for s in servers]
        rss = [med(era, SCENARIOS[1][0], s, "max_rss_kb") for s in servers]
        out.append("| start to first answer (ms) | " + " | ".join(bold(v, min(cold), "%.1f") for v in cold) + " |")
        out.append("| peak memory, stdio pipelined (MB) | " + " | ".join(bold(v / 1024, min(rss) / 1024, "%.1f") for v in rss) + " |")
        out.append("")
    open(os.path.join(ROOT, "RESULTS.md"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
