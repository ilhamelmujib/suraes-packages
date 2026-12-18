#!/usr/bin/env python3
"""Runs the workloads of bench/README.md for each library and writes results.json and RESULTS.md.

    python3 run.py [--runs 5] [--readme] [client…] [workload…]

Each (client, workload) is a process of its own, run under /usr/bin/time -l so that its CPU
time and peak memory are known; the number of operations is the same for every client.
Timed runs hold the lock directory named in BENCH_LOCK (default: none) so that benchmarks of
several programs do not disturb each other. `--readme` also fills the table between the
`<!-- bench:start -->` and `<!-- bench:end -->` lines of ../README.md.
"""
import json, os, re, signal, shutil, statistics, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = os.path.join(HERE, "keys")
PY = os.environ.get("BENCH_PYTHON") or sys.executable
CLIENTS = {
    "suraes": [os.path.join(HERE, "suraes", "build", "jwtbench")],
    "suraes 0.3.0": [os.path.join(HERE, "suraes", "build-0.3.0", "jwtbench")],
    "jsonwebtoken (Rust)": [os.path.join(HERE, "rust", "target", "release", "jwtbench")],
    "golang-jwt v5 (Go)": [os.path.join(HERE, "go", "gobench")],
    "jose (Node)": ["node", os.path.join(HERE, "node", "main.js"), "jose"],
    "jsonwebtoken (Node)": ["node", os.path.join(HERE, "node", "main.js"), "jsonwebtoken"],
    "PyJWT (Python)": [PY, os.path.join(HERE, "python", "main.py")],
}
# (workload, label, operations, what one operation is)
WORKLOADS = [
    ("hs256_sign", "HS256 sign", 100000),
    ("hs256_verify", "HS256 verify", 100000),
    ("hs256_decode", "decode + validate typed claims (HS256; exp, iss, aud, sub)", 100000),
    ("rs256_sign", "RS256 sign (2048-bit)", 300),
    ("rs256_verify", "RS256 verify", 3000),
    ("ps256_sign", "PS256 sign", 300),
    ("ps256_verify", "PS256 verify", 3000),
    ("es256_sign", "ES256 sign", 300),
    ("es256_verify", "ES256 verify", 300),
    ("jwks", "JWKS parse (3 RSA + 3 EC keys, ready to verify with)", 300),
]
NAMES = [w[0] for w in WORKLOADS]


def run_once(cmd, workload, n, env):
    env = dict(env, BENCH_N=str(n), BENCH_KEYS=KEYS)
    t0 = time.time()
    p = subprocess.run(["/usr/bin/time", "-l"] + cmd + [workload], env=env, capture_output=True, text=True, cwd=HERE)
    if p.returncode != 0:
        raise RuntimeError(f"{cmd} {workload}: {p.stderr[-500:]}")
    line = [l for l in p.stdout.splitlines() if "\t" in l][-1].split("\t")
    secs = float(line[2]) if workload != "startup" else 0.0
    m = re.search(r"([\d.]+)\s+real\s+([\d.]+)\s+user\s+([\d.]+)\s+sys", p.stderr)
    cpu = float(m.group(2)) + float(m.group(3))
    rss = int(re.search(r"(\d+)\s+maximum resident set size", p.stderr).group(1)) / 1048576
    return {"ops": int(line[1]) if workload != "startup" else 1, "secs": secs, "cpu": cpu, "rss": rss, "wall": float(m.group(1))}


def acquire(lock):
    while True:
        try:
            os.mkdir(lock)
            return
        except FileExistsError:
            time.sleep(15)


