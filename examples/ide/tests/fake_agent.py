#!/usr/bin/env python3
"""A stand-in for a coding agent, for the IDE's tests. It speaks the Agent Client Protocol (version 1, a line of
JSON for each message, over stdin and stdout), with the standard library only.

    fake_agent.py FLAGS LOGFILE

FLAGS is a comma separated list: "plain" for none, or any of
  auth      session/new wants a sign-in first (error -32000); `authenticate` with "login" lets it
  modes     it offers modes (the older way), and config   it offers options to choose (with groups)
  mute      it never answers `initialize`
  crashnew  it ends in the middle of `session/new`, with a complaint
  junk      it writes lines that are no messages, a very long one among them
  loads     it goes on with conversations of before: it tells again what was said in them
  sees      it takes pictures
  stubborn  it does not end when it is told to

Everything it hears is written to LOGFILE, with its process number and that of the children it starts.

What the user says to it are commands, separated by ";" (a "\\n" in a text is a line end):
  say TEXT | think TEXT | plan | write PATH TEXT | append PATH TEXT | line1 PATH TEXT | delete PATH
  ask TITLE        asks permission to run a command, and says what came of it
  slow N           works for N seconds, and stops when asked to
  deaf N           works for N seconds, whatever it is asked
  never            does not answer this prompt, ever
  crash            ends at once with code 3
  child            starts a program that sleeps, as `npx` does
  hidden | link    says something that is not to be believed
"""
import json
import os
import signal
import subprocess
import sys
import threading
import time

flags = set((sys.argv[1] if len(sys.argv) > 1 else "plain").split(","))
logfile = open(sys.argv[2], "a", buffering=1) if len(sys.argv) > 2 else None
lock = threading.Lock()
cancelled = threading.Event()
inbox = []
inbox_ready = threading.Condition()
answers = {}
answered = threading.Condition()
eof = threading.Event()
signed_in = False
session = "s1"
mode = "ask"
model = "fast"


def log(text):
    if logfile:
        logfile.write(text + "\n")


def out(message):
    with lock:
        sys.stdout.write(json.dumps(message) + "\n")
        sys.stdout.flush()


def reply(i, result):
    out({"jsonrpc": "2.0", "id": i, "result": result})


def fail(i, code, text):
    out({"jsonrpc": "2.0", "id": i, "error": {"code": code, "message": text}})


def update(body):
    out({"jsonrpc": "2.0", "method": "session/update", "params": {"sessionId": session, "update": body}})


def reader():
    for line in sys.stdin:
        try:
            m = json.loads(line)
        except ValueError:
            continue
        log("in " + json.dumps(m, sort_keys=True))
        if m.get("method") == "session/cancel":
            cancelled.set()
        elif "method" not in m and "id" in m:
            with answered:
                answers[m["id"]] = m
                answered.notify_all()
        else:
            with inbox_ready:
                inbox.append(m)
                inbox_ready.notify_all()
    eof.set()
    with inbox_ready:
        inbox_ready.notify_all()
    with answered:
        answered.notify_all()


def options():
    return [
        {
            "id": "model", "name": "Model", "type": "select", "currentValue": model,
            "options": [
                {"group": "g", "name": "All", "options": [{"value": "fast", "name": "Fast"}, {"value": "deep", "name": "Deep"}]}
            ],
        }
    ]


def modes():
    return {"currentModeId": mode, "availableModes": [{"id": "ask", "name": "Ask"}, {"id": "code", "name": "Code"}]}


def junk():
    if "junk" in flags:
        with lock:
            sys.stdout.write("npm warn deprecated something@1.0.0\n{not json at all\n" + "x" * 200000 + "\n")
            sys.stdout.flush()


tool_number = 0


def tool(title, kind, status, **more):
    global tool_number
    tool_number += 1
    body = {"sessionUpdate": "tool_call", "toolCallId": "call_%d" % tool_number, "title": title, "kind": kind, "status": status}
    body.update(more)
    update(body)
    return body["toolCallId"]


def done(call, status="completed", **more):
    body = {"sessionUpdate": "tool_call_update", "toolCallId": call, "status": status}
    body.update(more)
    update(body)


def say(text, key="agent_message_chunk"):
    half = len(text) // 2
    for piece in (text[:half], text[half:]):
        if piece:
            update({"sessionUpdate": key, "content": {"type": "text", "text": piece}})


def path_of(name):
    return os.path.join(os.getcwd(), name)


def wait_answer(i):
    with answered:
        while i not in answers and not eof.is_set():
            answered.wait(0.2)
    return answers.get(i)


def text_of(raw):
    return raw.replace("\\n", "\n")


