#!/usr/bin/env python3
"""Turns results.txt (client workload ms cpu_ms rss_mb wall_ms, per round) into tables."""
import sys, statistics
from collections import defaultdict

rows = defaultdict(list)
for line in open(sys.argv[1] if len(sys.argv) > 1 else "results.txt"):
    p = line.split()
    if len(p) != 6:
        continue
    rows[(p[0], p[1])].append([float(x) for x in p[2:]])

def med(c, w, i):
    v = rows.get((c, w))
    return statistics.median(r[i] for r in v) if v else None

clients = ["suraes", "rust-image", "rust-zune", "go", "pillow", "c-stb", "sharp"]
names = {"suraes": "suraes", "rust-image": "Rust<br><sub>image-rs</sub>", "rust-zune": "Rust<br><sub>zune</sub>", "go": "Go<br><sub>image</sub>",
         "pillow": "Python<br><sub>Pillow</sub>", "c-stb": "C<br><sub>stb_image</sub>", "sharp": "Node<br><sub>sharp</sub>"}
pure = ["rust-image", "rust-zune", "go", "pillow"]   # the libraries the goal names
workloads = []
for (c, w) in rows:
    if w not in workloads:
        workloads.append(w)
order = ["png_decode_photo1080", "png_decode_photo4k", "png_decode_screen1080", "png_decode_screen4k", "jpeg_decode_photo1080",
         "jpeg_decode_photo4k", "jpeg_decode_photo1080_444", "jpeg_decode_screen1080", "png_encode_photo1080", "png_encode_photo4k",
         "png_encode_screen1080", "jpeg_encode_photo1080", "jpeg_encode_photo4k", "resize_4k_thumb", "totensor_224"]
workloads = [w for w in order if w in workloads]

def fmt(x):
    if x is None: return "–"
    return "%.2f" % x if x < 10 else "%.1f" % x if x < 100 else "%.0f" % x

def table(metric, title, ws, scale=1.0):
    print(title)
    print()
    print("| workload | " + " | ".join(names[c] for c in clients) + " |")
    print("|---|" + "---:|" * len(clients))
    for w in ws:
        vals = [med(c, w, metric) for c in clients]
        vals = [None if v is None else v * scale for v in vals]
        best = min(v for v in vals if v is not None)
        cells = [("**%s**" % fmt(v) if v == best else fmt(v)) for v in vals]
        print("| %s | %s |" % (w, " | ".join(cells)))
    print()

table(0, "## Time (milliseconds, lower is better)", workloads)
print("## suraes against each library (above 1: suraes is faster)\n")
print("| workload | " + " | ".join(names[c] for c in clients if c != "suraes") + " |")
print("|---|" + "---:|" * (len(clients) - 1))
for w in workloads:
    s = med("suraes", w, 0)
    cells = []
    for c in clients:
        if c == "suraes": continue
        o = med(c, w, 0)
        cells.append("–" if o is None or s is None else "%.2f×" % (o / s))
    print("| %s | %s |" % (w, " | ".join(cells)))
print()
table(2, "## Peak memory (MB of resident set, lower is better)", workloads)
st = [w for w in ["startup"] if any((c, w) in rows for c in clients)]
if st:
    print("## Start of the process to the first decoded image (milliseconds of wall time)\n")
    print("| | " + " | ".join(names[c] for c in clients) + " |")
    print("|---|" + "---:|" * len(clients))
    vals = [med(c, "startup", 3) for c in clients]
    best = min(v for v in vals if v is not None)
    print("| 768 × 512 PNG | " + " | ".join(("**%s**" % fmt(v) if v == best else fmt(v)) for v in vals) + " |")
    print()
