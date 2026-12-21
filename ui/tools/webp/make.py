#!/usr/bin/env python3
"""Writes src/webptables.sur: the constant tables of the VP8 (RFC 6386) and VP8L formats,
read from libwebp's sources (BSD licence) so that not one number is typed by hand.

    python3 tools/webp/make.py /path/to/libwebp/src > src/webptables.sur
"""
import re
import sys

src = sys.argv[1]


def array(path, name):
    text = open(f"{src}/{path}").read()
    m = re.search(re.escape(name) + r"\s*(\[[^=]*)?=\s*\{", text)
    if not m:
        sys.exit(f"{name} not found in {path}")
    i = m.end()
    depth = 1
    j = i
    while depth:
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
        j += 1
    body = re.sub(r"//[^\n]*", "", text[i : j - 1])
    return [int(x, 0) for x in re.findall(r"-?(?:0x[0-9a-fA-F]+|\d+)", body)]


tables = [
    ("COEFFS_PROBA0", "dec/tree_dec.c", "CoeffsProba0", 4 * 8 * 3 * 11, "The default coefficient probabilities [type][band][context][11] (RFC 6386 13.5)."),
    ("COEFFS_UPDATE_PROBA", "dec/tree_dec.c", "CoeffsUpdateProba", 4 * 8 * 3 * 11, "The probabilities that each of them is updated (RFC 6386 13.4)."),
    ("BMODES_PROBA", "dec/tree_dec.c", "kBModesProba", 10 * 10 * 9, "The probabilities of a 4x4 block's mode [above][left][9] (RFC 6386 11.5)."),
    ("DC_TABLE", "dec/quant_dec.c", "kDcTable", 128, "The DC quantizer step of each index (RFC 6386 14.1)."),
    ("AC_TABLE", "dec/quant_dec.c", "kAcTable", 128, "The AC quantizer step of each index."),
    ("CODE_TO_PLANE", "dec/vp8l_dec.c", "kCodeToPlane", 120, "VP8L: the (dx, dy) of the 120 short distance codes, as 0xYX with X offset by 8."),
]
print("//! The constant tables of the VP8 and VP8L formats (WebP), written by tools/webp/make.py")
print("//! from libwebp's sources (Copyright (c) 2010, Google Inc.; BSD licence, the text in")
print("//! tools/webp/LICENSE-libwebp.txt); the VP8 ones are those of RFC 6386. Do not edit: run")
print("//! the tool again.")
for const, path, name, n, doc in tables:
    v = array(path, name)
    if len(v) != n:
        sys.exit(f"{name}: {len(v)} numbers, not {n}")
    print()
    print(f"/// {doc}")
    lines = []
    for k in range(0, n, 24):
        lines.append("    " + ", ".join(str(x) for x in v[k : k + 24]) + ",")
    print(f"public const {const}: [Int] = [")
    print("\n".join(lines))
    print("]")
