#!/usr/bin/env python3
"""Benchmark driver for pkg.web. See README.md. Standard library only.

Environment: WRK, BENCH_LOCK, ROUNDS, DURATION, WARMUP, ONLY (comma list of servers),
WORKLOADS (comma list), OUT (json output file).
"""
import json, os, re, shutil, signal, statistics, subprocess, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
WRK = os.environ.get("WRK") or shutil.which("wrk") or "wrk"
LOCK = os.environ.get("BENCH_LOCK") or os.path.join(os.environ.get("TMPDIR", "/tmp"), "webbench.lock")
ROUNDS = int(os.environ.get("ROUNDS", "3"))
DURATION = int(os.environ.get("DURATION", "10"))
WARMUP = int(os.environ.get("WARMUP", "10"))
OUT = os.environ.get("OUT", os.path.join(HERE, "results.json"))
VENV_PY = os.environ.get("VENV_PY", os.path.join(HERE, "python", "venv", "bin", "python"))
NODE = os.environ.get("NODE", "node")
THREADS = 4

SERVERS = {
    "suraes":   {"cmd": [os.path.join(HERE, "suraes/build/webbench")], "bin": os.path.join(HERE, "suraes/build/webbench")},
    "actix":    {"cmd": [os.path.join(HERE, "rust/target/release/actix")], "bin": os.path.join(HERE, "rust/target/release/actix")},
    "axum":     {"cmd": [os.path.join(HERE, "rust/target/release/axum")], "bin": os.path.join(HERE, "rust/target/release/axum")},
    "go-nethttp": {"cmd": [os.path.join(HERE, "go/bin/nethttp")], "bin": os.path.join(HERE, "go/bin/nethttp")},
    "go-fiber": {"cmd": [os.path.join(HERE, "go/bin/fiber")], "bin": os.path.join(HERE, "go/bin/fiber")},
    "node-fastify": {"cmd": [NODE, os.path.join(HERE, "node/fastify.js")], "bin": None},
    "py-fastapi": {"cmd": [VENV_PY, os.path.join(HERE, "python/server.py")], "bin": None, "cwd": os.path.join(HERE, "python")},
}
if shutil.which("bun") and os.path.exists(os.path.join(HERE, "node/hono-bun.js")):
    SERVERS["bun-hono"] = {"cmd": ["bun", os.path.join(HERE, "node/hono-bun.js")], "bin": None}

W = {  # name: (wrk args, connections)
    "plaintext": (["-c128", "http://%s/plaintext"], None),
    "json":      (["-c128", "http://%s/json"], None),
    "param":     (["-c128", "http://%s/users/12345"], None),
    "post-echo": (["-c128", "-s", os.path.join(HERE, "wrk-post.lua"), "http://%s/echo"], None),
    "pipelined": (["-c128", "-s", os.path.join(HERE, "wrk-pipeline.lua"), "http://%s/plaintext"], None),
    "conn512":   (["-c512", "http://%s/plaintext"], None),
}
CHECKS = [
    ("GET", "/plaintext", None, b"Hello, World!"),
    ("GET", "/json", None, b'{"message":"Hello, World!"}'),
    ("GET", "/users/12345", None, b'{"id":12345,"name":"user"}'),
    ("POST", "/echo", b'{"id":123456,"name":"benchmark user with a name of some length"}',
     b'{"id":123456,"name":"benchmark user with a name of some length"}'),
]

def sel(env, names):
    v = os.environ.get(env)
    return [n for n in names if not v or n in v.split(",")]