def command(step):
    word, _, rest = step.strip().partition(" ")
    if word == "say":
        say(text_of(rest))
    elif word == "think":
        say(text_of(rest), "agent_thought_chunk")
    elif word == "plan":
        update({"sessionUpdate": "plan", "entries": [
            {"content": "Look", "priority": "high", "status": "completed"},
            {"content": "Change", "priority": "high", "status": "in_progress"},
            {"content": "Test", "priority": "low", "status": "pending"}]})
    elif word in ("write", "append", "line1", "delete"):
        name, _, text = rest.partition(" ")
        call = tool("Edit " + name, "delete" if word == "delete" else "edit", "pending", locations=[{"path": path_of(name), "line": 1}])
        done(call, "in_progress")
        p = path_of(name)
        if word == "write":
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w").write(text_of(text))
        elif word == "append":
            open(p, "a").write(text_of(text))
        elif word == "line1":
            lines = open(p).read().split("\n")
            lines[0] = text_of(text)
            open(p, "w").write("\n".join(lines))
        else:
            os.remove(p)
        done(call, "completed", content=[{"type": "diff", "path": p, "oldText": None, "newText": "x"}])
    elif word == "ask":
        call = tool(rest, "execute", "pending", rawInput={"command": "rm -rf build"})
        rid = "perm-%d" % tool_number
        out({"jsonrpc": "2.0", "id": rid, "method": "session/request_permission", "params": {
            "sessionId": session,
            "toolCall": {"toolCallId": call, "title": rest, "kind": "execute", "status": "pending", "rawInput": {"command": "rm -rf build"}},
            "options": [
                {"optionId": "yes", "name": "Allow once", "kind": "allow_once"},
                {"optionId": "no", "name": "Reject", "kind": "reject_once"}]}})
        got = wait_answer(rid)
        outcome = ((got or {}).get("result") or {}).get("outcome") or {}
        if outcome.get("outcome") == "selected" and outcome.get("optionId") == "yes":
            open(path_of("allowed.txt"), "w").write("yes\n")
            done(call, "completed", content=[{"type": "content", "content": {"type": "text", "text": "it ran"}}])
            say("allowed")
        elif outcome.get("outcome") == "selected":
            done(call, "failed")
            say("not allowed")
        else:
            done(call, "failed")
            say("no answer: %s" % json.dumps(outcome))
    elif word in ("slow", "deaf"):
        end = time.time() + float(rest or "1")
        while time.time() < end:
            if word == "slow" and cancelled.is_set():
                return "cancelled"
            time.sleep(0.05)
    elif word == "never":
        while True:
            time.sleep(1)
    elif word == "crash":
        sys.stderr.write("boom: it broke\n")
        sys.stderr.flush()
        os._exit(3)
    elif word == "child":
        c = subprocess.Popen(["sleep", "300"])
        log("child %d" % c.pid)
    elif word == "hidden":
        say("fine \u202e evil \u200b and \x1b[31mred")
    elif word == "link":
        say("[docs](https://example.com/x) [mine](src/main.sur) [sneaky](file:///etc/passwd) [up](../../etc/hosts) [js](javascript:alert(1))")
    return None


def handle(m):
    global signed_in, mode, model
    method, i = m.get("method"), m.get("id")
    junk()
    if method == "initialize":
        if "mute" in flags:
            while True:
                time.sleep(1)
        ways = [{"id": "login", "name": "Log in", "type": "agent"}, {"id": "term", "name": "In a terminal", "type": "terminal"}] if "auth" in flags else []
        can = {"loadSession": "loads" in flags, "promptCapabilities": {"image": "sees" in flags}}
        reply(i, {"protocolVersion": 1, "agentCapabilities": can, "authMethods": ways})
    elif method == "authenticate":
        signed_in = True
        reply(i, {})
    elif method == "session/new":
        log("cwd " + os.getcwd())
        if "crashnew" in flags:
            sys.stderr.write("cannot start: no key\n")
            sys.stderr.flush()
            os._exit(2)
        if "auth" in flags and not signed_in:
            fail(i, -32000, "Authentication required")
            return
        result = {"sessionId": session}
        if "modes" in flags:
            result["modes"] = modes()
        if "config" in flags:
            result["configOptions"] = options()
        reply(i, result)
    elif method == "session/load":
        log("cwd " + os.getcwd())
        if m["params"]["sessionId"] != session:
            fail(i, -32602, "no such conversation")
            return
        say("say what was", "user_message_chunk")
        update({"sessionUpdate": "user_message_chunk", "content": {"type": "text", "text": "Wrong in the project now, as the editor sees it:\n\nx"}})
        say("what was")
        reply(i, None)
    elif method == "session/set_mode":
        mode = m["params"]["modeId"]
        reply(i, {})
    elif method == "session/set_config_option":
        model = m["params"]["value"]
        reply(i, {"configOptions": options()})
    elif method == "session/prompt":
        cancelled.clear()
        blocks = m["params"]["prompt"]
        text = blocks[0].get("text", "")
        reason = "end_turn"
        for step in text.split(";"):
            if command(step) == "cancelled" or cancelled.is_set():
                reason = "cancelled"
                break
        reply(i, {"stopReason": reason})
    elif i is not None:
        fail(i, -32601, "unknown " + str(method))


def main():
    log("pid %d" % os.getpid())
    if "stubborn" in flags:
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
    threading.Thread(target=reader, daemon=True).start()
    while True:
        with inbox_ready:
            while not inbox and not eof.is_set():
                inbox_ready.wait(0.2)
            if not inbox:
                return
            m = inbox.pop(0)
        handle(m)


main()
