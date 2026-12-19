#!/usr/bin/env python3
"""pika benchmark client. Usage: bench.py <workload> <count> <size>

publish / consume / rpc use BlockingConnection. `confirm` uses SelectConnection, because
BlockingChannel can only wait for each confirm in turn (no window of in-flight messages).
"""
import os
import sys
import time

import warnings

warnings.filterwarnings("ignore", category=DeprecationWarning)
import pika  # noqa: E402

QUEUE = "bench.q"
URL = os.environ.get("AMQP_URL", "amqp://guest:guest@127.0.0.1:35672/%2f")


def out(n, secs, p50=0, p99=0):
    print("ok msgs=%d secs=%.4f rate=%.0f p50_us=%d p99_us=%d" % (n, secs, n / secs, p50, p99))


def blocking():
    conn = pika.BlockingConnection(pika.URLParameters(URL))
    return conn, conn.channel()


def declare(ch, name, purge=True):
    ch.queue_declare(queue=name, durable=True)
    if purge:
        ch.queue_purge(queue=name)


def publish(count, body):
    conn, ch = blocking()
    declare(ch, QUEUE)
    pub = ch.basic_publish
    t = time.perf_counter()
    for _ in range(count):
        pub("", QUEUE, body)
    ch.queue_declare(queue=QUEUE, passive=True)
    out(count, time.perf_counter() - t)
    conn.close()


def confirm(count, body):
    conn, ch = blocking()
    declare(ch, QUEUE)
    conn.close()
    state = {"pub": 0, "acked": 0, "t": 0.0}
    window = 1000

    def pump(ch):
        while state["pub"] < count and state["pub"] - state["acked"] < window:
            ch.basic_publish("", QUEUE, body)
            state["pub"] += 1

    def on_ack(frame):
        m = frame.method
        if isinstance(m, pika.spec.Basic.Nack):
            raise RuntimeError("nack")
        if m.multiple:
            state["acked"] = m.delivery_tag
        else:
            state["acked"] += 1
        if state["acked"] >= count:
            state["end"] = time.perf_counter()
            c.close()
        else:
            pump(state["ch"])

    def on_channel(ch):
        state["ch"] = ch
        ch.confirm_delivery(on_ack, callback=on_select)

    def on_select(_frame):
        state["t"] = time.perf_counter()
        pump(state["ch"])

    def on_open(c_):
        c_.channel(on_open_callback=on_channel)

    c = pika.SelectConnection(pika.URLParameters(URL), on_open_callback=on_open,
                              on_close_callback=lambda c_, e: c_.ioloop.stop())
    c.ioloop.start()
    out(count, state["end"] - state["t"])


def consume(count, auto):
    conn, ch = blocking()
    if not auto:
        ch.basic_qos(prefetch_count=1000)
    st = {"n": 0}

    def cb(ch_, method, props, body):
        st["n"] += 1
        n = st["n"]
        if not auto and (n % 100 == 0 or n == count):
            ch_.basic_ack(method.delivery_tag, multiple=True)
        if n == count:
            ch_.stop_consuming()

    t = time.perf_counter()
    ch.basic_consume(QUEUE, cb, auto_ack=auto)
    ch.start_consuming()
    out(st["n"], time.perf_counter() - t)
    conn.close()


def rpc(count, body):
    conn, ch = blocking()
    rch = conn.channel()
    declare(rch, "bench.rpc")

    def respond(c_, method, props, b):
        c_.basic_publish("", props.reply_to, b, pika.BasicProperties(correlation_id=props.correlation_id))

    rch.basic_consume("bench.rpc", respond, auto_ack=True)
    got = []
    ch.basic_consume("amq.rabbitmq.reply-to", lambda c_, m, p, b: got.append(1), auto_ack=True)
    lat = []
    t = time.perf_counter()
    for i in range(count):
        s = time.perf_counter()
        ch.basic_publish("", "bench.rpc", body,
                         pika.BasicProperties(reply_to="amq.rabbitmq.reply-to", correlation_id=str(i)))
        while not got:
            conn.process_data_events(time_limit=None)
        got.clear()
        lat.append(time.perf_counter() - s)
    el = time.perf_counter() - t
    lat.sort()
    out(count, el, int(lat[len(lat) // 2] * 1e6), int(lat[len(lat) * 99 // 100] * 1e6))
    conn.close()


def startup():
    t = time.perf_counter()
    conn, ch = blocking()
    ch.queue_declare(queue=QUEUE, durable=True)
    conn.close()
    out(1, time.perf_counter() - t)


def main():
    w = sys.argv[1]
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    body = b"x" * size
    if w == "publish":
        publish(count, body)
    elif w == "confirm":
        confirm(count, body)
    elif w == "consume":
        consume(count, False)
    elif w == "consume-auto":
        consume(count, True)
    elif w == "rpc":
        rpc(count, body)
    elif w == "startup":
        startup()
    else:
        sys.exit("unknown workload " + w)


if __name__ == "__main__":
    main()
