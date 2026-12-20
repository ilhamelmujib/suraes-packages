#!/usr/bin/env python3
"""Runs the workloads of bench/README.md for each Markdown library.

    python3 run.py [--runs 5] [engine] [workload]

Each (engine, workload) is a process of its own, run under /usr/bin/time -l so that its
CPU time and peak memory are known. Timed runs hold the lock directory named in
BENCH_LOCK (default: none), so benchmarks of several programs do not disturb each other.
Writes results.json and RESULTS.md.
"""
import json, os, re, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
RUST = os.path.join(HERE, "rust", "target", "release", "mdbench")
CLIENTS = {
    "suraes markdown": [os.path.join(HERE, "suraes", "build", "mdbench")],
    "goldmark (Go)": [os.path.join(HERE, "go", "gobench")],
    "pulldown-cmark (Rust)": [RUST, "pulldown-cmark"],
    "comrak (Rust)": [RUST, "comrak"],
}
WORKLOADS = ["docs", "inline", "small"]
HEADS = {
    "docs": "docs: twelve READMEs, 130 KB",
    "inline": "inline: emphasis, links, code, 146 KB",
    "small": "small: release notes, 174 B",
}


def run_once(cmd, workload):
    p = subprocess.run(["/usr/bin/time", "-l"] + cmd + [workload], capture_output=True, text=True, cwd=HERE)
    if p.returncode != 0:
        raise RuntimeError(f"{cmd} {workload}: {p.stderr[-600:]}")
    line = [l for l in p.stdout.splitlines() if "\t" in l][-1].split("\t")
    m = re.search(r"([\d.]+)\s+real\s+([\d.]+)\s+user\s+([\d.]+)\s+sys", p.stderr)
    rss = int(re.search(r"(\d+)\s+maximum resident set size", p.stderr).group(1)) / 1048576
    return {"renders": int(line[1]), "secs": float(line[2]), "bytes": int(line[5]),
            "cpu": float(m.group(2)) + float(m.group(3)), "rss": rss}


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
    try:
        out = {}
        for name, cmd in CLIENTS.items():
            if picks and name not in picks:
                continue
            out[name] = {}
            for w in WORKLOADS:
                if works and w not in works:
                    continue
                rs = [run_once(cmd, w) for _ in range(runs)]
                best = min(rs, key=lambda r: r["secs"])
                best["cpu"] = min(r["cpu"] for r in rs)
                best["rss"] = max(r["rss"] for r in rs)
                out[name][w] = best
                print(f"{name:20} {w:9} {best['secs'] * 1e9 / best['renders']:12,.0f} ns/render "
                      f"bytes {best['bytes']} cpu {best['cpu']:.2f}s rss {best['rss']:.1f}MB", flush=True)
        sizes = {}
        for name, cmd in CLIENTS.items():
            if name in out and os.path.exists(cmd[0]):
                sizes[name] = os.path.getsize(cmd[0])
        out["_sizes"] = sizes
        if not picks and not works:
            with open(os.path.join(HERE, "results.json"), "w") as f:
                json.dump(out, f, indent=1)
            report(out)
    finally:
        if lock:
            try:
                os.rmdir(lock)
            except OSError:
                pass


def mark(vals, lower=False, f=lambda v: f"{v:,.0f}"):
    good = [v for v in vals if v is not None]
    if not good:
        return None
    best = min(good) if lower else max(good)
    return ["" if v is None else (f"**{f(v)}**" if v == best else f(v)) for v in vals]


def report(res):
    sizes = res.pop("_sizes", {})
    names = list(res)
    head = "| | " + " | ".join(names) + " |\n|---|" + "---:|" * len(names)
    lines = ["# Results", "", "Best of the runs, each library in a process of its own, one thread. A render "
             "takes the Markdown text and returns the HTML as a string.", "", "## Time per render (ns, lower is better)", "", head]
    for w in WORKLOADS:
        vals = [res[n][w]["secs"] * 1e9 / res[n][w]["renders"] if w in res[n] else None for n in names]
        cs = mark(vals, lower=True)
        if cs:
            lines.append(f"| {HEADS[w]} | " + " | ".join(cs) + " |")
    lines += ["", "## Throughput (MB of Markdown a second, higher is better)", "", head]
    for w in WORKLOADS:
        size = os.path.getsize(os.path.join(HERE, "data", w + ".md"))
        vals = [size * res[n][w]["renders"] / res[n][w]["secs"] / 1e6 if w in res[n] else None for n in names]
        cs = mark(vals, f=lambda v: f"{v:,.1f}")
        if cs:
            lines.append(f"| {w} | " + " | ".join(cs) + " |")
    lines += ["", "## Bytes of HTML", "",
              "suraes and comrak write the same bytes. goldmark aligns table cells with `style=\"text-align:…\"` "
              "instead of `align`; pulldown-cmark leaves `\"` unescaped in text, writes tables without line breaks "
              "and has no extension for links without brackets.", "", head]
    for w in WORKLOADS:
        row = [str(res[n][w]["bytes"]) if w in res[n] else "" for n in names]
        lines.append(f"| {w} | " + " | ".join(row) + " |")
    lines += ["", "## CPU and memory", "", "CPU is user+sys of the whole process over the renders; memory is its "
              "peak resident size.", "", head]
    for w in WORKLOADS:
        vals = [res[n][w]["cpu"] * 1e9 / res[n][w]["renders"] if w in res[n] else None for n in names]
        cs = mark(vals, lower=True)
        if cs:
            lines.append(f"| CPU per render, {w} (ns) | " + " | ".join(cs) + " |")
    vals = [max(r["rss"] for r in res[n].values()) if res[n] else None for n in names]
    cs = mark(vals, lower=True, f=lambda v: f"{v:.1f}")
    if cs:
        lines.append("| peak memory (MB) | " + " | ".join(cs) + " |")
    row = [f"{sizes[n] / 1048576:.1f}" if n in sizes else "" for n in names]
    lines.append("| binary size (MB) | " + " | ".join(row) + " |")
    open(os.path.join(HERE, "RESULTS.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
