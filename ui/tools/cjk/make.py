"""Cuts tests/data/NotoSansCJKsc-Subset.otf out of Noto Sans CJK (the variable CFF2 build that
Android 16 has in /system/fonts/NotoSansCJK-Regular.ttc, font number 2, Simplified Chinese):
twelve glyphs, with their CFF2 charstrings (blends included), fvar, avar and HVAR.

    python3 make.py /path/to/NotoSansCJK-Regular.ttc ../../tests/data/NotoSansCJKsc-Subset.otf

Needs fontTools (a virtualenv: `pip install fonttools`). Noto Sans CJK is Copyright Google and
Adobe, licensed under the SIL Open Font License 1.1 (fonts/OFL.txt).
"""
import sys
from fontTools.ttLib import TTFont
from fontTools import subset

f = TTFont(sys.argv[1], fontNumber=2)
o = subset.Options()
o.layout_features = []
o.notdef_outline = True
o.hinting = False
o.name_IDs = [0, 1, 2, 3, 4, 6]
o.drop_tables += ["VORG", "VVAR", "vhea", "vmtx", "BASE", "STAT", "gasp", "prep"]
s = subset.Subsetter(o)
s.populate(text="漢字日本語あアA한Hg。")
s.subset(f)
f.save(sys.argv[2])
