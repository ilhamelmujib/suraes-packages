#!/usr/bin/env python3
"""Makes src/ucd.sur: the Unicode character data ui's text needs (bidi classes, mirrored
characters, bracket pairs, Arabic joining types, scripts and Indic categories), as range
tables of numbers.

    python3 tools/unicode/make.py <folder with the UCD files>

The files come from https://www.unicode.org/Public/17.0.0/ucd/: ArabicShaping.txt,
BidiBrackets.txt, BidiMirroring.txt, IndicPositionalCategory.txt, IndicSyllabicCategory.txt
and Scripts.txt, and from its extracted/ folder DerivedBidiClass.txt,
DerivedCombiningClass.txt and DerivedGeneralCategory.txt. Run from the ui folder.
"""
import re
import sys
from pathlib import Path

VERSION = "17.0.0"
ucd = Path(sys.argv[1])

BIDI = ["L", "R", "AL", "EN", "ES", "ET", "AN", "CS", "NSM", "BN", "B", "S", "WS", "ON",
        "LRE", "LRO", "RLE", "RLO", "PDF", "LRI", "RLI", "FSI", "PDI"]
JOINING = ["U", "R", "D", "C", "L", "T"]
# scripts whose text is shaped, numbered as in ucd.sur's SCRIPT_* consts
SCRIPTS = ["Common", "Inherited", "Latin", "Arabic", "Hebrew", "Syriac", "Thaana", "Nko",
           "Devanagari", "Bengali", "Gurmukhi", "Gujarati", "Oriya", "Tamil", "Telugu",
           "Kannada", "Malayalam"]
# Indic syllabic categories, as ucd.sur's INDIC_* consts; the rest are 0 (Other)
SYLLABIC = ["Other", "Consonant", "Consonant_Dead", "Consonant_Final", "Consonant_Head_Letter",
            "Consonant_Medial", "Consonant_Placeholder", "Consonant_Preceding_Repha",
            "Consonant_Prefixed", "Consonant_Subjoined", "Consonant_Succeeding_Repha",
            "Consonant_With_Stacker", "Vowel_Independent", "Vowel_Dependent", "Virama",
            "Invisible_Stacker", "Nukta", "Bindu", "Visarga", "Avagraha", "Number",
            "Register_Shifter", "Syllable_Modifier", "Tone_Mark", "Joiner", "Non_Joiner",
            "Cantillation_Mark", "Gemination_Mark", "Modifying_Letter", "Pure_Killer",
            "Reordering_Killer", "Tone_Letter", "Vowel", "Brahmi_Joining_Number", "Number_Joiner",
            "Consonant_Initial_Postfixed", "Consonant_Killer"]
POSITIONAL = ["NA", "Right", "Left", "Visual_Order_Left", "Left_And_Right", "Top", "Bottom",
              "Top_And_Bottom", "Top_And_Bottom_And_Left", "Top_And_Right", "Top_And_Left",
              "Top_And_Left_And_Right", "Bottom_And_Left", "Bottom_And_Right", "Overstruck", "Top_And_Bottom_And_Right"]


def lines(name):
    for line in (ucd / name).read_text().splitlines():
        body = line.split("#", 1)[0].strip()
        if body:
            yield [f.strip() for f in body.split(";")]


def span(field):
    a, _, b = field.partition("..")
    return int(a, 16), int(b or a, 16)


def ranges(values, default):
    """[start, end, value] runs of a code point -> value map, the default left out."""
    out = []
    for cp in sorted(values):
        v = values[cp]
        if v == default:
            continue
        if out and out[-1][1] == cp - 1 and out[-1][2] == v:
            out[-1][1] = cp
        else:
            out.append([cp, cp, v])
    return out


