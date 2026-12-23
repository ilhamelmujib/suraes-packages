#!/usr/bin/env python3
"""Reloads the todo example many times, changing what it shows and the shape of a type that
`ui`'s generic functions hold, and checks each reload.

    soak.py <app> <project> [reloads]

Each edit changes the title and the fields of `Todo`, which `signal` and lists keep: the new
code must show the new title and the new field. At the end a host started afresh on the same
code must show the same screen. Prints the memory of the host (its footprint, macOS) after
every tenth reload.
"""
import re
import subprocess
import sys

from driver import request

SHAPES = [
    ("", '"plain"'),
    ("    public note: String = \"a note\"\n", 't.note'),
    ("    public a: Double = 1.5\n    public b: [Int] = [1, 2, 3]\n", '"{t.a} {t.b.count}"'),
]


def variant(source, k):
    fields, shown = SHAPES[k % len(SHAPES)]
    s = source.replace("class Todo {\n", "class Todo {\n" + fields)
    s = s.replace('text("Todos (', f'text("Version {k} (')
    s = s.replace("text(t.title,", f"text(t.title + \" / \" + {shown},")
    assert s.count(f"Version {k} ") == 1 and shown in s
    return s


def start(app, project):
    p = subprocess.Popen([app, "mcp", "--project", project], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    replies = {}
    request(p, replies, 1, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                          "clientInfo": {"name": "soak", "version": "0"}})
    p.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
    p.stdin.flush()
    return p, replies


def call(p, replies, i, name, args=None):
    r = request(p, replies, i, "tools/call", {"name": name, "arguments": args or {}})
    text = r["result"]["content"][0]["text"]
    if r["result"].get("isError"):
        raise RuntimeError(text)
    return text


def footprint(pid):
    """Megabytes of the host, which runs below the app tool."""
    todo, last = [pid], pid
    while todo:
        last = todo.pop()
        out = subprocess.run(["pgrep", "-P", str(last)], capture_output=True, text=True).stdout
        todo += [int(x) for x in out.split()]
    out = subprocess.run(["footprint", str(last)], capture_output=True, text=True).stdout
    m = re.search(r"Footprint: ([\d.]+) (KB|MB|GB)", out)
    return float(m[1]) * {"KB": 1 / 1024, "MB": 1, "GB": 1024}[m[2]] if m else 0


def main():
    app, project = sys.argv[1], sys.argv[2]
    reloads = int(sys.argv[3]) if len(sys.argv) > 3 else 50
    path = f"{project}/src/main.sur"
    source = open(path).read()
    p, replies = start(app, project)
    try:
        print(f"footprint_mb 0 {footprint(p.pid):.1f}")
        for k in range(1, reloads + 1):
            open(path, "w").write(variant(source, k))
            shown = call(p, replies, 100 + k, "reload")
            want = {0: "plain", 1: "a note", 2: "1.5 3"}[k % 3]
            if f"Version {k} " not in shown or want not in shown:
                sys.exit(f"reload {k} shows:\n{shown}")
            if k % 10 == 0:
                print(f"footprint_mb {k} {footprint(p.pid):.1f}", flush=True)
        last = call(p, replies, 9000, "screen")
    finally:
        p.stdin.close()
        p.terminate()
        p.wait()
    p, replies = start(app, project)
    try:
        fresh = call(p, replies, 9001, "screen")
    finally:
        p.stdin.close()
        p.terminate()
        p.wait()
    if last != fresh:
        sys.exit(f"after {reloads} reloads:\n{last}\na fresh build:\n{fresh}")
    print(f"ok: {reloads} reloads, the same screen as a fresh build")


if __name__ == "__main__":
    main()
