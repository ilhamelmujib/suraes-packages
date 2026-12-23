"""Cuts tests/data/NotoColorEmojiCOLR-Subset.ttf out of Noto Color Emoji (the COLR version 1 build
that Android 14 and later have in /system/fonts/NotoColorEmoji.ttf): the emoji of the tests, with
the ZWJ sequences, skin tones and keycaps made of them (GSUB `ccmp`).

    python3 emoji-subset.py /path/to/NotoColorEmoji.ttf ../../tests/data/NotoColorEmojiCOLR-Subset.ttf

Needs fontTools (a virtualenv: `pip install fonttools`). Noto Color Emoji is Copyright Google,
licensed under the SIL Open Font License 1.1 (fonts/OFL.txt).
"""
import sys
from fontTools.ttLib import TTFont
from fontTools import subset

f = TTFont(sys.argv[1])
o = subset.Options()
o.layout_features = ["ccmp"]
o.notdef_outline = True
o.name_IDs = [0, 1, 2, 3, 4, 6]
o.glyph_names = False
o.drop_tables += ["vhea", "vmtx"]
s = subset.Subsetter(o)
text = (
    "\U0001F600\U0001F680\U0001F984\u2611\u2764\U0001F44D\U0001F3FD\U0001F1EE\U0001F1E9"
    "\U0001F469\U0001F467\U0001F466\u200d\ufe0f\U0001F3F3\U0001F308\U0001F34E"
    "\U0001F320\U0001F4BB\U0001F4D6\U0001F5A5\u20e3" "1"
)
s.populate(text=text)
s.subset(f)
f.save(sys.argv[2])
