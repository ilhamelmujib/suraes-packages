"""Writes src/classes.sur: what kind of character each code point is, from Python's own
Unicode tables:
    python3 tools/classes.py > src/classes.sur"""
import unicodedata as u
KIND = {"Ll": 1, "Lu": 2, "Lt": 2, "Lm": 3, "Lo": 3, "Mn": 4, "Mc": 4, "Me": 4, "Nd": 5, "Nl": 5, "No": 5}
def kind(c):
    k = u.category(chr(c))
    if c in (9, 10, 11, 12, 13, 32, 0x85, 0xA0, 0x1680, 0x2028, 0x2029, 0x202F, 0x205F, 0x3000) or 0x2000 <= c <= 0x200A:
        return 8
    return KIND.get(k) or {"P": 6, "S": 7}.get(k[0], 0)
runs = []
for c in range(0x110000):
    k = kind(c)
    if not runs or runs[-1][1] != k:
        runs.append((c, k))
print(f"""//! What kind of character each code point is (Unicode {u.unidata_version}). Written by tools/classes.py.

public const SMALL_LETTER = 1
public const BIG_LETTER = 2
/// a letter without big and small forms
public const LETTER = 3
public const MARK = 4
public const NUMBER = 5
public const PUNCTUATION = 6
public const SYMBOL = 7
public const SPACE = 8

/// The kinds of all characters below 65536, one byte each.
public fun table() -> [UInt8] {{
    var out: [UInt8] = List.filled(1 << 16, UInt8(0))
    for i in 0..<RUNS.count {{
        let from = RUNS[i] >> 4
        let to = if i + 1 < RUNS.count {{ RUNS[i + 1] >> 4 }} else {{ 1 << 21 }}
        let kind = UInt8(RUNS[i] & 15)
        for c in from..<to.min(1 << 16) {{
            out[c] = kind
        }}
    }}
    out
}}

/// The kind of any character.
public fun kindOf(c: Int) -> Int {{
    var (lo, hi) = (0, RUNS.count)
    while hi - lo > 1 {{
        let m = (lo + hi) / 2
        if RUNS[m] >> 4 <= c {{ lo = m }} else {{ hi = m }}
    }}
    RUNS[lo] & 15
}}

/// where each run of equal characters starts, times 16, plus its kind
const RUNS = [""")
flat = [str(c * 16 + k) for c, k in runs]
for i in range(0, len(flat), 14):
    print("    " + ", ".join(flat[i:i + 14]) + ",")
print("]")
