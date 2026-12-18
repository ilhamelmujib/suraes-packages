#!/usr/bin/env python3
"""Runs the workloads of bench/README.md for each client against one S3 server.

    S3_ENDPOINT=http://127.0.0.1:19000 S3_ACCESS_KEY=… S3_SECRET_KEY=… python3 run.py [--runs 5]

Each (client, workload) is a process of its own, run under /usr/bin/time -l so that
its CPU time and peak memory are known. Timed runs hold the lock directory named in
BENCH_LOCK (default: none), so benchmarks of several programs do not disturb each other.
Writes results.json and RESULTS.md.
"""
import json, os, re, shutil, signal, statistics, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
CLIENTS = {
    "suraes": [os.path.join(HERE, "suraes", "build", "s3bench")],
    "aws-sdk-go-v2": [os.path.join(HERE, "gobench"), "aws"],
    "minio-go": [os.path.join(HERE, "gobench"), "minio"],
    "aws-sdk-s3 (Rust)": [os.path.join(HERE, "rust", "target", "release", "s3bench")],
}
if os.path.exists(os.path.join(HERE, "python", "main.py")) and shutil.which("python3"):
    try:
        import boto3  # noqa: F401
        CLIENTS["boto3"] = [sys.executable, os.path.join(HERE, "python", "main.py")]
    except ImportError:
        pass
WORKLOADS = ["startup", "put1", "get1", "put32", "get32", "upload", "download", "list"]
BIG = 100 * 1000 * 1000


def run_once(cmd, workload, env):
    p = subprocess.run(["/usr/bin/time", "-l"] + cmd + [workload], env=env, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"{cmd} {workload}: {p.stderr[-400:]}")
    line = [l for l in p.stdout.splitlines() if "\t" in l][-1].split("\t")
    secs = float(line[2])
    ops = int(line[1])
    m = re.search(r"([\d.]+)\s+real\s+([\d.]+)\s+user\s+([\d.]+)\s+sys", p.stderr)
    cpu = float(m.group(2)) + float(m.group(3))
    rss = int(re.search(r"(\d+)\s+maximum resident set size", p.stderr).group(1)) / 1048576
    wall = float(m.group(1))
    return {"ops": ops, "secs": secs, "cpu": cpu, "rss": rss, "wall": wall}


def main():
    runs = 5
    if "--runs" in sys.argv:
        runs = int(sys.argv[sys.argv.index("--runs") + 1])
    pick_clients = [a for a in sys.argv[1:] if a in CLIENTS]
    pick_work = [a for a in sys.argv[1:] if a in WORKLOADS]
    work = tempfile.mkdtemp(prefix="s3bench-")
    env = dict(os.environ, BENCH_DIR=work, BENCH_OUT=work, BENCH_FILE=os.path.join(work, "big.bin"))
    lock = os.environ.get("BENCH_LOCK")
    if lock:
        while True:
            try:
                os.mkdir(lock)
                break
            except FileExistsError:
                time.sleep(5)
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, lambda *a: sys.exit(1))
    try:
        with open(env["BENCH_FILE"], "wb") as f:
            f.write(os.urandom(BIG))
        subprocess.run(CLIENTS["suraes"] + ["prep"], env=env, check=True)
        out = {}
        for name, cmd in CLIENTS.items():
            if pick_clients and name not in pick_clients:
                continue
            out[name] = {}
            for w in WORKLOADS:
                if pick_work and w not in pick_work:
                    continue
                n = 3 if w in ("upload", "download") else runs
                rs = [run_once(cmd, w, env) for _ in range(n)]
                best = min(rs, key=lambda r: r["secs"])
                best["cpu"] = min(r["cpu"] for r in rs)
                best["rss"] = max(r["rss"] for r in rs)
                out[name][w] = best
                print(f"{name:20} {w:9} {best['ops'] / best['secs']:10.1f}/s {best['secs']:8.3f}s cpu {best['cpu']:.2f}s rss {best['rss']:.0f}MB", flush=True)
        if not pick_clients and not pick_work:
            with open(os.path.join(HERE, "results.json"), "w") as f:
                json.dump(out, f, indent=1)
            report(out)
    finally:
        shutil.rmtree(work, ignore_errors=True)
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
        return r["secs"] * 1000
    if w in ("upload", "download"):
        return BIG / 1e6 / r["secs"]
    return r["ops"] / r["secs"]


def report(res):
    names = list(res)
    base = res[names[0]].get("startup", {}).get("cpu", 0.0)
    lines = ["# Results", "", "Best of the runs; the server, the client and the files are on one machine.", ""]
    heads = {
        "startup": "start: process start to first PUT+GET (ms, lower is better)",
        "put1": "PUT 4 KB, 1 task (ops/s)", "get1": "GET 4 KB, 1 task (ops/s)",
        "put32": "PUT 4 KB, 32 tasks (ops/s)", "get32": "GET 4 KB, 32 tasks (ops/s)",
        "upload": "upload 100 MB file, multipart (MB/s)", "download": "download 100 MB to a file (MB/s)",
        "list": "list 2,000 keys (keys/s)",
    }
    lines.append("| Workload | " + " | ".join(names) + " |")
    lines.append("|---|" + "---:|" * len(names))
    for w in WORKLOADS:
        vals = [cell(res, n, w) for n in names]
        good = [v for v in vals if v is not None]
        if not good:
            continue
        best = min(good) if w == "startup" else max(good)
        cs = []
        for v in vals:
            if v is None:
                cs.append("")
            else:
                s = f"{v:,.1f}" if v < 1000 else f"{v:,.0f}"
                cs.append(f"**{s}**" if v == best else s)
        lines.append(f"| {heads[w]} | " + " | ".join(cs) + " |")
    lines += ["", "## CPU time per operation (ms, lower is better) and peak memory", "",
              "CPU is user+sys of the whole process minus its own `startup` run; memory is the peak resident size.", "",
              "| Workload | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
    for w in ["put1", "get1", "put32", "get32", "upload", "download", "list"]:
        row = []
        vals = []
        for n in names:
            r = res[n].get(w)
            c0 = res[n].get("startup", {}).get("cpu", 0.0)
            vals.append(None if not r else max(r["cpu"] - c0, 0.0) * 1000 / r["ops"] if w not in ("upload", "download") else max(r["cpu"] - c0, 0.0) * 1000)
        good = [v for v in vals if v is not None]
        for v in vals:
            s = "" if v is None else (f"{v:.3f}" if v < 10 else f"{v:,.0f}")
            row.append(f"**{s}**" if v is not None and v == min(good) else s)
        unit = " (ms per run)" if w in ("upload", "download") else ""
        lines.append(f"| {heads[w].split(' (')[0]}{unit} | " + " | ".join(row) + " |")
    row = []
    vals = [max(res[n].get(w, {}).get("rss", 0) for w in WORKLOADS) for n in names]
    for n in names:
        mem = {w: res[n][w]["rss"] for w in WORKLOADS if w in res[n]}
        row.append(f"{min(mem.values()):.0f} / {max(mem.values()):.0f}")
    lines.append("| peak memory, MB (smallest / largest workload) | " + " | ".join(row) + " |")
    open(os.path.join(HERE, "RESULTS.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
