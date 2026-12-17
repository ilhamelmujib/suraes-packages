"""redis-py with hiredis on the workloads of bench/README.md."""
import os
import time

import redis


def best(name, body):
    fastest = float("inf")
    for _ in range(5):
        t = time.perf_counter()
        body()
        fastest = min(fastest, time.perf_counter() - t)
    print(f"{name} {fastest * 1000:.1f}", flush=True)


host, port = (os.environ.get("REDIS_ADDR") or "127.0.0.1:6379").rsplit(":", 1)
db = redis.Redis(host=host, port=int(port), decode_responses=True)
raw = redis.Redis(host=host, port=int(port))
db.flushdb()
value = "0123456789abcdef"
v32 = value * 2
keys = [f"m{i}" for i in range(1000)]
db.mset({k: v32 for k in keys})
db.set("big", b"x" * 1048576)
db.hset("h", mapping={f"f{i}": f"value {i}" for i in range(100)})
db.rpush("l", *[f"item {i}" for i in range(1000)])


def set_():
    for i in range(20000):
        db.set(f"k{i % 100}", value)


def get():
    for i in range(20000):
        assert db.get(f"k{i % 100}") is not None


def mget():
    for _ in range(200):
        assert len(db.mget(keys)) == 1000


def pipeline():
    for _ in range(10):
        p = db.pipeline(transaction=False)
        for _ in range(10000):
            p.incr("counter")
        assert len(p.execute()) == 10000


def big():
    for _ in range(200):
        assert len(raw.get("big")) == 1048576


def hgetall():
    for _ in range(2000):
        assert len(db.hgetall("h")) == 100


def lrange():
    for _ in range(1000):
        assert len(db.lrange("l", 0, -1)) == 1000


for name, f in [("set", set_), ("get", get), ("mget", mget), ("pipeline", pipeline), ("big", big), ("hgetall", hgetall), ("lrange", lrange)]:
    best(name, f)
