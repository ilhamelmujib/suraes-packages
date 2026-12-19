"""smtplib and the email package on the workloads of bench/README.md.
ONLY= picks a workload, ROUNDS= the rounds (best of)."""
import os, queue, smtplib, sys, threading, time
from email.message import EmailMessage

BODY_1K = "Hello Bob, this is a test message for measuring how fast mail is sent. Its text is made about a thousand characters long on purpose, so that it is the same for every client being measured. The second sentence says something else again so that it is not too uniform, but it still uses only plain ASCII letters without odd punctuation. Thank you for reading this far, and have a pleasant day with everything going smoothly. This message is repeated a few times. Hello Bob, this is a test message for measuring how fast mail is sent. Its text is made about a thousand characters long on purpose, so that it is the same for every client being measured. The second sentence says something else again so that it is not too uniform, but it still uses only plain ASCII letters without odd punctuation."
HOST, PORT = os.environ.get("SINK", "127.0.0.1:12525").rsplit(":", 1)
PORT = int(PORT)
ROUNDS = int(os.environ.get("ROUNDS", "3"))


def want(n):
    o = os.environ.get("ONLY", "")
    return o == "" or o == n


def blob(n):
    return (bytes(range(251)) * (n // 251 + 1))[:n]


def small(i):
    m = EmailMessage()
    m["From"] = "Alice <alice@example.com>"
    m["To"] = "Bob <bob@example.org>"
    m["Subject"] = f"Message {i}"
    m.set_content(BODY_1K)
    return m


def rich(i, att):
    m = EmailMessage()
    m["From"] = "Alice Smith <alice@example.com>"
    m["To"] = "Bob <bob@example.org>, Carol <carol@example.org>"
    m["Cc"] = "dave@example.org"
    m["Subject"] = f"December report \u2013 r\u00e9sum\u00e9 {i}"
    m.set_content("Hello Bob,\n\nThis month's report is attached. Caf\u00e9 \u2615 and tea \u2013 all safe.\n" + BODY_1K)
    m.add_alternative("<html><body><p>Hello <b>Bob</b>,</p><p>This month's report is attached. Caf\u00e9 \u2615 and tea \u2013 all safe.</p><p>" + BODY_1K + "</p></body></html>", subtype="html")
    m.add_attachment(att, maintype="application", subtype="pdf", filename="report.pdf")
    return m


def client():
    s = smtplib.SMTP(HOST, PORT, local_hostname="localhost", timeout=30)
    return s


def best(name, f):
    if not want(name):
        return
    b = 1e18
    for _ in range(ROUNDS):
        t = time.perf_counter()
        f()
        d = (time.perf_counter() - t) * 1000.0
        b = min(b, d)
    print(f"{name} {b:.2f}")


def main():
    att = blob(10000)
    if want("startup"):
        t = time.perf_counter()
        c = client()
        c.send_message(small(0))
        c.quit()
        print(f"startup {(time.perf_counter() - t) * 1000.0:.2f}")

    def seq_small():
        c = client()
        for i in range(5000):
            c.send_message(small(i))
        c.quit()

    def seq_rich():
        c = client()
        for i in range(2000):
            c.send_message(rich(i, att))
        c.quit()

    def pool_small():
        q = queue.Queue()
        for _ in range(8):
            q.put(client())

        def worker(w):
            for i in range(1250):
                c = q.get()
                c.send_message(small(w * 1250 + i))
                q.put(c)

        ts = [threading.Thread(target=worker, args=(w,)) for w in range(16)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        while not q.empty():
            q.get().quit()

    big = blob(10_000_000) if want("large_10mb") else b""

    def large():
        c = client()
        m = EmailMessage()
        m["From"] = "alice@example.com"
        m["To"] = "bob@example.org"
        m["Subject"] = "10 MB"
        m.set_content("attached")
        m.add_attachment(big, maintype="application", subtype="octet-stream", filename="big.bin")
        c.send_message(m)
        c.quit()

    def build_small():
        n = 0
        for i in range(100000):
            n += len(small(i).as_bytes())
        if n == 0:
            print("empty")

    def build_rich():
        n = 0
        for i in range(20000):
            n += len(rich(i, att).as_bytes())
        if n == 0:
            print("empty")

    best("seq_small_5000", seq_small)
    best("seq_rich_2000", seq_rich)
    best("pool_small_c16_20000", pool_small)
    best("large_10mb", large)
    best("build_small_100k", build_small)
    best("build_rich_20k", build_rich)


main()
