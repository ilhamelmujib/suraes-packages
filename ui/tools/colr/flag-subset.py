"""Cuts tests/data/NotoColorEmojiFlags-Subset.ttf out of Noto Color Emoji's flags (the font of
pictures, CBDT, that Android 14 and later have in /system/fonts/NotoColorEmojiFlags.ttf): the
flag of Palestine, with the two regional indicators it is written with and the ligature that
joins them.

    python3 flag-subset.py /path/to/NotoColorEmojiFlags.ttf ../../tests/data/NotoColorEmojiFlags-Subset.ttf

Needs fontTools (a virtualenv: `pip install fonttools`). Noto Color Emoji is Copyright Google,
licensed under the SIL Open Font License 1.1 (fonts/OFL.txt).
"""
import sys
from fontTools.ttLib import TTFont
from fontTools import subset

f = TTFont(sys.argv[1])
o = subset.Options()
o.layout_features = ["*"]
o.notdef_outline = True
o.name_IDs = [0, 1, 2, 3, 4, 6]
o.glyph_names = False
o.drop_tables += ["vhea", "vmtx"]
s = subset.Subsetter(o)
s.populate(text="\U0001F1F5\U0001F1F8")
s.subset(f)
f.save(sys.argv[2])
