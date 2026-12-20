#!/usr/bin/env python3
"""Benchmark driver for pkg.otel. See README.md. Standard library only.

Environment: BENCH_LOCK (a directory made with mkdir while a timed run is going; others
wait), ROUNDS (default 3), ONLY (comma list of SDKs), WORKLOADS (comma list), OUT (json
file), SINK_PORT (default 14318: the OTLP/HTTP receiver the export workload sends to).
"""
import http.server, json, os, re, socketserver, statistics, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("SINK_PORT", "14318"))
LOCK = os.environ.get("BENCH_LOCK") or os.path.join(os.environ.get("TMPDIR", "/tmp"), "otelbench.lock")
ROUNDS = int(os.environ.get("ROUNDS", "3"))
OUT = os.environ.get("OUT", os.path.join(HERE, "results.json"))

CLIENTS = {
    "suraes": [os.path.join(HERE, "suraes/build/otelbench")],
    "otel-go": [os.path.join(HERE, "go/bin/otelbench")],
    "otel-rust": [os.path.join(HERE, "rust/target/release/otelbench")],
}
WORKLOADS = ["span-off", "span-on", "span-on-par", "export-batch", "counter-add", "counter-add-attrs", "counter-par", "histogram-record"]


class Sink(http.server.BaseHTTPRequestHandler):
    """An OTLP receiver that accepts everything and counts requests and bytes."""
    requests = 0
    bytes = 0
    protocol_version = "HTTP/1.1"

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        left = n
        while left > 0:
            chunk = self.rfile.read(min(left, 1 << 20))
            if not chunk:
                break
            left -= len(chunk)
        Sink.requests += 1
        Sink.bytes += n
        self.send_response(200)
        self.send_header("Content-Type", "application/x-protobuf")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *a):
        pass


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
    """One process: its RESULT line, peak memory (MB) and CPU seconds (user + sys)."""
    env = dict(os.environ, OTLP_ENDPOINT=f"http://127.0.0.1:{PORT}")
    Sink.requests = 0
    Sink.bytes = 0
    t0 = time.time()
    p = subprocess.run(["/usr/bin/time", "-l"] + cmd + [workload], capture_output=True, text=True, env=env, timeout=600)
    wall = time.time() - t0
    if p.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)} {workload}: {p.stdout[-300:]} {p.stderr[-400:]}")
    m = re.search(r"RESULT (.*)", p.stdout)
    fields = dict(kv.split("=") for kv in m.group(1).split())
    rss = int(re.search(r"(\d+)\s+maximum resident set size", p.stderr).group(1)) / 1048576.0
    t = re.search(r"([\d.]+)\s+real\s+([\d.]+)\s+user\s+([\d.]+)\s+sys", p.stderr)
    cpu = float(t.group(2)) + float(t.group(3))
    out = {"n": int(fields["n"]), "secs": float(fields["secs"]), "rss_mb": rss, "cpu": cpu, "wall": wall,
           "sink_requests": Sink.requests, "sink_bytes": Sink.bytes}
    if "dropped" in fields:
        out["dropped"] = int(fields["dropped"])
    return out


def main():
    clients = sel("ONLY", list(CLIENTS))
    workloads = sel("WORKLOADS", WORKLOADS)
    for c in clients:
        if not os.path.exists(CLIENTS[c][0]):
            print(f"skipping {c}: {CLIENTS[c][0]} is not built", file=sys.stderr)
    clients = [c for c in clients if os.path.exists(CLIENTS[c][0])]
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Sink)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    results = {}
    take_lock()
    try:
        for w in workloads:
            for c in clients:
                runs = []
                for r in range(ROUNDS):
                    runs.append(run_once(CLIENTS[c], w))
                    x = runs[-1]
                    print(f"{w:18s} {c:10s} round {r + 1}: {x['n'] / x['secs']:14,.0f} /s  dropped={x.get('dropped', '-')}", flush=True)
                results.setdefault(w, {})[c] = runs
    finally:
        srv.shutdown()
        drop_lock()
    json.dump(results, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
