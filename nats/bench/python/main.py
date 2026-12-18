"""The workloads of bench/README.md with nats-py."""
import asyncio, os, sys, time
import nats

URL = os.environ.get("NATS_URL", "nats://127.0.0.1:14222")


def result(w, n, secs, extra=""):
    print(f"RESULT workload={w} n={n} secs={secs:.6f}{extra}", flush=True)


async def publish(w, n, size):
    nc = await nats.connect(URL)
    data = b"x" * size
    start = time.perf_counter()
    for _ in range(n):
        await nc.publish("bench.pub", data)
    await nc.flush()
    result(w, n, time.perf_counter() - start)
    await nc.close()


async def pubsub(w, n, size):
    sc = await nats.connect(URL)
    pc = await nats.connect(URL)
    data = b"x" * size
    got = 0
    done = asyncio.Event()

    async def cb(msg):
        nonlocal got
        got += 1
        if got == n:
            done.set()

    await sc.subscribe("bench.ps", cb=cb, pending_msgs_limit=0, pending_bytes_limit=0)
    await sc.flush()
    start = time.perf_counter()
    for _ in range(n):
        await pc.publish("bench.ps", data)
    await pc.flush()
    await asyncio.wait_for(done.wait(), 120)
    result(w, n, time.perf_counter() - start)
    await sc.close()
    await pc.close()


async def reqrep(n):
    nc = await nats.connect(URL)
    data = b"0123456789abcdef"
    for _ in range(1000):
        await nc.request("bench.echo", data, timeout=2)
    lat = []
    start = time.perf_counter()
    for _ in range(n):
        t = time.perf_counter()
        await nc.request("bench.echo", data, timeout=2)
        lat.append((time.perf_counter() - t) * 1e6)
    secs = time.perf_counter() - start
    lat.sort()
    result("reqrep", n, secs, f" p50_us={lat[n // 2]:.1f} p99_us={lat[n * 99 // 100]:.1f} mean_us={sum(lat) / n:.1f}")
    await nc.close()


async def startup():
    t = time.perf_counter()
    nc = await nats.connect(URL)
    await nc.flush()
    result("startup", 1, time.perf_counter() - t)
    await nc.close()


w = sys.argv[1] if len(sys.argv) > 1 else "startup"
table = {
    "startup": lambda: startup(),
    "pub-small": lambda: publish(w, 1000000, 16),
    "pub-1k": lambda: publish(w, 300000, 1024),
    "pubsub-small": lambda: pubsub(w, 300000, 16),
    "pubsub-1k": lambda: pubsub(w, 100000, 1024),
    "reqrep": lambda: reqrep(20000),
}
asyncio.run(table[w]())