def rss_kb(pid):
    try:
        return int(subprocess.run(["ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True).stdout.strip() or 0)
    except Exception:
        return 0

def tree_rss(pid):  # server plus children
    out = subprocess.run(["ps", "-A", "-o", "pid=,ppid=,rss="], capture_output=True, text=True).stdout
    rows = [tuple(map(int, l.split())) for l in out.splitlines() if l.strip()]
    kids = {pid}
    ch = True
    while ch:
        ch = False
        for p, pp, _ in rows:
            if pp in kids and p not in kids:
                kids.add(p); ch = True
    return sum(r for p, _, r in rows if p in kids)

def cpu_s(pid):
    """CPU seconds (user+system) of the server and its children, from ps (10 ms resolution)."""
    out = subprocess.run(["ps", "-A", "-o", "pid=,ppid=,time="], capture_output=True, text=True).stdout
    rows = []
    for l in out.splitlines():
        f = l.split()
        if len(f) == 3:
            t = 0.0
            for part in f[2].split(":"):
                t = t * 60 + float(part)
            rows.append((int(f[0]), int(f[1]), t))
    kids = {pid}; ch = True
    while ch:
        ch = False
        for p, pp, _ in rows:
            if pp in kids and p not in kids:
                kids.add(p); ch = True
    return sum(t for p, _, t in rows if p in kids)

def load():
    return os.getloadavg()

class Srv:
    def __init__(self, name, port):
        self.name, self.port, self.proc = name, port, None
        self.addr = "127.0.0.1:%d" % port
    def start(self):
        s = SERVERS[self.name]
        env = dict(os.environ, ADDR=self.addr)
        t0 = time.perf_counter()
        self.proc = subprocess.Popen(s["cmd"], env=env, cwd=s.get("cwd"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=False)
        while True:
            if self.proc.poll() is not None:
                raise RuntimeError("%s exited early" % self.name)
            try:
                urllib.request.urlopen("http://%s/plaintext" % self.addr, timeout=1).read()
                break
            except Exception:
                time.sleep(0.002)
        self.startup_ms = (time.perf_counter() - t0) * 1000
    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try: self.proc.wait(5)
            except subprocess.TimeoutExpired:
                self.proc.kill(); self.proc.wait()

def check(srv):
    for m, p, body, want in CHECKS:
        req = urllib.request.Request("http://%s%s" % (srv.addr, p), data=body, method=m,
                                     headers={"Content-Type": "application/json"} if body else {})
        got = urllib.request.urlopen(req, timeout=5).read()
        if got != want:
            raise SystemExit("body mismatch %s %s %s: %r != %r" % (srv.name, m, p, got, want))

def parse_wrk(out):
    r = {}
    m = re.search(r"Requests/sec:\s+([\d.]+)", out); r["rps"] = float(m.group(1))
    m = re.search(r"Latency\s+([\d.]+)(us|ms|s)", out)
    r["lat_avg_ms"] = to_ms(m.group(1), m.group(2))
    m = re.search(r"99%\s+([\d.]+)(us|ms|s)", out)
    r["lat_p99_ms"] = to_ms(m.group(1), m.group(2))
    m = re.search(r"Non-2xx or 3xx responses: (\d+)", out); r["non2xx"] = int(m.group(1)) if m else 0
    m = re.search(r"Socket errors: connect (\d+), read (\d+), write (\d+), timeout (\d+)", out)
    r["sockerr"] = sum(map(int, m.groups())) if m else 0
    return r

def to_ms(v, u):
    return float(v) * {"us": 0.001, "ms": 1, "s": 1000}[u]

def wrk(srv, wl, secs):
    args, _ = W[wl]
    a = [WRK, "-t%d" % THREADS, "-d%ds" % secs, "--latency"] + [x % srv.addr if "%s" in x else x for x in args]
    out = subprocess.run(a, capture_output=True, text=True).stdout
    return parse_wrk(out)

class Lock:
    def __enter__(self):
        while True:
            try:
                os.mkdir(LOCK); return self
            except FileExistsError:
                time.sleep(5)
    def __exit__(self, *a):
        os.rmdir(LOCK)

def main():
    names = sel("ONLY", list(SERVERS))
    wls = sel("WORKLOADS", list(W))
    res = {"machine": {}, "versions": {}, "servers": {}, "load": {}, "workloads": {n: {} for n in wls}}
    def ver(c):
        try: return subprocess.run(c, capture_output=True, text=True).stdout.strip().splitlines()[0]
        except Exception: return "?"
    res["machine"] = {"cpu": ver(["sysctl", "-n", "machdep.cpu.brand_string"]), "cores": os.cpu_count(),
                      "os": ver(["sw_vers", "-productVersion"]), "uname": ver(["uname", "-m"])}
    res["versions"] = {"wrk": ver([WRK, "-v"]), "node": ver([NODE, "-v"]), "go": ver(["go", "version"]),
                       "rustc": ver(["rustc", "--version"]), "python": ver([VENV_PY, "-V"])}
    res["rounds"], res["duration"], res["warmup"], res["wrk_threads"] = ROUNDS, DURATION, WARMUP, THREADS

    skip12 = bool(os.environ.get("SKIP_STARTUP_MEM"))  # quick re-runs: throughput and CPU only
    # phase 1: startup time (3 fresh starts, median), binary size
    for n in ([] if skip12 else names):
        s = SERVERS[n]
        times = []
        for i in range(3):
            sv = Srv(n, 19000); sv.start(); times.append(sv.startup_ms); sv.stop(); time.sleep(0.3)
        size = os.path.getsize(s["bin"]) if s["bin"] else None
        res["servers"][n] = {"startup_ms": statistics.median(times), "startup_all_ms": times, "binary_bytes": size}
        print("startup %-14s %7.1f ms" % (n, statistics.median(times)), flush=True)

    # phase 2: idle RSS (settled 3 s) and peak RSS under 10 s of 512 connections
    for n in ([] if skip12 else names):
        sv = Srv(n, 19001); sv.start(); check(sv); time.sleep(3)
        res["servers"][n]["idle_rss_kb"] = tree_rss(sv.proc.pid)
        with Lock():
            import threading
            peak = [0]; stop = [False]
            def sample():
                while not stop[0]:
                    peak[0] = max(peak[0], tree_rss(sv.proc.pid)); time.sleep(0.25)
            th = threading.Thread(target=sample); th.start()
            r = wrk(sv, "conn512", 10)
            stop[0] = True; th.join()
        res["servers"][n]["peak_rss_kb"] = peak[0]
        sv.stop(); time.sleep(0.3)
        print("rss %-14s idle %6.1f MB peak %6.1f MB" % (n, res["servers"][n]["idle_rss_kb"]/1024, peak[0]/1024), flush=True)

    for n in names:
        res["servers"].setdefault(n, {})
    # phase 3: throughput. All servers stay up on distinct ports (idle ones use no CPU).
    srvs = {}
    for i, n in enumerate(names):
        srvs[n] = Srv(n, 19100 + i); srvs[n].start(); check(srvs[n])
    try:
        for wl in wls:
            runs = {n: [] for n in names}
            for rd in range(ROUNDS):
                with Lock():
                    res["load"].setdefault(wl, []).append({"round": rd, "load_before": load()})
                    for n in names:
                        if rd == 0:
                            wrk(srvs[n], wl, WARMUP)  # discarded
                        c0 = cpu_s(srvs[n].proc.pid)
                        r = wrk(srvs[n], wl, DURATION)
                        # server CPU microseconds per request (all threads, user+system)
                        r["cpu_us_per_req"] = (cpu_s(srvs[n].proc.pid) - c0) * 1e6 / (r["rps"] * DURATION)
                        runs[n].append(r)
                        print("%-10s r%d %-14s %10.0f rps  avg %7.3f ms p99 %7.3f ms  err %d/%d  cpu %.1f us/req" % (
                            wl, rd, n, r["rps"], r["lat_avg_ms"], r["lat_p99_ms"], r["non2xx"], r["sockerr"], r["cpu_us_per_req"]), flush=True)
                    res["load"][wl][-1]["load_after"] = load()
            for n in names:
                rr = runs[n]
                med = sorted(rr, key=lambda x: x["rps"])[len(rr) // 2]
                res["workloads"][wl][n] = {"median": med, "runs": rr}
            json.dump(res, open(OUT, "w"), indent=1)
    finally:
        for s in srvs.values(): s.stop()
    json.dump(res, open(OUT, "w"), indent=1)
    print("wrote", OUT)

if __name__ == "__main__":
    main()