# bidi classes, with the defaults the file gives for unassigned code points
bidi = {}
for line in (ucd / "DerivedBidiClass.txt").read_text().splitlines():
    m = re.match(r"#\s*@missing:\s*([0-9A-F.]+)\s*;\s*(\w+)", line)
    if m:
        a, b = span(m.group(1))
        cls = {"Left_To_Right": "L", "Right_To_Left": "R", "Arabic_Letter": "AL",
               "European_Terminator": "ET", "Boundary_Neutral": "BN"}.get(m.group(2), m.group(2))
        if cls not in BIDI:
            sys.exit(f"unknown @missing class {m.group(2)}")
        if cls != "L":
            for cp in range(a, b + 1):
                bidi[cp] = BIDI.index(cls)
for f in lines("DerivedBidiClass.txt"):
    a, b = span(f[0])
    for cp in range(a, b + 1):
        bidi[cp] = BIDI.index(f[1])

general = {}
for f in lines("DerivedGeneralCategory.txt"):
    a, b = span(f[0])
    for cp in range(a, b + 1):
        general[cp] = f[1]

joining = {cp: JOINING.index("T") for cp, gc in general.items() if gc in ("Mn", "Me", "Cf")}
for f in lines("ArabicShaping.txt"):
    joining[int(f[0], 16)] = JOINING.index(f[2])

mirror = {}
for f in lines("BidiMirroring.txt"):
    mirror[int(f[0], 16)] = int(f[1], 16)

brackets = []
for f in lines("BidiBrackets.txt"):
    brackets.append((int(f[0], 16), int(f[1], 16), 1 if f[2] == "o" else 2))

script = {}
for f in lines("Scripts.txt"):
    if f[1] in SCRIPTS:
        a, b = span(f[0])
        for cp in range(a, b + 1):
            script[cp] = SCRIPTS.index(f[1])
# scripts not listed are "other" (-1 in ucd.sur); Common and Inherited are kept
for f in lines("Scripts.txt"):
    if f[1] not in SCRIPTS:
        a, b = span(f[0])
        for cp in range(a, b + 1):
            script[cp] = len(SCRIPTS)

indic = {}
for f in lines("IndicSyllabicCategory.txt"):
    a, b = span(f[0])
    if f[1] not in SYLLABIC:
        sys.exit(f"unknown syllabic category {f[1]}")
    for cp in range(a, b + 1):
        indic[cp] = SYLLABIC.index(f[1])
position = {}
for f in lines("IndicPositionalCategory.txt"):
    a, b = span(f[0])
    if f[1] not in POSITIONAL:
        sys.exit(f"unknown positional category {f[1]}")
    for cp in range(a, b + 1):
        position[cp] = POSITIONAL.index(f[1])
# canonical combining classes, from the general category file's companion
ccc = {}
for f in lines("DerivedCombiningClass.txt"):
    a, b = span(f[0])
    v = int(f[1])
    if v:
        for cp in range(a, b + 1):
            ccc[cp] = v

# one table: syllabic category | positional category << 8
both = {cp: indic.get(cp, 0) | (position.get(cp, 0) << 8) for cp in set(indic) | set(position)}


def table(name, doc, rows, width=12):
    flat = [str(x) for row in rows for x in row]
    body = []
    for i in range(0, len(flat), width):
        body.append("    " + ", ".join(flat[i:i + width]) + ",")
    return f"/// {doc}\nconst {name}: [Int] = [\n" + "\n".join(body) + "\n]\n"


def consts(prefix, names):
    return "\n".join(f"public const {prefix}_{n.upper()}: Int = {i}" for i, n in enumerate(names)) + "\n"


