"""The workloads of bench/README.md with paho-mqtt (MQTT 3.1.1 by default, MQTT_VERSION=5 for 5.0).

paho-mqtt is much slower than the others, so it runs a tenth of the messages (the rates are
per second all the same)."""
import os, sys, threading, time
import paho.mqtt.client as mqtt

host, port = (os.environ.get("MQTT_ADDR", "127.0.0.1:1883")).split(":")
port = int(port)
proto = mqtt.MQTTv5 if os.environ.get("MQTT_VERSION") == "5" else mqtt.MQTTv311
WINDOW = 1000


def result(w, n, secs, extra=""):
    print(f"RESULT workload={w} n={n} secs={secs}{extra}", flush=True)


def new(cid):
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=cid, protocol=proto)
    c.max_inflight_messages_set(WINDOW)
    c.max_queued_messages_set(0)
    return c


def connect(cid):
    c = new(cid)
    ev = threading.Event()
    c.on_connect = lambda *a: ev.set()
    if proto == mqtt.MQTTv5:
        c.connect(host, port, 60, clean_start=True)
    else:
        c.connect(host, port, 60)
    c.loop_start()
    ev.wait(30)
    return c


def stop(c):
    c.disconnect()
    c.loop_stop()


def publish(w, n, size, qos):
    n //= 10
    c = connect(f"bench-pub-{w}")
    data = b"x" * size
    start = time.perf_counter()
    last = None
    for _ in range(n):
        last = c.publish("bench/pub", data, qos=qos)
    # in order: the last one acknowledged means all are
    while c._out_messages or len(c._out_packet) > 0:
        time.sleep(0.0005)
    last.wait_for_publish(60)
    result(w, n, time.perf_counter() - start)
    stop(c)


def pubsub(w, n, size, qos):
    n //= 10
    sc = connect(f"bench-sub-{w}")
    pc = connect(f"bench-pub-{w}")
    got = [0]
    done = threading.Event()

    def on_message(_c, _u, _m):
        got[0] += 1
        if got[0] == n:
            done.set()

    sc.on_message = on_message
    sub = threading.Event()
    sc.on_subscribe = lambda *a: sub.set()
    sc.subscribe("bench/ps", qos)
    sub.wait(10)
    data = b"x" * size
    start = time.perf_counter()
    for _ in range(n):
        pc.publish("bench/ps", data, qos=qos)
    done.wait(120)
    result(w, n, time.perf_counter() - start)
    stop(sc)
    stop(pc)


def rtt(w, n, qos):
    c = connect(f"bench-rtt-{w}")
    ev = threading.Event()
    c.on_message = lambda *a: ev.set()
    sub = threading.Event()
    c.on_subscribe = lambda *a: sub.set()
    c.subscribe("bench/rtt", qos)
    sub.wait(10)
    data = b"0123456789abcdef"

    def one():
        ev.clear()
        c.publish("bench/rtt", data, qos=qos)
        ev.wait(5)

    for _ in range(1000):
        one()
    lat = []
    start = time.perf_counter()
    for _ in range(n):
        t = time.perf_counter()
        one()
        lat.append((time.perf_counter() - t) * 1e6)
    secs = time.perf_counter() - start
    lat.sort()
    mean = sum(lat) / len(lat)
    result(w, n, secs, f" p50_us={lat[len(lat) // 2]} p99_us={lat[len(lat) * 99 // 100]} mean_us={mean}")
    stop(c)


def conns(n):
    start = time.perf_counter()
    cs = []
    left = [n]
    done = threading.Event()
    lock = threading.Lock()

    def on_connect(*a):
        with lock:
            left[0] -= 1
            if left[0] == 0:
                done.set()

    for i in range(n):
        c = new(f"bench-conn-{i}")
        c.on_connect = on_connect
        if proto == mqtt.MQTTv5:
            c.connect_async(host, port, 60, clean_start=True)
        else:
            c.connect_async(host, port, 60)
        c.loop_start()
        cs.append(c)
    done.wait(120)
    result("conns", n, time.perf_counter() - start)
    time.sleep(0.5)
    for c in cs:
        c.disconnect()
    for c in cs:
        c.loop_stop()


def startup():
    t = time.perf_counter()
    c = connect("bench-startup")
    c.publish("bench/first", b"x", qos=1).wait_for_publish(10)
    result("startup", 1, time.perf_counter() - t)
    stop(c)


W = {
    "startup": startup,
    "pub-q0-small": lambda: publish("pub-q0-small", 2000000, 16, 0),
    "pub-q0-1k": lambda: publish("pub-q0-1k", 500000, 1024, 0),
    "pub-q1-small": lambda: publish("pub-q1-small", 500000, 16, 1),
    "pub-q1-1k": lambda: publish("pub-q1-1k", 200000, 1024, 1),
    "pub-q2-small": lambda: publish("pub-q2-small", 200000, 16, 2),
    "pub-q2-1k": lambda: publish("pub-q2-1k", 100000, 1024, 2),
    "pubsub-q0-small": lambda: pubsub("pubsub-q0-small", 500000, 16, 0),
    "pubsub-q0-1k": lambda: pubsub("pubsub-q0-1k", 200000, 1024, 0),
    "pubsub-q1-small": lambda: pubsub("pubsub-q1-small", 300000, 16, 1),
    "pubsub-q1-1k": lambda: pubsub("pubsub-q1-1k", 100000, 1024, 1),
    "rtt-q0": lambda: rtt("rtt-q0", 20000, 0),
    "rtt-q1": lambda: rtt("rtt-q1", 20000, 1),
    "conns": lambda: conns(1000),
}

if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "startup"
    if w not in W:
        sys.exit(f"unknown workload {w}")
    W[w]()
