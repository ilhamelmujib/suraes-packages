"""Writes src/chars.sur from the tables of the crate unicode_categories 0.1.1, which decides in
Hugging Face's `tokenizers` what is a mark, punctuation or a control character:
    python3 tools/chars.py path/to/unicode_categories-0.1.1/src/tables.rs > src/chars.sur"""
import re, sys
src = open(sys.argv[1]).read()
def table(*names):
    s = set()
    for n in names:
        body = re.search(r"pub static %s\b.*?&\[(.*?)\];" % n, src, re.S).group(1)
        s |= {int(x, 16) for x in re.findall(r"\\u\{([0-9A-Fa-f]+)\}", body)}
    out = []
    for c in sorted(s):
        if out and out[-1][1] == c - 1:
            out[-1][1] = c
        else:
            out.append([c, c])
    return out
print("//! Kinds of characters, as the models' own tokenizer sees them. Written by tools/chars.py.\n")
for name, doc, t in [
    ("MARKS", "marks that take no room of their own (Mn): first and last of each run", table("MARK_NONSPACING")),
    ("PUNCTUATION", "punctuation (P)", table("PUNCTUATION_CLOSE", "PUNCTUATION_CONNECTOR", "PUNCTUATION_DASH", "PUNCTUATION_FINAL_QUOTE", "PUNCTUATION_INITIAL_QUOTE", "PUNCTUATION_OPEN", "PUNCTUATION_OTHER")),
    ("CONTROL", "control, format and private characters", table("OTHER_CONTROL", "OTHER_FORMAT", "OTHER_PRIVATE_USE")),
]:
    print(f"/// {doc}\npublic const {name} = [")
    flat = [f"{v}" for r in t for v in r]
    for i in range(0, len(flat), 14):
        print("    " + ", ".join(flat[i:i + 14]) + ",")
    print("]\n")
# small letters: runs of first, last, step, distance (as Rust's char::to_lowercase, but for the
# one letter that becomes two)
low = [(c, ord(chr(c).lower())) for c in range(128, 0x20000) if not 0xd800 <= c < 0xe000 and len(chr(c).lower()) == 1 and chr(c).lower() != chr(c)]
runs = []
for c, l in low:
    if runs and runs[-1][3] == l - c and c - runs[-1][1] in (1, 2) and (runs[-1][0] == runs[-1][1] or runs[-1][2] == c - runs[-1][1]):
        runs[-1][2] = c - runs[-1][1]
        runs[-1][1] = c
    else:
        runs.append([c, c, 1, l - c])
print("/// letters that have a small form: first, last, step and distance of each run")
print("const SMALL = [")
flat = [str(v) for r in runs for v in r]
for i in range(0, len(flat), 16):
    print("    " + ", ".join(flat[i:i + 16]) + ",")
print("]\n")
print("""/// The small form of `c`, or `c`. (`lowercased` does not know the letters of every script.)
public fun small(c: Int) -> Int {
    if c < 128 {
        return if c >= 65 && c <= 90 { c + 32 } else { c }
    }
    var (lo, hi) = (0, SMALL.count / 4)
    while lo < hi {
        let m = (lo + hi) / 2
        if SMALL[4 * m + 1] < c { lo = m + 1 } else { hi = m }
    }
    let r = 4 * lo
    if r < SMALL.count && SMALL[r] <= c && (c - SMALL[r]) % SMALL[r + 2] == 0 { c + SMALL[r + 3] } else { c }
}
""")
print("""/// Whether `c` is in a table of runs.
public fun among(runs: [Int], c: Int) -> Bool {
    var (lo, hi) = (0, runs.count / 2)
    while lo < hi {
        let m = (lo + hi) / 2
        if runs[2 * m + 1] < c { lo = m + 1 } else { hi = m }
    }
    2 * lo < runs.count && runs[2 * lo] <= c
}""")