out = [f"""//! Unicode {VERSION} character data for text layout: bidi classes, mirrored characters,
//! bracket pairs, Arabic joining types, scripts and Indic categories. Made by
//! tools/unicode/make.py from the Unicode Character Database (Copyright Unicode, Inc.,
//! Unicode License v3); do not edit.

"""]
out.append(consts("BIDI", BIDI))
out.append(consts("JOIN", JOINING))
out.append(consts("SCRIPT", SCRIPTS))
out.append(f"public const SCRIPT_OTHER: Int = {len(SCRIPTS)}\n")
out.append(consts("INDIC", SYLLABIC))
out.append(consts("POS", POSITIONAL))
out.append("\n")
out.append(table("BIDI_RANGES", "Start, end and class of the code points whose bidi class is not L.", ranges(bidi, 0)))
out.append(table("JOIN_RANGES", "Start, end and joining type of the code points that are not U.", ranges(joining, 0)))
out.append(table("MIRROR_PAIRS", "A code point and its mirror image, by code point.", sorted(mirror.items()), 10))
out.append(table("BRACKETS", "A bracket, its pair, and 1 if it opens or 2 if it closes, by code point.", brackets))
out.append(table("SCRIPT_RANGES", "Start, end and script of the code points that are not Common.", ranges(script, 0)))
out.append(table("CCC_RANGES", "Start, end and canonical combining class of the code points whose class is not 0.", ranges(ccc, 0)))
out.append(table("INDIC_RANGES", "Start, end and syllabic category | positional category << 8.", ranges(both, 0)))
out.append("""
/// The value of the range holding `cp` in a start, end, value table, or `missing`.
fun find(t: [Int], cp: Int, missing: Int) -> Int {
    var lo = 0
    var hi = t.count / 3
    while lo < hi {
        let mid = (lo + hi) >> 1
        let k = mid * 3
        if cp < t[k] {
            hi = mid
        } else if cp > t[k + 1] {
            lo = mid + 1
        } else {
            return t[k + 2]
        }
    }
    missing
}

/// The value paired with `cp` in a table of `width` numbers a row, or -1.
fun findPair(t: [Int], width: Int, cp: Int) -> Int {
    var lo = 0
    var hi = t.count / width
    while lo < hi {
        let mid = (lo + hi) >> 1
        let c = t[mid * width]
        if cp < c {
            hi = mid
        } else if cp > c {
            lo = mid + 1
        } else {
            return mid * width
        }
    }
    -1
}

/// The bidi class of a code point (`BIDI_*`).
public fun bidiClass(cp: Int) -> Int {
    if cp < 0x41 {
        return find(BIDI_RANGES, cp, BIDI_L)
    }
    if cp < 0x5b || (cp >= 0x61 && cp < 0x7b) {
        return BIDI_L
    }
    find(BIDI_RANGES, cp, BIDI_L)
}

/// The Arabic joining type of a code point (`JOIN_*`).
public fun joiningType(cp: Int) -> Int = if cp < 0x300 { JOIN_U } else { find(JOIN_RANGES, cp, JOIN_U) }

/// The character drawn for `cp` in right-to-left text: its mirror image, or itself.
public fun mirrored(cp: Int) -> Int {
    let i = findPair(MIRROR_PAIRS, 2, cp)
    if i < 0 { cp } else { MIRROR_PAIRS[i + 1] }
}

/// The other bracket of a bracket pair and 1 for an opening one or 2 for a closing one, or
/// (0, 0) for a character that is not a paired bracket.
public fun bracket(cp: Int) -> (Int, Int) {
    let i = findPair(BRACKETS, 3, cp)
    if i < 0 { (0, 0) } else { (BRACKETS[i + 1], BRACKETS[i + 2]) }
}

/// The script of a code point (`SCRIPT_*`); the scripts ui does not shape are `SCRIPT_OTHER`.
public fun script(cp: Int) -> Int = if cp < 0x41 { SCRIPT_COMMON } else { find(SCRIPT_RANGES, cp, SCRIPT_COMMON) }

/// The Indic syllabic category (`INDIC_*`) of a code point.
public fun indicCategory(cp: Int) -> Int = find(INDIC_RANGES, cp, 0) & 255

/// The canonical combining class of a code point (0 for the characters that are not marks
/// that reorder).
public fun combiningClass(cp: Int) -> Int = if cp < 0x300 { 0 } else { find(CCC_RANGES, cp, 0) }

/// The Indic positional category (`POS_*`) of a code point.
public fun indicPosition(cp: Int) -> Int = find(INDIC_RANGES, cp, 0) >> 8
""")
Path("src/ucd.sur").write_text("".join(out))
print("wrote src/ucd.sur")
