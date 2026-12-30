"""Writes src/wide.sur: the letters that take two cells of a terminal, from Python's Unicode tables."""
import unicodedata as u
runs, start = [], None
for c in range(0x110001):
    wide = c < 0x110000 and u.east_asian_width(chr(c)) in "WF"
    if wide and start is None:
        start = c
    elif not wide and start is not None:
        runs.append((start, c - 1))
        start = None
out = f"//! Made by tools/wide.py from Unicode {u.unidata_version}: do not edit.\n\n"
out += "/// The first and last letter of each run of letters that take two cells.\nstatic let WIDE: [Int] = [\n"
for i in range(0, len(runs), 4):
    out += "    " + " ".join(f"0x{a:X}, 0x{b:X}," for a, b in runs[i:i + 4]) + "\n"
out += """]

/// Whether the letter `c` takes two cells.
internal fun isWide(c: Int) -> Bool {
    if c < 0x1100 {
        return false
    }
    var low = 0
    var high = WIDE.count / 2
    while low < high {
        let mid = (low + high) / 2
        if WIDE[mid * 2 + 1] < c {
            low = mid + 1
        } else {
            high = mid
        }
    }
    low * 2 < WIDE.count && WIDE[low * 2] <= c
}
"""
open("src/wide.sur", "w").write(out)
