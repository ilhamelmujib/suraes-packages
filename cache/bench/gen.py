#!/usr/bin/env python3
"""Writes the key files every client reads (little-endian int64), the same for all:

    data/read.bin   2^21 keys, Zipf (s = 0.99) over 100,000 keys: the read and mixed workloads
    data/trace.bin  4,000,000 keys, Zipf (s = 0.99) over 1,000,000 keys: hit ratio and writes

Seeded, so every run makes the same files.
"""
import bisect, os, random, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def zipf(n, s, count, rng):
    cdf, acc = [], 0.0
    for r in range(1, n + 1):
        acc += 1.0 / r ** s
        cdf.append(acc)
    out = []
    for _ in range(count):
        out.append(bisect.bisect_left(cdf, rng.random() * acc))
    return out


def write(name, ks):
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    with open(os.path.join(HERE, "data", name), "wb") as f:
        f.write(struct.pack(f"<{len(ks)}q", *ks))


def main():
    rng = random.Random(20261220)
    if not os.path.exists(os.path.join(HERE, "data", "read.bin")) or "--force" in sys.argv:
        write("read.bin", zipf(100_000, 0.99, 1 << 21, rng))
        write("trace.bin", zipf(1_000_000, 0.99, 4_000_000, rng))


if __name__ == "__main__":
    main()
