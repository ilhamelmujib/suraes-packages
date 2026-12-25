#!/usr/bin/env python3
"""Writes the inputs of the benchmark to data/ (the same bytes every time).

    python3 gen.py

log.txt    10 MB of log lines
rows.json  10 MB of JSON objects, one a line
code.txt   the suraes source of this repository, up to 10 MB
nums.bin   8 MB of 64-bit numbers that grow, with noise in their low bits
msgs.json  20,000 JSON objects of about 300 bytes, one a line: each is a message of its own
*.zst      the first four, compressed with `zstd -3` (what every decoder reads)
"""
import glob, os, random, struct, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
random.seed(20261225)

PATHS = ["/api/v1/items", "/api/v1/users", "/api/v1/orders", "/health", "/login", "/static/app.js", "/search"]
AGENTS = ["Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5)", "curl/8.7.1", "okhttp/4.12.0", "Go-http-client/2.0"]
WORDS = "the of and to in is for on that by this with from at as be are was or an have not it can more".split()


def log(n):
    out, size, t = [], 0, 1766620800
    while size < n:
        t += random.randint(0, 2)
        line = "%d %s %s %s %d %dms \"%s\" req=%08x\n" % (
            t, random.choice(["INFO", "INFO", "INFO", "WARN", "ERROR"]), random.choice(["GET", "GET", "POST", "PUT"]),
            random.choice(PATHS), random.choice([200, 200, 200, 201, 304, 404, 500]), random.randint(1, 900),
            random.choice(AGENTS), random.getrandbits(32))
        out.append(line)
        size += len(line)
    return "".join(out).encode()[:n]


def row(i):
    return '{"id":%d,"user":"user-%d","email":"u%d@example.org","active":%s,"score":%.3f,"tags":["%s","%s"],"note":"%s"}\n' % (
        i, random.randint(1, 50000), random.randint(1, 50000), random.choice(["true", "false"]), random.random() * 100,
        random.choice(WORDS), random.choice(WORDS), " ".join(random.choice(WORDS) for _ in range(random.randint(8, 30))))


def rows(n):
    out, size, i = [], 0, 0
    while size < n:
        out.append(row(i))
        size += len(out[-1])
        i += 1
    return "".join(out).encode()


def code(n):
    root = os.path.dirname(os.path.dirname(HERE))
    out, size = [], 0
    for path in sorted(glob.glob(os.path.join(root, "**", "*.sur"), recursive=True)):
        if "/build/" in path or "/bench/" in path:
            continue
        with open(path, "rb") as f:
            out.append(f.read())
        size += len(out[-1])
        if size >= n:
            break
    return b"".join(out)[:n]


def nums(n):
    out, v = [], 0
    for _ in range(n // 8):
        v += random.randint(1, 1000)
        out.append(struct.pack("<q", (v << 4) | random.getrandbits(4)))
    return b"".join(out)


def main():
    files = {"log.txt": log(10_000_000), "rows.json": rows(10_000_000), "code.txt": code(10_000_000), "nums.bin": nums(8_000_000)}
    for name, data in files.items():
        with open(os.path.join(DATA, name), "wb") as f:
            f.write(data)
        subprocess.run(["zstd", "-q", "-f", "-3", "--no-check", os.path.join(DATA, name), "-o", os.path.join(DATA, name + ".zst")], check=True)
        print(name, len(data), os.path.getsize(os.path.join(DATA, name + ".zst")))
    with open(os.path.join(DATA, "msgs.json"), "wb") as f:
        f.write("".join(row(i) for i in range(20000)).encode())


if __name__ == "__main__":
    main()
