#!/usr/bin/env python3
"""Benchmark driver for pkg.nats. See README.md. Standard library only.

Environment: NATS_SERVER (the nats-server binary), NATS_PORT (default 14222), BENCH_LOCK
(a directory made with mkdir while a timed run is going; others wait), ROUNDS (default 3),
ONLY (comma list of clients), WORKLOADS (comma list), OUT (json file), VENV_PY.
"""
import json, os, re, shutil, signal, socket, statistics, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("NATS_PORT", "14222"))
URL = f"nats://127.0.0.1:{PORT}"
SERVER = os.environ.get("NATS_SERVER") or shutil.which("nats-server")
LOCK = os.environ.get("BENCH_LOCK") or os.path.join(os.environ.get("TMPDIR", "/tmp"), "natsbench.lock")
ROUNDS = int(os.environ.get("ROUNDS", "3"))
OUT = os.environ.get("OUT", os.path.join(HERE, "results.json"))
VENV_PY = os.environ.get("VENV_PY", os.path.join(HERE, "python", "venv", "bin", "python"))

CLIENTS = {
    "suraes": [os.path.join(HERE, "suraes/build/natsbench")],
    "nats.go": [os.path.join(HERE, "go/bin/natsbench")],
    "async-nats": [os.path.join(HERE, "rust/target/release/natsbench")],
    "nats-py": [VENV_PY, os.path.join(HERE, "python/main.py")],
}
WORKLOADS = ["startup", "pub-small", "pub-1k", "pubsub-small", "pubsub-1k", "reqrep"]


def sel(env, names):
    v = os.environ.get(env)
    return [n for n in names if not v or n in v.split(",")]


def port_open():
    s = socket.socket()
    s.settimeout(0.3)
    try:
        s.connect(("127.0.0.1", PORT))
        return True
    except OSError:
        return False
    finally:
        s.close()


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
    """One process: its RESULT line, peak memory (MB) and CPU seconds (user + sys)."""
    env = dict(os.environ, NATS_URL=URL)
    t0 = time.time()
    p = subprocess.run(["/usr/bin/time", "-l"] + cmd + [workload], capture_output=True, text=True, env=env, timeout=300)
    wall = time.time() - t0
    if p.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)} {workload}: {p.stderr[-400:]}")
    m = re.search(r"RESULT (.*)", p.stdout)
    fields = dict(kv.split("=") for kv in m.group(1).split())
    rss = int(re.search(r"(\d+)\s+maximum resident set size", p.stderr).group(1)) / 1048576.0
    t = re.search(r"([\d.]+)\s+real\s+([\d.]+)\s+user\s+([\d.]+)\s+sys", p.stderr)
    cpu = float(t.group(2)) + float(t.group(3))
    return {"n": int(fields["n"]), "secs": float(fields["secs"]), "rss_mb": rss, "cpu": cpu, "wall": wall,
            **{k: float(v) for k, v in fields.items() if k.endswith("_us")}}


def main():
    clients = sel("ONLY", list(CLIENTS))
    workloads = sel("WORKLOADS", WORKLOADS)
    for c in clients:
        if not os.path.exists(CLIENTS[c][0]):
            print(f"skipping {c}: {CLIENTS[c][0]} is not built", file=sys.stderr)
    clients = [c for c in clients if os.path.exists(CLIENTS[c][0])]
    procs = []
    results = {}
    take_lock()
    try:
        if not port_open():
            if not SERVER:
                sys.exit("no nats-server: set NATS_SERVER")
            procs.append(subprocess.Popen([SERVER, "-a", "127.0.0.1", "-p", str(PORT)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
            for _ in range(50):
                if port_open():
                    break
                time.sleep(0.1)
        if "reqrep" in workloads:
            echo = subprocess.Popen(CLIENTS["nats.go"] + ["echo-server"], stdout=subprocess.PIPE, env=dict(os.environ, NATS_URL=URL), text=True)
            echo.stdout.readline()
            procs.append(echo)
        for w in workloads:
            for c in clients:
                runs = []
                for r in range(ROUNDS):
                    runs.append(run_once(CLIENTS[c], w))
                    print(f"{w:13s} {c:11s} round {r + 1}: {runs[-1]['n'] / runs[-1]['secs']:12.0f} /s", flush=True)
                results.setdefault(w, {})[c] = runs
    finally:
        for p in procs:
            p.terminate()
        for p in procs:
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                p.kill()
        drop_lock()
    json.dump(results, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
