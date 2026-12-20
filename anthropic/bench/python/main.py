"""anthropic-python on the workloads of bench/README.md: `main.py <sync|async> <workload>`."""
import asyncio, os, sys, time
from concurrent.futures import ThreadPoolExecutor

import httpx2 as httpx
from anthropic import Anthropic, AsyncAnthropic

BASE = os.environ.get("BENCH_URL", "http://127.0.0.1:8080")
SYSTEM = "You are a benchmark."
MSGS = [{"role": "user", "content": "Say hello."}]
LIMITS = httpx.Limits(max_connections=128, max_keepalive_connections=128)


def emit(name, ops, secs, lat, check):
    lat = sorted(lat)
    p50 = lat[len(lat) // 2] if lat else 0.0
    p99 = lat[min(len(lat) - 1, len(lat) * 99 // 100)] if lat else 0.0
    print(f"{name}\t{ops}\t{secs:.6f}\t{p50 * 1e6:.0f}\t{p99 * 1e6:.0f}\t{check}")


def text(m):
    return "".join(b.text for b in m.content if b.type == "text")


def kw(model):
    return dict(model=model, max_tokens=1024, system=SYSTEM, messages=MSGS)


def tool_size(m):
    size = 0
    for b in m.content:
        if b.type == "tool_use":
            size = len(b.input["text"]) + 12
    return size


def sync_main(what):
    c = Anthropic(base_url=BASE, api_key="sk-ant-bench", max_retries=0, http_client=httpx.Client(limits=LIMITS))

    def messages(tasks, each):
        def worker(_):
            mine = []
            for _ in range(each):
                a = time.perf_counter()
                assert text(c.messages.create(**kw("bench")))
                mine.append(time.perf_counter() - a)
            return mine

        t0 = time.perf_counter()
        lats = []
        if tasks == 1:
            lats = worker(0)
        else:
            with ThreadPoolExecutor(tasks) as ex:
                for m in ex.map(worker, range(tasks)):
                    lats += m
        emit(f"msg{tasks}", tasks * each, time.perf_counter() - t0, lats, 0)

    if what == "startup":
        t0 = time.perf_counter()
        m = c.messages.create(**kw("bench"))
        emit("startup", 1, time.perf_counter() - t0, [], len(text(m)))
    elif what == "msg1":
        messages(1, 2000)
    elif what == "msg64":
        messages(64, 125)
    elif what == "stream":
        t0 = time.perf_counter()
        events = size = 0
        for ev in c.messages.create(**kw("stream-100000"), stream=True):
            if ev.type == "content_block_delta" and ev.delta.type == "text_delta":
                events += 1
                size += len(ev.delta.text)
        emit("stream", events, time.perf_counter() - t0, [], size)
    elif what == "ttft":
        lat = []
        t0 = time.perf_counter()
        for _ in range(300):
            a = time.perf_counter()
            first = True
            for ev in c.messages.create(**kw("bench"), stream=True):
                if first and ev.type == "content_block_delta" and ev.delta.type == "text_delta":
                    lat.append(time.perf_counter() - a)
                    first = False
        emit("ttft", 300, time.perf_counter() - t0, lat, 0)
    elif what == "tool":
        t0 = time.perf_counter()
        with c.messages.stream(**kw("tool-100000")) as s:
            m = s.get_final_message()
        emit("tool", 100002, time.perf_counter() - t0, [], tool_size(m))
    elif what == "batch":
        t0 = time.perf_counter()
        b = c.messages.batches.retrieve("msgbatch_50000")
        n = size = 0
        for r in c.messages.batches.results(b.id):
            if r.result.type == "succeeded":
                n += 1
                size += len(text(r.result.message))
        emit("batch", n, time.perf_counter() - t0, [], size)
    else:
        raise SystemExit("unknown workload " + what)


async def async_main(what):
    c = AsyncAnthropic(base_url=BASE, api_key="sk-ant-bench", max_retries=0, http_client=httpx.AsyncClient(limits=LIMITS))

    async def messages(tasks, each):
        async def worker():
            mine = []
            for _ in range(each):
                a = time.perf_counter()
                assert text(await c.messages.create(**kw("bench")))
                mine.append(time.perf_counter() - a)
            return mine

        t0 = time.perf_counter()
        lats = []
        for m in await asyncio.gather(*[worker() for _ in range(tasks)]):
            lats += m
        emit(f"msg{tasks}", tasks * each, time.perf_counter() - t0, lats, 0)

    if what == "startup":
        t0 = time.perf_counter()
        m = await c.messages.create(**kw("bench"))
        emit("startup", 1, time.perf_counter() - t0, [], len(text(m)))
    elif what == "msg1":
        await messages(1, 2000)
    elif what == "msg64":
        await messages(64, 125)
    elif what == "stream":
        t0 = time.perf_counter()
        events = size = 0
        async for ev in await c.messages.create(**kw("stream-100000"), stream=True):
            if ev.type == "content_block_delta" and ev.delta.type == "text_delta":
                events += 1
                size += len(ev.delta.text)
        emit("stream", events, time.perf_counter() - t0, [], size)
    elif what == "ttft":
        lat = []
        t0 = time.perf_counter()
        for _ in range(300):
            a = time.perf_counter()
            first = True
            async for ev in await c.messages.create(**kw("bench"), stream=True):
                if first and ev.type == "content_block_delta" and ev.delta.type == "text_delta":
                    lat.append(time.perf_counter() - a)
                    first = False
        emit("ttft", 300, time.perf_counter() - t0, lat, 0)
    elif what == "tool":
        t0 = time.perf_counter()
        async with c.messages.stream(**kw("tool-100000")) as s:
            m = await s.get_final_message()
        emit("tool", 100002, time.perf_counter() - t0, [], tool_size(m))
    elif what == "batch":
        t0 = time.perf_counter()
        b = await c.messages.batches.retrieve("msgbatch_50000")
        n = size = 0
        async for r in await c.messages.batches.results(b.id):
            if r.result.type == "succeeded":
                n += 1
                size += len(text(r.result.message))
        emit("batch", n, time.perf_counter() - t0, [], size)
    else:
        raise SystemExit("unknown workload " + what)


if __name__ == "__main__":
    mode, what = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "startup"
    if mode == "sync":
        sync_main(what)
    else:
        asyncio.run(async_main(what))
