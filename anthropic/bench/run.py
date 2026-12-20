#!/usr/bin/env python3
"""Runs the workloads of bench/README.md for each client against the mock server in mock/.

    python3 run.py [--runs 5] [client] [workload]

Each (client, workload) is a process of its own, run under /usr/bin/time -l so that its
CPU time and peak memory are known. The mock (mock/mock) is started here, on a free port.
Timed runs hold the lock directory named in BENCH_LOCK (default: none), so benchmarks of
several programs do not disturb each other. Writes results.json and RESULTS.md.
"""
import json, os, re, shutil, signal, statistics, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = os.environ.get("BENCH_PYTHON", sys.executable)
CLIENTS = {
    "suraes": [os.path.join(HERE, "suraes", "build", "anthropicbench")],
    "anthropic-sdk-go": [os.path.join(HERE, "go", "gobench")],
    "anthropic (Rust)": [os.path.join(HERE, "rust", "target", "release", "anthropicbench")],
    "anthropic-python (sync)": [PY, os.path.join(HERE, "python", "main.py"), "sync"],
    "anthropic-python (async)": [PY, os.path.join(HERE, "python", "main.py"), "async"],
    "anthropic-sdk-typescript": ["node", os.path.join(HERE, "node", "main.mjs")],
}
WORKLOADS = ["startup", "msg1", "msg64", "stream", "ttft", "tool", "batch"]
HEADS = {
    "startup": "start: process start to exit after one message (ms, lower is better)",
    "msg1": "message request, 1 at a time (requests/s)",
    "msg64": "message request, 64 at a time (requests/s)",
    "stream": "stream of 100,000 text deltas (events/s parsed)",
    "ttft": "time to first text delta, 20-event stream (µs, lower is better)",
    "tool": "streamed tool call, 100,000 input_json_delta events joined (events/s)",
    "batch": "batch results, 50,000 JSONL lines (lines/s)",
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
    mock = subprocess.Popen([os.path.join(HERE, "mock", "mock")], stdout=subprocess.PIPE, text=True)
    try:
        addr = mock.stdout.readline().strip()
        env = dict(os.environ, BENCH_URL=f"http://{addr}")
        out = {}
        checks = {}
        for name, cmd in CLIENTS.items():
            if picks and name not in picks:
                continue
            out[name] = {}
            for w in WORKLOADS:
                if works and w not in works:
                    continue
                n = 3 if w in ("stream", "tool", "batch") else (max(runs, 15) if w == "startup" else runs)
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
            if len(vals) > 1 and w not in ("startup",):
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
        mock.terminate()
        mock.wait()
        if lock:
            try:
                os.rmdir(lock)
            except OSError:
                pass


def cell(res, name, w):
    r = res.get(name, {}).get(w)
    if not r:
        return None
    if w == "startup":
        return r["wall"] * 1000
    if w == "ttft":
        return r["p50"]
    return r["ops"] / r["secs"]


LOWER = {"startup", "ttft"}


def fmt(v):
    return f"{v:,.1f}" if v < 100 else f"{v:,.0f}"


def report(res):
    sizes = res.pop("_sizes", {})
    names = list(res)
    lines = ["# Results", "", "Best of the runs; the mock server, the client and its process are on one machine (loopback).", ""]
    lines.append("| Workload | " + " | ".join(names) + " |")
    lines.append("|---|" + "---:|" * len(names))
    for w in WORKLOADS:
        vals = [cell(res, n, w) for n in names]
        good = [v for v in vals if v is not None]
        if not good:
            continue
        best = min(good) if w in LOWER else max(good)
        cs = [("" if v is None else (f"**{fmt(v)}**" if v == best else fmt(v))) for v in vals]
        lines.append(f"| {HEADS[w]} | " + " | ".join(cs) + " |")
    lines += ["", "## Latency of a message request, 1 at a time and 64 at a time (µs)", "",
              "| | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
    for w, label in (("msg1", "p50, 1 at a time"), ("msg1", "p99, 1 at a time"), ("msg64", "p50, 64 at a time"), ("msg64", "p99, 64 at a time")):
        key = "p50" if "p50" in label else "p99"
        vals = [res[n].get(w, {}).get(key) for n in names]
        good = [v for v in vals if v is not None]
        best = min(good)
        lines.append(f"| {label} | " + " | ".join(f"**{fmt(v)}**" if v == best else fmt(v) for v in vals) + " |")
    lines += ["", "## CPU time per request (ms, lower is better) and peak memory", "",
              "CPU is user+sys of the whole process minus its own `startup` run, per request or event; memory is the peak resident size.", "",
              "| Workload | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
    for w in ["msg1", "msg64", "stream", "tool", "batch"]:
        vals = []
        for n in names:
            r = res[n].get(w)
            c0 = res[n].get("startup", {}).get("cpu", 0.0)
            vals.append(None if not r else max(r["cpu"] - c0, 0.0) * 1000 / r["ops"])
        good = [v for v in vals if v is not None]
        label = {"msg1": "message request, 1 at a time", "msg64": "message request, 64 at a time", "stream": "stream event", "tool": "tool input event", "batch": "batch result line"}[w]
        row = []
        for v in vals:
            s = "" if v is None else (f"{v:.4f}" if v < 1 else f"{v:,.1f}")
            row.append(f"**{s}**" if v is not None and v == min(good) else s)
        lines.append(f"| {label} | " + " | ".join(row) + " |")
    for w, label in (("msg64", "peak memory, messages 64 at a time (MB)"), ("stream", "peak memory, stream (MB)"), ("tool", "peak memory, tool call (MB)"), ("batch", "peak memory, batch results (MB)")):
        vals = [res[n].get(w, {}).get("rss") for n in names]
        good = [v for v in vals if v is not None]
        lines.append(f"| {label} | " + " | ".join(f"**{v:.0f}**" if v == min(good) else f"{v:.0f}" for v in vals) + " |")
    row = []
    for n in names:
        row.append(f"{sizes[n] / 1048576:.1f}" if n in sizes else "interpreter")
    lines.append("| binary size (MB) | " + " | ".join(row) + " |")
    open(os.path.join(HERE, "RESULTS.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
