#!/usr/bin/env python3
"""AMQP 0-9-1 client benchmarks against a RabbitMQ broker.

Every client x workload is run ROUNDS times (median reported), each run as its own
process under `/usr/bin/time -l` for peak RSS and user+sys CPU. Build first: ./build.sh

    python3 run.py                         # everything
    python3 run.py --clients go,suraes --workloads publish,rpc
    python3 run.py --scale 0.01 --rounds 1 # quick check: 1% of the message counts

Environment: AMQP_URL (default amqp://guest:guest@127.0.0.1:35672/%2f),
AMQP_MGMT (default http://127.0.0.1:45672, guest:guest), BENCH_LOCK (a directory taken
with mkdir for the whole run, to serialise with other benchmark users).
"""
import argparse
import atexit
import base64
import json
import os
import re
import statistics
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
URL = os.environ.get("AMQP_URL", "amqp://guest:guest@127.0.0.1:35672/%2f")
MGMT = os.environ.get("AMQP_MGMT", "http://127.0.0.1:45672")
TIMEOUT = int(os.environ.get("RUN_TIMEOUT", "900"))

GO = os.path.join(HERE, "go", "bin", "bench")
PY = os.path.join(HERE, "python", ".venv", "bin", "python")

# name -> command prefix; "<prefix> <workload> <count> <size>"
CLIENTS = {
    "suraes": [os.path.join(HERE, "suraes", "build", "amqpbench")],
    "go": [GO],
    "amqprs": [os.path.join(HERE, "rust", "target", "release", "amqprs")],
    "lapin": [os.path.join(HERE, "rust", "target", "release", "lapin")],
    "pika": [PY, os.path.join(HERE, "python", "bench.py")],
    "node": ["node", os.path.join(HERE, "node", "bench.js")],
}
LABEL = {"suraes": "suraes", "go": "amqp091-go", "amqprs": "amqprs", "lapin": "lapin",
         "pika": "pika", "node": "amqplib"}

# (workload, count, size)
SIZES = [(1_000_000, 16), (200_000, 1024)]
WORKLOADS = []
for w in ("publish", "confirm", "consume", "consume-auto"):
    for c, s in SIZES:
        WORKLOADS.append((w, c, s))
WORKLOADS.append(("rpc", 20_000, 16))
WORKLOADS.append(("startup", 1, 0))


def key(w, count, size):
    return w if w in ("startup",) else "%s/%d x %dB" % (w, count, size)


def acquire_lock():
    lock = os.environ.get("BENCH_LOCK")
    if not lock:
        return
    while True:
        try:
            os.mkdir(lock)
            break
        except FileExistsError:
            time.sleep(5)
    atexit.register(lambda: os.path.isdir(lock) and os.rmdir(lock))


def purge():
    """Empty bench.q and bench.rpc through the management API (ignore if absent)."""
    auth = base64.b64encode(b"guest:guest").decode()
    for q in ("bench.q", "bench.rpc"):
        req = urllib.request.Request("%s/api/queues/%%2F/%s/contents" % (MGMT, q), method="DELETE",
                                     headers={"Authorization": "Basic " + auth})
        try:
            urllib.request.urlopen(req, timeout=60).read()
        except Exception:
            pass


def timed(cmd):
    """Runs a client under /usr/bin/time -l: its result line, CPU seconds, peak RSS."""
    r = subprocess.run(["/usr/bin/time", "-l"] + cmd, capture_output=True, text=True, timeout=TIMEOUT,
                       env=dict(os.environ, AMQP_URL=URL))
    lines = [l for l in r.stdout.splitlines() if l.startswith("ok ")]
    if r.returncode != 0 or not lines:
        err = (r.stderr.split("          ")[0] or r.stdout).strip().splitlines()
        raise RuntimeError("exit %d: %s" % (r.returncode, " | ".join(err[-3:])[:300]))
    d = {k: float(v) for k, v in (kv.split("=") for kv in lines[-1].split()[1:])}
    m = re.search(r"([\d.]+) real\s+([\d.]+) user\s+([\d.]+) sys", r.stderr)
    rss = re.search(r"(\d+)\s+maximum resident set size", r.stderr)
    d["cpu_s"] = float(m.group(2)) + float(m.group(3))
    d["rss_mb"] = int(rss.group(1)) / 1048576
    d["cpu_us_per_msg"] = d["cpu_s"] / d["msgs"] * 1e6
    return d


def one(name, w, count, size):
    purge()
    if w in ("consume", "consume-auto"):
        r = subprocess.run([GO, "fill", str(count), str(size)], capture_output=True, text=True,
                           env=dict(os.environ, AMQP_URL=URL), timeout=TIMEOUT)
        if r.returncode != 0:
            raise RuntimeError("fill failed: " + r.stderr.strip()[:200])
    return timed(CLIENTS[name] + [w, str(count), str(size)])


def median(rows):
    return {k: statistics.median(r[k] for r in rows) for k in rows[0]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--scale", type=float, default=1.0, help="multiply message counts")
    ap.add_argument("--clients", default="")
    ap.add_argument("--workloads", default="")
    ap.add_argument("--out", default=os.path.join(HERE, "results.json"))
    a = ap.parse_args()
    names = [n for n in CLIENTS if not a.clients or n in a.clients.split(",")]
    only = a.workloads.split(",") if a.workloads else None
    acquire_lock()
    if not os.path.exists(GO):
        sys.exit("go/bin/bench is missing (needed for fill): run ./build.sh")
    results = {"rounds": a.rounds, "scale": a.scale, "clients": {}}
    for n in names:
        if not os.path.exists(CLIENTS[n][0]) or not all(os.path.exists(p) for p in CLIENTS[n][1:]):
            print("skip %s: not built" % n, flush=True)
            continue
        res = results["clients"][n] = {}
        for w, count, size in WORKLOADS:
            if only and w not in only:
                continue
            count = max(1, int(count * a.scale)) if w != "startup" else 1
            k = key(w, count, size)
            rows, err = [], None
            for i in range(a.rounds if w != "startup" else max(a.rounds, 5)):
                try:
                    rows.append(one(n, w, count, size))
                except Exception as e:  # keep going: the cell shows "error"
                    err = str(e)
                    break
            if err:
                res[k] = {"error": err}
                print("%-8s %-28s ERROR %s" % (n, k, err), flush=True)
            else:
                res[k] = median(rows)
                res[k]["runs"] = len(rows)
                print("%-8s %-28s %9.0f msg/s  p99 %6.0f us  cpu %6.2f us/msg  rss %5.1f MB" % (
                    n, k, res[k]["rate"], res[k]["p99_us"], res[k]["cpu_us_per_msg"], res[k]["rss_mb"]), flush=True)
            json.dump(results, open(a.out, "w"), indent=1)
    purge()
    subprocess.run([sys.executable, os.path.join(HERE, "report.py"), a.out])


if __name__ == "__main__":
    main()
