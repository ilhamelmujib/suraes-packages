#!/usr/bin/env python3
"""Runs the gRPC benchmarks: suraes against grpc-go and tonic (Rust).

Servers: helloworld.Greeter under the load of ghz, as grpc_bench measures it (50
connections, 1,000 calls at once, a 100-byte name), on one CPU and on every core.
Clients: unary calls from many tasks over one connection, and a server stream, each
against the same grpc-go server. Every result is the median of RUNS runs; results.json is
written after each workload.

Needs: go, cargo, protoc, ghz (go install github.com/bojand/ghz/cmd/ghz@latest), and
suraes on PATH (or SURAES=path). Build first with ./build.sh.

    python3 run.py [workload…]      # default: all of them
"""
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = int(os.environ.get("RUNS", "3"))
SECS = int(os.environ.get("SECS", "15"))
GHZ = os.environ.get("GHZ") or shutil.which("ghz") or "ghz"
PROTO = os.path.join(HERE, "proto", "helloworld.proto")
ADDR = "127.0.0.1:50090"
OUT = os.path.join(HERE, "results.json")

SURAES = os.path.join(HERE, "suraes", "build", "bench")
GO = os.path.join(HERE, "go", "bin", "bench")
RUST = os.path.join(HERE, "rust", "target", "release", "tonic-bench")

# name → (command, extra environment)
SERVERS_1CPU = {
    "suraes": ([SURAES, "server", ADDR], {"SURAES_WORKERS": "1"}),
    "tonic": ([RUST, "server", ADDR], {}),
    "grpc-go": ([GO, "server", ADDR], {"GOMAXPROCS": "1"}),
}
SERVERS_ALL = {
    "suraes": ([SURAES, "server", ADDR], {}),
    "tonic": ([RUST, "server", ADDR, "mt"], {}),
    "grpc-go": ([GO, "server", ADDR], {}),
}
CLIENTS = {"suraes": SURAES, "tonic": RUST, "grpc-go": GO}


def wait_port(addr, timeout=10.0):
    import socket
    host, port = addr.rsplit(":", 1)
    end = time.time() + timeout
    while time.time() < end:
        try:
            socket.create_connection((host, int(port)), timeout=0.2).close()
            return
        except OSError:
            time.sleep(0.05)
    raise RuntimeError("the server did not start on " + addr)


