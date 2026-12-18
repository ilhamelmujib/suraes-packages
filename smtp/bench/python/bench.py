"""smtplib and the email package on the workloads of bench/README.md.
ONLY= picks a workload, ROUNDS= the rounds (best of)."""
import os, queue, smtplib, sys, threading, time
from email.message import EmailMessage

BODY_1K = "Halo Budi, ini adalah pesan percobaan untuk mengukur kecepatan pengiriman surel. Isinya sengaja dibuat kira-kira seribu karakter agar sama untuk setiap klien yang diukur. Baris kedua berisi kalimat yang lain lagi supaya tidak terlalu seragam, tetapi tetap hanya huruf ASCII biasa tanpa tanda baca yang aneh. Terima kasih sudah membaca sampai di sini, semoga harimu menyenangkan dan lancar dalam segala urusan. Pesan ini diulang beberapa kali. Halo Budi, ini adalah pesan percobaan untuk mengukur kecepatan pengiriman surel. Isinya sengaja dibuat kira-kira seribu karakter agar sama untuk setiap klien yang diukur. Baris kedua berisi kalimat yang lain lagi supaya tidak terlalu seragam, tetapi tetap hanya huruf ASCII biasa tanpa tanda baca yang aneh. Terima kasih sudah membaca sampai di sini, semoga harimu menyenangkan dan lancar dalam segala urusan."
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
    m["From"] = "Ani <ani@example.com>"
    m["To"] = "Budi <budi@example.org>"
    m["Subject"] = f"Message {i}"
    m.set_content(BODY_1K)
    return m


def rich(i, att):
    m = EmailMessage()
    m["From"] = "Ani Putri <ani@example.com>"
    m["To"] = "Budi <budi@example.org>, Citra <citra@example.org>"
    m["Cc"] = "dewi@example.org"
    m["Subject"] = f"Laporan bulan Desember \u2013 r\u00e9sum\u00e9 {i}"
    m.set_content("Halo Budi,\n\nLaporan bulan ini ada di lampiran. Caf\u00e9 \u2615 dan teh \u2013 semuanya aman.\n" + BODY_1K)
    m.add_alternative("<html><body><p>Halo <b>Budi</b>,</p><p>Laporan bulan ini ada di lampiran. Caf\u00e9 \u2615 dan teh \u2013 semuanya aman.</p><p>" + BODY_1K + "</p></body></html>", subtype="html")
    m.add_attachment(att, maintype="application", subtype="pdf", filename="laporan.pdf")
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
        m["From"] = "ani@example.com"
        m["To"] = "budi@example.org"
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
