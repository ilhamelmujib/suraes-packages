#!/usr/bin/env python3
"""Times hot reload by speaking MCP to `app mcp` on its standard input.

    driver.py <app> <project> [reloads]

Drives the headless agent host like a coding agent does: initialize, then edit the app's
`src/main.sur` (a comment, so the code still means the same) and call `reload` for each edit,
timing each call. Prints one line:

    reload_ms  median p99 n

and the raw times on the second line, so a human can see whether one edit was slow.
"""
import json
import subprocess
import sys
import time


def request(proc, replies, i, method, params=None, timeout=300):
    msg = {"jsonrpc": "2.0", "id": i, "method": method}
    if params is not None:
        msg["params"] = params
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()
    deadline = time.time() + timeout
    while time.time() < deadline:
        if i in replies:
            return replies.pop(i)
        line = proc.stdout.readline()
        if not line:
            raise RuntimeError("the host closed its stdout")
        r = json.loads(line)
        if "id" in r and r["id"] is not None:
            replies[r["id"]] = r
    raise RuntimeError(f"no answer to {method} in {timeout}s")


def main():
    app, project = sys.argv[1], sys.argv[2]
    reloads = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    source = open(f"{project}/src/main.sur").read()

    proc = subprocess.Popen(
        [app, "mcp", "--project", project],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=None,
        text=True,
    )
    replies = {}
    try:
        r = request(proc, replies, 1, "initialize", {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "bench", "version": "0"},
        })
        if "error" in r:
            raise RuntimeError(r["error"])
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        proc.stdin.flush()

        times = []
        for i in range(reloads):
            with open(f"{project}/src/main.sur", "w") as f:
                f.write(f"// reload bench {i}\n" + source)
            t0 = time.monotonic()
            r = request(proc, replies, 10 + i, "tools/call", {"name": "reload", "arguments": {}})
            t = (time.monotonic() - t0) * 1000
            if "error" in r:
                raise RuntimeError(r["error"])
            # the tool answers with the compiler's errors when it does not build
            if r.get("result", {}).get("isError"):
                raise RuntimeError(f"reload did not build: {r['result']}")
            times.append(t)
            print(f"reload {i + 1}: {t:.0f} ms", file=sys.stderr)

        times.sort()
        p99 = times[min(len(times) - 1, int((len(times) - 1) * 0.99))]
        print(f"reload_ms {times[len(times) // 2]:.0f} {p99:.0f} {len(times)}")
        print(" ".join(f"{t:.0f}" for t in times))
    finally:
        proc.stdin.close()
        proc.terminate()
        proc.wait()


if __name__ == "__main__":
    main()
