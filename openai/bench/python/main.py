"""openai-python on the workloads of bench/README.md: `main.py <sync|async> <workload>`."""
import asyncio, os, sys, time
from concurrent.futures import ThreadPoolExecutor

import httpx2 as httpx
from openai import AsyncOpenAI, OpenAI

BASE = os.environ.get("BENCH_URL", "http://127.0.0.1:8080/v1")
MSGS = [{"role": "system", "content": "You are a benchmark."}, {"role": "user", "content": "Say hello."}]
LIMITS = httpx.Limits(max_connections=128, max_keepalive_connections=128)


def emit(name, ops, secs, lat, check):
    lat = sorted(lat)
    p50 = lat[len(lat) // 2] if lat else 0.0
    p99 = lat[min(len(lat) - 1, len(lat) * 99 // 100)] if lat else 0.0
    print(f"{name}\t{ops}\t{secs:.6f}\t{p50 * 1e6:.0f}\t{p99 * 1e6:.0f}\t{check}")


# For `embedb` the SDK is left to choose: it asks for base64 itself and decodes it.
def sync_main(what):
    c = OpenAI(base_url=BASE, api_key="sk-bench", max_retries=0, http_client=httpx.Client(limits=LIMITS))

    def one(model="bench"):
        return c.chat.completions.create(model=model, messages=MSGS, temperature=0.7, max_tokens=64)

    def chat(tasks, each):
        lats = []

        def worker(_):
            mine = []
            for _ in range(each):
                a = time.perf_counter()
                r = one()
                assert r.choices[0].message.content
                mine.append(time.perf_counter() - a)
            return mine

        t0 = time.perf_counter()
        if tasks == 1:
            lats = worker(0)
        else:
            with ThreadPoolExecutor(tasks) as ex:
                for m in ex.map(worker, range(tasks)):
                    lats += m
        emit(f"chat{tasks}", tasks * each, time.perf_counter() - t0, lats, 0)

    if what == "startup":
        t0 = time.perf_counter()
        r = one()
        emit("startup", 1, time.perf_counter() - t0, [], len(r.choices[0].message.content))
    elif what == "chat1":
        chat(1, 2000)
    elif what == "chat64":
        chat(64, 125)
    elif what == "stream":
        t0 = time.perf_counter()
        events = size = 0
        for ch in c.chat.completions.create(model="stream-100000", messages=MSGS, temperature=0.7, max_tokens=64, stream=True):
            for choice in ch.choices:
                t = choice.delta.content
                if t:
                    size += len(t)
                    events += 1
        emit("stream", events, time.perf_counter() - t0, [], size)
    elif what == "ttft":
        lat, size = [], 0
        t0 = time.perf_counter()
        for _ in range(300):
            a = time.perf_counter()
            first = True
            for ch in c.chat.completions.create(model="stream-20", messages=MSGS, temperature=0.7, max_tokens=64, stream=True):
                for choice in ch.choices:
                    t = choice.delta.content
                    if t:
                        if first:
                            lat.append(time.perf_counter() - a)
                            first = False
                        size += len(t)
        emit("ttft", 300, time.perf_counter() - t0, lat, size)
    elif what in ("embedf", "embedb"):
        t0 = time.perf_counter()
        s = 0.0
        for _ in range(3):
            r = c.embeddings.create(model="embed-2048-1536", input=["hello"], **({} if what == "embedb" else {"encoding_format": "float"}))
            for e in r.data:
                s += e.embedding[0] + e.embedding[-1]
        emit(what, 3, time.perf_counter() - t0, [], int(s * 1e6))
    else:
        raise SystemExit("unknown workload " + what)


async def async_main(what):
    c = AsyncOpenAI(base_url=BASE, api_key="sk-bench", max_retries=0, http_client=httpx.AsyncClient(limits=LIMITS))

    async def one(model="bench"):
        return await c.chat.completions.create(model=model, messages=MSGS, temperature=0.7, max_tokens=64)

    async def chat(tasks, each):
        async def worker():
            mine = []
            for _ in range(each):
                a = time.perf_counter()
                r = await one()
                assert r.choices[0].message.content
                mine.append(time.perf_counter() - a)
            return mine

        t0 = time.perf_counter()
        lats = []
        for m in await asyncio.gather(*[worker() for _ in range(tasks)]):
            lats += m
        emit(f"chat{tasks}", tasks * each, time.perf_counter() - t0, lats, 0)

    if what == "startup":
        t0 = time.perf_counter()
        r = await one()
        emit("startup", 1, time.perf_counter() - t0, [], len(r.choices[0].message.content))
    elif what == "chat1":
        await chat(1, 2000)
    elif what == "chat64":
        await chat(64, 125)
    elif what == "stream":
        t0 = time.perf_counter()
        events = size = 0
        s = await c.chat.completions.create(model="stream-100000", messages=MSGS, temperature=0.7, max_tokens=64, stream=True)
        async for ch in s:
            for choice in ch.choices:
                t = choice.delta.content
                if t:
                    size += len(t)
                    events += 1
        emit("stream", events, time.perf_counter() - t0, [], size)
    elif what == "ttft":
        lat, size = [], 0
        t0 = time.perf_counter()
        for _ in range(300):
            a = time.perf_counter()
            first = True
            s = await c.chat.completions.create(model="stream-20", messages=MSGS, temperature=0.7, max_tokens=64, stream=True)
            async for ch in s:
                for choice in ch.choices:
                    t = choice.delta.content
                    if t:
                        if first:
                            lat.append(time.perf_counter() - a)
                            first = False
                        size += len(t)
        emit("ttft", 300, time.perf_counter() - t0, lat, size)
    elif what in ("embedf", "embedb"):
        t0 = time.perf_counter()
        s = 0.0
        for _ in range(3):
            r = await c.embeddings.create(model="embed-2048-1536", input=["hello"], **({} if what == "embedb" else {"encoding_format": "float"}))
            for e in r.data:
                s += e.embedding[0] + e.embedding[-1]
        emit(what, 3, time.perf_counter() - t0, [], int(s * 1e6))
    else:
        raise SystemExit("unknown workload " + what)


if __name__ == "__main__":
    mode, what = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "startup"
    if mode == "sync":
        sync_main(what)
    else:
        asyncio.run(async_main(what))
