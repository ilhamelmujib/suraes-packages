#!/usr/bin/env python3
"""Writes src/tables.sur: the HTML named character references and the Unicode
punctuation ranges that CommonMark needs.

    python3 tools/gen_tables.py path/to/entities.json

entities.json is https://html.spec.whatwg.org/entities.json. The punctuation ranges are the
Unicode categories P and S of this Python's unicodedata.
"""
import json, sys, unicodedata

ents = json.load(open(sys.argv[1]))
rows = []
for k, v in ents.items():
    if not k.endswith(";"):
        continue
    name = k[1:-1]
    cps = v["codepoints"]
    assert len(name) <= 32 and len(cps) <= 2, k
    rows.append((name.encode(), cps))
rows.sort()
ent = []
for name, cps in rows:
    a = cps[0]
    b = cps[1] if len(cps) > 1 else 0
    ent.append(name.decode().ljust(32) + f"{a:06x}{b:06x}")

ranges = []
start = None
for cp in range(0x110000):
    cat = unicodedata.category(chr(cp))
    p = cat[0] in "PS"
    if p and start is None:
        start = cp
    if not p and start is not None:
        ranges.append((start, cp - 1))
        start = None
pun = [f"{a:06x}{b:06x}" for a, b in ranges]

out = []
out.append("// Made by tools/gen_tables.py: do not edit.")
out.append("")
out.append(f"/// The HTML named character references ({len(ent)}), sorted by name: each a record of")
out.append("/// 45 bytes, the name padded with spaces to 32, two code points in 6 hex digits (the")
out.append("/// second 0 when there is one), and a line break.")
out.append("public const ENTITIES = r\"" + "\n".join(ent) + "\n\"")
out.append("")
out.append(f"/// The ranges of Unicode punctuation and symbols, categories P and S ({len(pun)}, Unicode")
out.append(f"/// {unicodedata.unidata_version}): each a record of 13 bytes, first and last code point in 6 hex")
out.append("/// digits, and a line break.")
out.append("public const PUNCTUATION = r\"" + "\n".join(pun) + "\n\"")
open("src/tables.sur", "w").write("\n".join(out) + "\n")
print(len(ent), "entities,", len(pun), "punctuation ranges")
