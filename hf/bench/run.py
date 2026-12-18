#!/usr/bin/env python3
"""Runs the workloads of this folder against each client and prints the medians.

    python3 run.py [--reps N] [--big-reps N] [--only client,client] [--work DIR] [--workloads a,b]

Each run is a new process with HF_HOME set to a new folder under --work (the real cache
is never touched). A run is timed from outside with /usr/bin/time -l: wall time, CPU time
(user + system) and the peak resident set. Clients run in turns (round robin), so a slow
minute of the network is shared by all of them. The workloads are:

  cold      one 91 MB safetensors file, cache empty (megabytes per second)
  snapshot  11 small files of a repository (json and txt of a Stable Diffusion pipeline)
  warm      200 lookups of a cached file, each asking the Hub whether it is still the
            latest (huggingface_hub and suraes do; the Rust crate answers from the cache)
  offline   2000 lookups of a cached file, local only
  lookup1   one lookup of a cached file, local only, in a new process (what a command line pays)
  startup   the program that does nothing

Set HFBENCH_PY to the Python of an environment with huggingface_hub (and hf_transfer).
"""
import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL_ENDPOINT = ""
PY = os.environ.get("HFBENCH_PY", sys.executable)
BIG = ("sentence-transformers/all-MiniLM-L6-v2", "model.safetensors", 90868376)
SNAP = ("hf-internal-testing/tiny-stable-diffusion-pipe", ["*.json", "*.txt"])
SMALL = ("gpt2", "config.json")

CLIENTS = {
    "suraes": ([os.path.join(HERE, "suraes", "build", "hfbench")], {}),
    "suraes (no verify)": ([os.path.join(HERE, "suraes", "build", "hfbench")], {"HFBENCH_VERIFY": "0"}),
    "python": ([PY, os.path.join(HERE, "python", "main.py")], {}),
    "python (xet, high-perf)": ([PY, os.path.join(HERE, "python", "main.py")], {"HF_XET_HIGH_PERFORMANCE": "1"}),
    "python (no xet)": ([PY, os.path.join(HERE, "python", "main.py")], {"HF_HUB_DISABLE_XET": "1"}),
    "rust sync": ([os.path.join(HERE, "rust", "target", "release", "hfbench"), "sync"], {}),
    "rust tokio": ([os.path.join(HERE, "rust", "target", "release", "hfbench"), "tokio"], {}),
}


def timed(cmd, env):
    """Runs cmd; returns (wall, cpu, rss_mb, stdout, ok)."""
    full = ["/usr/bin/time", "-l"] + cmd
    t = time.time()
    p = subprocess.run(full, env=env, capture_output=True, text=True)
    wall = time.time() - t
    err = p.stderr
    rss = re.search(r"(\d+)\s+maximum resident set size", err)
    user = re.search(r"([\d.]+)\s+user", err)
    sysm = re.search(r"([\d.]+)\s+sys", err)
    cpu = (float(user.group(1)) if user else 0.0) + (float(sysm.group(1)) if sysm else 0.0)
    mb = int(rss.group(1)) / 1048576.0 if rss else 0.0
    return wall, cpu, mb, p.stdout, p.returncode == 0