def main():
    runs = 5
    if "--runs" in sys.argv:
        runs = int(sys.argv[sys.argv.index("--runs") + 1])
    pick_clients = [a for a in sys.argv[1:] if a in CLIENTS]
    pick_work = [a for a in sys.argv[1:] if a in NAMES or a == "startup"]
    clients = {k: v for k, v in CLIENTS.items() if (not pick_clients or k in pick_clients) and os.path.exists(v[-1] if len(v) == 1 else v[1])}
    env = dict(os.environ)
    lock = os.environ.get("BENCH_LOCK")
    if lock:
        acquire(lock)
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, lambda *_: (shutil.rmtree(lock, ignore_errors=True), sys.exit(1)))
    results = {}
    try:
        for name, cmd in clients.items():
            results[name] = {}
            work = [("startup", "start", 1)] + WORKLOADS
            for w, _, n in work:
                if pick_work and w not in pick_work:
                    continue
                best = None
                rs = []
                for _ in range(runs if w != "startup" else max(runs, 15)):
                    r = run_once(cmd, w, n, env)
                    rs.append(r)
                    if w == "startup":
                        score = -r["wall"]
                    else:
                        score = r["ops"] / r["secs"]
                    if best is None or score > best[0]:
                        best = (score, r)
                results[name][w] = best[1] | {"all": [round(x["ops"] / x["secs"], 1) if x["secs"] else None for x in rs]}
                print(name, w, "start %.1f ms" % (best[1]["wall"] * 1000) if w == "startup" else "%.0f ops/s" % best[0], flush=True)
    finally:
        if lock:
            shutil.rmtree(lock, ignore_errors=True)
    json.dump(results, open(os.path.join(HERE, "results.json"), "w"), indent=1)
    write_md(results)
    if "--readme" in sys.argv:
        patch_readme(results)


def fmt(v):
    if v >= 100:
        return f"{v:,.0f}"
    if v >= 10:
        return f"{v:,.1f}"
    return f"{v:,.2f}"


def table(results, rows, cell, better):
    names = list(results)
    out = ["| Workload | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
    for row in rows:
        w, label = row[0], row[1]
        vals = {n: cell(results[n].get(w)) for n in names}
        have = {n: v for n, v in vals.items() if v is not None}
        if not have:
            continue
        top = (max if better == "high" else min)(have.values())
        cells = []
        for n in names:
            v = vals[n]
            cells.append("-" if v is None else ("**" + fmt(v) + "**" if v == top else fmt(v)))
        out.append(f"| {label} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def write_md(results):
    ops = lambda r: None if r is None or not r["secs"] else r["ops"] / r["secs"]
    start = {n: (r.get("startup") or {}).get("wall") for n, r in results.items()}
    base = {n: (r.get("startup") or {}).get("cpu", 0.0) for n, r in results.items()}
    cpu = lambda n: (lambda r: None if r is None or not r["secs"] else max(r["cpu"] - base[n], 0.0) / r["ops"] * 1e6)
    rows = [(w, l) for w, l, _ in WORKLOADS]
    md = ["# Results", "", "Best of the runs; the libraries and the key files are on one machine (Apple M5, macOS). One process per run.", ""]
    md += ["## Operations per second (higher is better)", ""]
    t1 = table(results, rows, lambda r: ops(r), "high")
    md.append(t1)
    md += ["", "Start: process start to the first token signed and checked (ms, lower is better): " + ", ".join(f"{n} {start[n]*1000:.1f}" for n in results if start[n]), ""]
    md += ["## CPU time per operation (µs, user + sys of the process minus its own start-up run; lower is better)", ""]
    md.append("| Workload | " + " | ".join(results) + " |")
    md.append("|---|" + "---:|" * len(results))
    for w, l in rows:
        cells = []
        vals = {n: cpu(n)(results[n].get(w)) for n in results}
        have = [v for v in vals.values() if v is not None]
        top = min(have) if have else None
        for n in results:
            v = vals[n]
            cells.append("-" if v is None else ("**" + fmt(v) + "**" if v == top else fmt(v)))
        md.append(f"| {l} | " + " | ".join(cells) + " |")
    md += ["", "## Peak memory (MB, lower is better)", ""]
    md.append("| | " + " | ".join(results) + " |")
    md.append("|---|" + "---:|" * len(results))
    for label, pick in (("smallest workload", min), ("largest workload", max)):
        md.append(f"| {label} | " + " | ".join(fmt(pick(x["rss"] for x in r.values())) for r in results.values()) + " |")
    open(os.path.join(HERE, "RESULTS.md"), "w").write("\n".join(md) + "\n")


def patch_readme(results):
    p = os.path.join(HERE, "..", "README.md")
    text = open(p).read()
    a, b = text.index("<!-- bench:start -->"), text.index("<!-- bench:end -->")
    body = open(os.path.join(HERE, "RESULTS.md")).read().split("## CPU time")[0].split("## Operations per second (higher is better)")[1].strip()
    open(p, "w").write(text[:a] + "<!-- bench:start -->\n\n" + body + "\n\n" + text[b:])


if __name__ == "__main__":
    main()
