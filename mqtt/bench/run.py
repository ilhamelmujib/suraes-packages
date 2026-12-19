#!/usr/bin/env python3
"""Benchmark driver for pkg.mqtt. See README.md. Standard library only.

Environment: BROKER (the broker: rumqttd, mosquitto or nanomq, started on MQTT_PORT when none
listens there; a command line may be given as BROKER_CMD), MQTT_PORT (default 18836),
MQTT_VERSION (4 or 5), BENCH_LOCK (a directory made with mkdir while a timed run is going;
others wait), ROUNDS (default 3), ONLY (comma list of clients), WORKLOADS (comma list),
OUT (json file), VENV_PY.
"""
import json, os, re, shutil, socket, statistics, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("MQTT_PORT", "18836"))
ADDR = f"127.0.0.1:{PORT}"
VERSION = os.environ.get("MQTT_VERSION", "4")
LOCK = os.environ.get("BENCH_LOCK") or os.path.join(os.environ.get("TMPDIR", "/tmp"), "mqttbench.lock")
TIMEOUT = int(os.environ.get("RUN_TIMEOUT", "150"))
ROUNDS = int(os.environ.get("ROUNDS", "3"))
OUT = os.environ.get("OUT", os.path.join(HERE, "results.json"))
VENV_PY = os.environ.get("VENV_PY", os.path.join(HERE, "python", "venv", "bin", "python"))

CLIENTS = {
    "suraes": [os.path.join(HERE, "suraes/build/mqttbench")],
    "rumqttc": [os.path.join(HERE, "rust/target/release/mqttbench")],
    "paho.golang" if VERSION == "5" else "paho.mqtt.golang": [os.path.join(HERE, "go/bin/mqttbench")],
    "mqtt.js": ["node", os.path.join(HERE, "node/main.js")],
    "paho-mqtt": [VENV_PY, os.path.join(HERE, "python/main.py")],
}
WORKLOADS = ["startup", "pub-q0-small", "pub-q0-1k", "pub-q1-small", "pub-q1-1k", "pub-q2-small", "pub-q2-1k",
             "pubsub-q0-small", "pubsub-q0-1k", "pubsub-q1-small", "pubsub-q1-1k", "rtt-q0", "rtt-q1", "conns"]


def sel(env, names):
    v = os.environ.get(env)
    return [n for n in names if not v or n in v.split(",")]


def port_open():
    for _ in range(5):
        s = socket.socket()
        s.settimeout(1.0)
        try:
            s.connect(("127.0.0.1", PORT))
            return True
        except OSError:
            time.sleep(0.2)
        finally:
            s.close()
    return False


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
    env = dict(os.environ, MQTT_ADDR=ADDR, MQTT_VERSION=VERSION)
    t0 = time.time()
    # a hard limit: a client that hangs is killed and counted as a failure, so that it never holds the lock
    proc = subprocess.Popen(["/usr/bin/time", "-l"] + cmd + [workload], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, env=env, start_new_session=True)
    try:
        out, err = proc.communicate(timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, 9)
        proc.communicate()
        raise RuntimeError(f"{' '.join(cmd)} {workload}: no result in {TIMEOUT} s, killed")
    wall = time.time() - t0
    p = subprocess.CompletedProcess(proc.args, proc.returncode, out, err)
    if p.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)} {workload}: {p.stderr[-400:]}")
    m = re.search(r"RESULT (.*)", p.stdout)
    fields = dict(kv.split("=") for kv in m.group(1).split())
    rss = int(re.search(r"(\d+)\s+maximum resident set size", p.stderr).group(1)) / 1048576.0
    t = re.search(r"([\d.]+)\s+real\s+([\d.]+)\s+user\s+([\d.]+)\s+sys", p.stderr)
    cpu = float(t.group(2)) + float(t.group(3))
    return {"n": int(fields["n"]), "secs": float(fields["secs"]), "rss_mb": rss, "cpu": cpu, "wall": wall,
            **{k: float(v) for k, v in fields.items() if k.endswith("_us")}}


def main():
    clients = sel("ONLY", list(CLIENTS))
    workloads = sel("WORKLOADS", WORKLOADS)
    for c in clients:
        if not os.path.exists(CLIENTS[c][-1]):
            print(f"skipping {c}: {CLIENTS[c][-1]} is not built", file=sys.stderr)
    clients = [c for c in clients if os.path.exists(CLIENTS[c][-1])]
    procs = []
    results = {}
    try:
        if not port_open():
            cmd = os.environ.get("BROKER_CMD")
            if not cmd:
                sys.exit("no broker on the port: set BROKER_CMD (for example `rumqttd -c rumqttd.toml`)")
            procs.append(subprocess.Popen(cmd.split(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
            for _ in range(100):
                if port_open():
                    break
                time.sleep(0.1)
        for w in workloads:
            # each run takes the lock for itself and lets it go: others wait at most one run
            for r in range(ROUNDS):
                for c in clients:
                    take_lock()
                    try:
                        run = run_once(CLIENTS[c], w)
                    except Exception as e:
                        print(f"{w} {c} round {r + 1}: FAILED {str(e)[:300]}", flush=True)
                        continue
                    finally:
                        drop_lock()
                    results.setdefault(w, {}).setdefault(c, []).append(run)
                    print(f"{w:16s} {c:17s} round {r + 1}: {run['n'] / run['secs']:12.0f} /s", flush=True)
            # written after every workload, so that a run stopped half-way keeps what it measured
            json.dump(results, open(OUT, "w"), indent=1)
    finally:
        for p in procs:
            p.terminate()
        for p in procs:
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                p.kill()
    json.dump(results, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
