#!/usr/bin/env python3
"""Writes the benchmark tables of ../README.md from a results file of run.py.

Usage: python3 readme_table.py results.json [../README.md]

The tables go between the lines `<!-- bench:start -->` and `<!-- bench:end -->`; the
text around them is written by hand.
"""
import json
import sys

NAMES = {
    "suraes": "suraes<br><sub>pkg.web</sub>",
    "actix": "Rust<br><sub>actix-web</sub>",
    "axum": "Rust<br><sub>axum</sub>",
    "go-fiber": "Go<br><sub>Fiber</sub>",
    "go-nethttp": "Go<br><sub>net/http</sub>",
    "node-fastify": "JavaScript<br><sub>Fastify</sub>",
    "py-fastapi": "Python<br><sub>FastAPI</sub>",
}
WORKLOADS = [
    ("plaintext", "plaintext: `GET /plaintext`"),
    ("json", "json: a struct as JSON"),
    ("param", "param: `GET /users/:id`"),
    ("post-echo", "post-echo: JSON in, JSON out"),
    ("pipelined", "pipelined: 16 requests per write"),
    ("conn512", "conn512: 512 connections"),
]


def rps(v):
    return f"{v / 1e6:.2f}M" if v >= 1e6 else f"{v / 1e3:.0f}k"


def table(d, key, fmt, best_low):
    servers = [s for s in NAMES if any(s in d["workloads"].get(w, {}) for w, _ in WORKLOADS)]
    out = ["| Workload | " + " | ".join(NAMES[s] for s in servers) + " |",
           "|---|" + "---|" * len(servers)]
    for w, label in WORKLOADS:
        row = d["workloads"].get(w)
        if not row:
            continue
        vals = {s: row[s]["median"][key] for s in servers if s in row}
        best = (min if best_low else max)(vals.values())
        cells = []
        for s in servers:
            if s not in vals:
                cells.append("—")
                continue
            c = fmt(vals[s])
            cells.append(f"**{c}**" if vals[s] == best else c)
        out.append(f"| {label} | " + " | ".join(cells) + " |")
    return "\n".join(out), servers


def main():
    d = json.load(open(sys.argv[1]))
    readme = sys.argv[2] if len(sys.argv) > 2 else "../README.md"
    req, servers = table(d, "rps", rps, False)
    p99, _ = table(d, "lat_p99_ms", lambda v: f"{v:.2f}", True)
    cpu, _ = table(d, "cpu_us_per_req", lambda v: f"{v:.1f}", True)
    sv = d["servers"]
    mem = ["| | " + " | ".join(NAMES[s] for s in servers) + " |", "|---|" + "---|" * len(servers)]
    for label, f in [
        ("binary (MB)", lambda x: f"{x['binary_bytes'] / 1e6:.2f}" if x.get("binary_bytes") else "—"),
        ("start to first answer (ms)", lambda x: f"{x['startup_ms']:.1f}"),
        ("memory idle / 512 connections (MB)", lambda x: f"{x['idle_rss_kb'] / 1024:.1f} / {x['peak_rss_kb'] / 1024:.1f}"),
    ]:
        mem.append(f"| {label} | " + " | ".join(f(sv[s]) for s in servers) + " |")
    block = "\n\n".join([
        "Requests per second (median of 3 rounds of 10 s; higher is better):",
        req,
        "Latency, 99th percentile (ms; lower is better):",
        p99,
        "Server CPU per request (µs, user and system time of all its threads; lower is better):",
        cpu,
        "\n".join(mem),
    ])
    text = open(readme).read()
    a = text.index("<!-- bench:start -->") + len("<!-- bench:start -->")
    b = text.index("<!-- bench:end -->")
    open(readme, "w").write(text[:a] + "\n" + block + "\n" + text[b:])


if __name__ == "__main__":
    main()