def ps(pid, field):
    out = subprocess.run(["ps", "-o", field + "=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    return out


def cpu_seconds(text):
    # ps time: [[dd-]hh:]mm:ss.cc
    parts = text.replace("-", ":").split(":")
    secs = 0.0
    for p in parts:
        secs = secs * 60 + float(p)
    return secs


def port_open(addr):
    import socket
    host, port = addr.rsplit(":", 1)
    try:
        socket.create_connection((host, int(port)), timeout=0.2).close()
        return True
    except OSError:
        return False


def start(cmd, env):
    if port_open(ADDR):
        raise RuntimeError("something already listens on " + ADDR + ": the numbers would be its")
    e = dict(os.environ)
    e.update(env)
    p = subprocess.Popen(cmd, env=e, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    wait_port(ADDR)
    if p.poll() is not None:
        raise RuntimeError(" ".join(cmd) + " exited at start")
    return p


def stop(p):
    p.terminate()
    try:
        p.wait(5)
    except subprocess.TimeoutExpired:
        p.kill()
        p.wait()


def server_run(cmd, env):
    """One ghz run: requests per second, latency (ms), server CPU seconds and memory."""
    p = start(cmd, env)
    try:
        time.sleep(0.5)
        cpu0 = cpu_seconds(ps(p.pid, "time"))
        r = subprocess.run([GHZ, "--insecure", "--proto", PROTO, "--call", "helloworld.Greeter.SayHello",
                            "-d", json.dumps({"name": "x" * 100}), "--connections", "50", "-c", "1000",
                            "-z", "%ds" % SECS, "--format", "json", ADDR], capture_output=True, text=True)
        cpu = cpu_seconds(ps(p.pid, "time")) - cpu0
        rss = int(ps(p.pid, "rss") or 0) / 1024
    finally:
        stop(p)
    d = json.loads(r.stdout)
    lat = {x["percentage"]: x["latency"] / 1e6 for x in d["latencyDistribution"]}
    codes = d.get("statusCodeDistribution", {})
    ok = codes.get("OK", 0)
    return {"rps": ok / (d["total"] / 1e9), "p50_ms": lat[50], "p99_ms": lat[99],
            "cpu_us_per_call": cpu / ok * 1e6, "rss_mb": rss}


def timed(cmd, env=None):
    """Runs a client under /usr/bin/time: its JSON line, CPU seconds and peak memory."""
    e = dict(os.environ)
    e.update(env or {})
    r = subprocess.run(["/usr/bin/time", "-l"] + cmd, capture_output=True, text=True, env=e)
    if r.returncode != 0:
        # what the program said, before the resource lines of `time -l`
        said = re.split(r"\n\s+[\d.]+ real", r.stderr)[0]
        raise RuntimeError(" ".join(cmd) + ": " + said[-400:])
    d = json.loads(r.stdout.strip().splitlines()[-1])
    m = re.search(r"([\d.]+) real\s+([\d.]+) user\s+([\d.]+) sys", r.stderr)
    rss = re.search(r"(\d+)\s+maximum resident set size", r.stderr)
    d["cpu_s"] = float(m.group(2)) + float(m.group(3))
    d["rss_mb"] = int(rss.group(1)) / 1048576
    return d


def median(rows):
    return {k: statistics.median(r[k] for r in rows) for k in rows[0]}


def runs(name, lang, one):
    """RUNS runs of `one()`, as their median; a run that fails (a client the server
    turns away, say) makes the cell {"failed": reason} and the next one goes on."""
    rows = []
    for i in range(RUNS):
        try:
            rows.append(one())
        except Exception as e:  # noqa: BLE001 - the reason is the result
            print("  %s %s run %d FAILED: %s" % (name, lang, i + 1, e), flush=True)
            return {"failed": str(e)[-300:]}
        print("  %s %s run %d: %s" % (name, lang, i + 1, rows[-1]), flush=True)
    return median(rows)


def servers(name, table, results):
    results[name] = {}
    for lang, (cmd, env) in table.items():
        rows = []
        for i in range(RUNS):
            rows.append(server_run(cmd, env))
            print("  %s %s run %d: %s" % (name, lang, i + 1, rows[-1]), flush=True)
        results[name][lang] = median(rows)


def clients(name, args, results):
    results[name] = {}
    p = start([GO, "server", ADDR], {})
    try:
        for lang, binary in CLIENTS.items():
            results[name][lang] = runs(name, lang, lambda: timed([binary] + args))
    finally:
        stop(p)


def streams_from(name, args, results):
    """The server side of a stream: each client language's own client is not the point,
    so the grpc-go client receives from each server."""
    results[name] = {}
    for lang, (cmd, env) in SERVERS_ALL.items():
        p = start(cmd, env)
        try:
            results[name][lang] = runs(name, lang, lambda: timed([GO] + args))
        finally:
            stop(p)


WORKLOADS = {
    "server-1cpu": lambda r: servers("server-1cpu", SERVERS_1CPU, r),
    "server-all": lambda r: servers("server-all", SERVERS_ALL, r),
    "client-unary": lambda r: clients("client-unary", ["client", ADDR, "100", "300000", "100"], r),
    "client-stream": lambda r: clients("client-stream", ["stream", ADDR, "2000000", "100"], r),
    "client-stream-1k": lambda r: clients("client-stream-1k", ["stream", ADDR, "500000", "1024"], r),
    "server-stream": lambda r: streams_from("server-stream", ["stream", ADDR, "2000000", "100"], r),
}


def main():
    names = sys.argv[1:] or list(WORKLOADS)
    results = {}
    if os.path.exists(OUT):
        results = json.load(open(OUT))
    for n in names:
        print(n, flush=True)
        WORKLOADS[n](results)
        json.dump(results, open(OUT, "w"), indent=1)
    print(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