def run_client(name, args, home, extra=None):
    cmd, extra_env = CLIENTS[name]
    env = dict(os.environ)
    for k in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN", "HF_HUB_CACHE", "HUGGINGFACE_HUB_CACHE", "HF_HUB_OFFLINE", "HF_ENDPOINT"):
        env.pop(k, None)
    env["HF_HOME"] = home
    env["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"   # no token, even if the user has a token file
    env["HF_HUB_DISABLE_TELEMETRY"] = "1"
    env["XDG_CACHE_HOME"] = os.path.join(home, "xdg")
    env.update(extra_env)
    if LOCAL_ENDPOINT:
        env["HF_ENDPOINT"] = LOCAL_ENDPOINT
        env["HF_HUB_DISABLE_XET"] = "1"
    return timed(cmd + args, env)


def median(xs):
    return statistics.median(xs) if xs else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--big-reps", type=int, default=2)
    ap.add_argument("--only", default="")
    ap.add_argument("--work", default=tempfile.gettempdir())
    ap.add_argument("--workloads", default="startup,lookup1,offline,warm,snapshot,cold")
    ap.add_argument("--out", default=os.path.join(HERE, "results.json"))
    ap.add_argument("--local", default="", help="PORT of server/server.py: run against it instead of huggingface.co")
    a = ap.parse_args()
    global BIG, SNAP, SMALL, LOCAL_ENDPOINT
    if a.local:
        # the stand-in Hub of server/server.py (see its docstring): a 300 MB file, 61 small ones
        LOCAL_ENDPOINT = "http://127.0.0.1:" + a.local
        BIG = ("bench/model", "model.safetensors", 300 * 1024 * 1024)
        SNAP = ("bench/model", ["*.json"])
        SMALL = ("bench/model", "config.json")
    names = [n for n in CLIENTS if not a.only or n in a.only.split(",")]
    work = os.path.join(a.work, "hfbench-%d" % os.getpid())
    os.makedirs(work)
    results = {}

    def record(wl, name, wall, cpu, rss, extra=None):
        results.setdefault(wl, {}).setdefault(name, []).append({"wall": wall, "cpu": cpu, "rss": rss, **(extra or {})})

    def fresh(tag):
        d = os.path.join(work, tag)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        return d

    wls = a.workloads.split(",")
    try:
        if "startup" in wls:
            for rep in range(10):
                for n in names:
                    wall, cpu, rss, _, ok = run_client(n, ["noop"] if not n.startswith("rust") else ["noop"], fresh("s"))
                    if ok:
                        record("startup", n, wall, cpu, rss)
        for wl, reps in (("offline", a.reps), ("warm", a.reps), ("lookup1", a.reps)):
            if wl not in wls:
                continue
            for n in names:
                # a warm cache of the client's own making
                home = fresh("w-" + n.replace(" ", "_"))
                run_client(n, ["file", SMALL[0], SMALL[1]], home)
                results.setdefault("_home", {})[n] = home
            for rep in range(reps):
                for n in names:
                    home = results["_home"][n]
                    count = {"offline": "2000", "warm": "20", "lookup1": "1"}[wl]
                    wall, cpu, rss, out, ok = run_client(n, ["offline" if wl == "lookup1" else wl, SMALL[0], SMALL[1], count], home)
                    m = re.search(r"lookup_ms ([\d.eE+-]+)", out)
                    if ok and m:
                        record(wl, n, wall, cpu, rss, {"lookup_ms": float(m.group(1))})
        if "snapshot" in wls:
            for rep in range(a.reps):
                for n in names:
                    home = fresh("p")
                    wall, cpu, rss, out, ok = run_client(n, ["snapshot", SNAP[0]] + SNAP[1], home)
                    if ok:
                        record("snapshot", n, wall, cpu, rss)
                    else:
                        print("FAILED snapshot", n, out[-200:], file=sys.stderr)
        if "cold" in wls:
            for rep in range(a.big_reps):
                for n in names:
                    home = fresh("c")
                    wall, cpu, rss, out, ok = run_client(n, ["file", BIG[0], BIG[1]], home)
                    path = out.strip().splitlines()[-1] if out.strip() else ""
                    size = os.path.getsize(path) if path and os.path.exists(path) else -1
                    if ok and size == BIG[2]:
                        record("cold", n, wall, cpu, rss, {"mbps": BIG[2] / 1e6 / wall})
                    else:
                        print("FAILED cold", n, size, out[-200:], file=sys.stderr)
    finally:
        results.pop("_home", None)
        shutil.rmtree(work, ignore_errors=True)
    with open(a.out, "w") as f:
        json.dump(results, f, indent=1)
    for wl, per in results.items():
        print("\n== " + wl)
        for n, runs in per.items():
            line = "%-20s wall %.3fs  cpu %.3fs  rss %.0f MB" % (n, median([r["wall"] for r in runs]), median([r["cpu"] for r in runs]), median([r["rss"] for r in runs]))
            if "lookup_ms" in runs[0]:
                line += "  lookup %.3f ms" % median([r["lookup_ms"] for r in runs])
            if "mbps" in runs[0]:
                line += "  %.1f MB/s" % median([r["mbps"] for r in runs])
            line += "  (n=%d)" % len(runs)
            print(line)


main()
