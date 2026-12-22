"""Writes tests/data/devanagari-shaping.txt and devanagari-shaping-bold.txt: each text of
words.txt shaped by HarfBuzz (hb-shape) with fonts/NotoSansDevanagari-Regular.ttf and -Bold.ttf,
as glyph@x,y in font units (x from the left of the line, y up from the baseline), sorted.
Run from ui/: python3 -I tools/devanagari/make.py"""
import json
import subprocess

version = subprocess.run(["hb-shape", "--version"], capture_output=True, text=True).stdout.split("\n")[0].split()[-1]


def write(font, path):
    out = [
        f"# HarfBuzz {version} (hb-shape) on {font}: each text, then its glyphs as glyph@x,y in font",
        "# units (x from the left of the line, y up from the baseline), sorted. Made by tools/devanagari/make.py.",
    ]
    for line in open("tools/devanagari/words.txt", encoding="utf-8"):
        text = line.rstrip("\n")
        if not text or text.startswith("#"):
            continue
        r = subprocess.run(["hb-shape", "--output-format=json", "--no-glyph-names", font, text], capture_output=True, text=True, check=True)
        pen = 0
        rows = []
        for g in json.loads(r.stdout):
            rows.append((g["g"], pen + g["dx"], g["dy"]))
            pen += g["ax"]
        rows.sort()
        out.append(text + "\t" + " ".join(f"{g}@{x},{y}" for g, x, y in rows))
    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(len(out) - 2, "texts")


write("fonts/NotoSansDevanagari-Regular.ttf", "tests/data/devanagari-shaping.txt")
write("fonts/NotoSansDevanagari-Bold.ttf", "tests/data/devanagari-shaping-bold.txt")
