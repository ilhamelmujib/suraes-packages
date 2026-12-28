# Stands in for `suraes dap` in the tests: a program of eight lines that stands at the places it was told of.
# usage: fake_dap.py SCENARIO LOG   (SCENARIO: normal, long, panic, build, slow, trace)
import json, os, sys, time, signal

scenario, log = sys.argv[1], sys.argv[2]
inp, out = sys.stdin.buffer, sys.stdout.buffer
root, main = "", ""
wanted = {}
ids = 0
pos = 0
frames = []
stops = 0
running = False
over = False


def note(s):
    with open(log, "a") as f:
        f.write(s + "\n")


def send(m):
    b = json.dumps(m).encode()
    out.write(b"Content-Length: " + str(len(b)).encode() + b"\r\n\r\n" + b)
    out.flush()


def event(name, body=None):
    send({"type": "event", "event": name, "body": body or {}})


def answer(m, body=None, ok=True, why=""):
    r = {"type": "response", "request_seq": m["seq"], "command": m["command"], "success": ok, "body": body or {}}
    if why:
        r["message"] = why
    send(r)


def read():
    n = -1
    while True:
        line = inp.readline()
        if not line:
            return None
        line = line.strip()
        if not line:
            break
        if line.lower().startswith(b"content-length:"):
            n = int(line.split(b":")[1])
    return json.loads(inp.read(n))


def visits():
    v = [(main, i) for i in range(1, 5)]
    for p in sorted(wanted):
        if p != main:
            v += [(p, b["line"]) for b in wanted[p]]
    return v + [(main, i) for i in range(5, 9)]


def stand(reason, text=""):
    global running, stops
    running = False
    stops += 1
    body = {"reason": reason, "threadId": 1, "allThreadsStopped": False}
    if text:
        body["text"] = text
        body["description"] = "Panic"
    event("stopped", body)


def finish(code=0):
    global over
    event("output", {"category": "stdout", "output": "done\n"})
    event("exited", {"exitCode": code})
    event("terminated")


def at_here():
    path, line = visits()[pos]
    return path, line


def run():
    global pos, running, frames
    running = True
    if scenario == "long":
        return
    if scenario == "trace":
        pos = 0
        frames = [("main", main, 1)]
        stand("entry")
        return
    if scenario == "panic":
        frames = [("inner", main, 6), ("main", main, 2)]
        stand("exception", "index out of range")
        return
    v = visits()
    while True:
        pos += 1
        if pos >= len(v):
            finish()
            return
        path, line = v[pos]
        for b in wanted.get(path, []):
            if b["line"] == line:
                if b.get("condition") == "false":
                    continue
                if b.get("logMessage"):
                    event("output", {"category": "console", "output": b["logMessage"] + "\n"})
                    continue
                frames = [("inner", path, line), ("main", main, 2)]
                stand("breakpoint")
                return


# trace: `total` is one more at each of ten lines, and at lines 4 to 6 a function `add` is in between; then the program ends
PATH = [(1, 0), (2, 1), (3, 1), (4, 2), (5, 2), (6, 2), (3, 2), (4, 3), (5, 3), (6, 3), (7, 3), (8, 3)]


def trace():
    global pos, frames
    pos += 1
    if pos >= len(PATH):
        finish()
        return
    line = PATH[pos][0]
    frames = [("add", main, line), ("main", main, 3)] if 4 <= line <= 6 else [("main", main, line)]
    stand("step")


def step(how):
    global pos, frames
    if scenario == "trace":
        return trace()
    v = visits()
    if how == "stepIn":
        frames = [("helper", main, 11)] + frames
    elif how == "stepOut":
        frames = frames[1:]
        if not frames:
            frames = [("main", main, 2)]
    else:
        n, p, l = frames[0][0], frames[0][1], frames[0][2]
        frames[0] = (n, p, l + 1)
    stand("step")


def variables(ref):
    if scenario == "trace":
        line, total = PATH[pos]
        if 4 <= line <= 6:
            return [{"name": "n", "type": "Int", "value": str(line), "variablesReference": 0}] if ref == 1 else []
        return [{"name": "total", "type": "Int", "value": str(total), "variablesReference": 0}, {"name": "name", "type": "String", "value": "Dewi", "variablesReference": 0}]
    if ref == 1:
        return [{"name": "count", "type": "Int", "value": str(stops), "variablesReference": 0},
                {"name": "user", "type": "User", "value": "User", "variablesReference": 2}]
    if ref == 2:
        return [{"name": "name", "type": "String", "value": "Dewi", "variablesReference": 0},
                {"name": "address", "type": "Address", "value": "Address", "variablesReference": 3}]
    if ref == 4:
        return [{"name": "outer", "type": "Int", "value": "7", "variablesReference": 0}]
    if ref == 3:
        return [{"name": "city", "type": "String", "value": "Bandung", "variablesReference": 0}]
    return []


def handle(m):
    global root, main, ids, running, wanted, frames
    c = m["command"]
    a = m.get("arguments", {})
    note(json.dumps(m, sort_keys=True))
    if c == "initialize":
        answer(m, {"supportsConfigurationDoneRequest": True, "supportsConditionalBreakpoints": True, "supportsLogPoints": True})
    elif c == "launch":
        prog = a["program"]
        root = a["cwd"]
        main = prog if prog.endswith(".sur") else prog + "/src/main.sur"
        if scenario == "slow":
            return True
        if scenario == "build":
            event("output", {"category": "stderr", "output": "error: expected `)`, found `:`\n --> src/main.sur:3:5\n"})
            answer(m, ok=False, why="the program could not be built")
            event("terminated")
            return True
        answer(m)
        event("initialized")
    elif c == "setBreakpoints":
        path = a["source"]["path"]
        wanted[path] = a.get("breakpoints", [])
        l = []
        for b in wanted[path]:
            ids += 1
            if b["line"] > 50:
                l.append({"id": ids, "verified": False, "line": b["line"], "message": "the program cannot stop here"})
            else:
                l.append({"id": ids, "verified": True, "line": b["line"]})
        answer(m, {"breakpoints": l})
    elif c == "configurationDone":
        answer(m)
        run()
    elif c == "stackTrace":
        answer(m, {"stackFrames": [{"id": i + 1, "name": n, "source": {"path": p}, "line": l, "column": 1} for i, (n, p, l) in enumerate(frames)], "totalFrames": len(frames)})
    elif c == "scopes":
        answer(m, {"scopes": [{"name": "Variables", "variablesReference": 1 if a["frameId"] == 1 else 4}]})
    elif c == "variables":
        answer(m, {"variables": variables(a["variablesReference"])})
    elif c == "continue":
        answer(m, {"allThreadsContinued": True})
        if scenario == "panic":
            finish(101)
        else:
            run()
    elif c in ("next", "stepIn", "stepOut"):
        answer(m)
        step(c)
    elif c == "pause":
        answer(m)
        if running:
            frames = [("inner", main, 7), ("main", main, 2)]
            stand("pause")
    elif c == "disconnect":
        note("gone")
        answer(m)
        return False
    else:
        answer(m, ok=False, why="`" + c + "` is not supported")
    return True


note("pid " + str(os.getpid()))
while True:
    m = read()
    if m is None or not handle(m):
        break
note("left")
