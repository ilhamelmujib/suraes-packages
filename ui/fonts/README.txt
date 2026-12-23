Roboto 3 (Roboto-Regular.ttf, Roboto-Bold.ttf, the "web/static" files)
from https://github.com/googlefonts/roboto-3-classic, release v3.016.
Copyright 2011 The Roboto Project Authors. Licensed under the SIL Open Font License 1.1 (OFL.txt).

NotoSansArabic-Regular.ttf and NotoSansArabic-Bold.ttf: Noto Sans Arabic 2.x (the unhinted
TrueType files) from https://github.com/notofonts/notofonts.github.io (fonts/NotoSansArabic).
Copyright 2022 The Noto Project Authors. Licensed under the SIL Open Font License 1.1 (OFL.txt).

NotoSansDevanagari-Regular.ttf and NotoSansDevanagari-Bold.ttf: Noto Sans Devanagari 2.x (the
unhinted TrueType files) from https://github.com/notofonts/notofonts.github.io
(fonts/NotoSansDevanagari), used by the tests of the Indic shaper.
Copyright 2022 The Noto Project Authors. Licensed under the SIL Open Font License 1.1 (OFL.txt).

MaterialSymbols-subset.ttf: Material Symbols Outlined from https://github.com/google/material-design-icons
(variable font, instanced at wght 400, FILL 0, GRAD 0, opsz 24, then cut to the icons in
tools/icons/names.txt by tools/icons/make.py, which also writes src/iconfont.sur).
Copyright Google LLC. Licensed under the Apache License 2.0 (LICENSE-MaterialSymbols.txt).

tests/data/NotoSansCJKsc-Subset.otf: twelve glyphs of Noto Sans CJK SC (the variable CFF2 build in
Android 16's /system/fonts/NotoSansCJK-Regular.ttc), cut by tools/cjk/make.py, for the CFF2
tests. Copyright Google and Adobe. Licensed under the SIL Open Font License 1.1 (OFL.txt).

tests/data/NotoColorEmojiCOLR-Subset.ttf: sixteen emoji of Noto Color Emoji (the COLR version 1 build in
Android 14 and later's /system/fonts/NotoColorEmoji.ttf) with the ZWJ sequences, skin tones and
keycaps made of them, cut by tools/colr/emoji-subset.py; NotoColorEmojiCOLR-ref.png is how Skia
draws them (tools/colr/reference.py). Copyright Google. Licensed under the SIL Open Font License 1.1
(OFL.txt).

tests/data/NotoColorEmojiFlags-Subset.ttf: the flag of Palestine from Noto Color Emoji's font of flags
(pictures, CBDT; Android 14 and later's /system/fonts/NotoColorEmojiFlags.ttf), cut by
tools/colr/flag-subset.py. Copyright Google. Licensed under the SIL Open Font License 1.1 (OFL.txt).

tests/data/colr-paints.ttf: a font made by tools/colr/synthetic.py (the repository's own, no third-party
design) with every COLR paint, and colr-paints-ref.png, how Skia draws it.

tests/data/emjc-test.ttf, emjc-picture.emjc and .rgba, lzfse-text.bin, lzfse-noise.bin and
lzfse-small.bin: made by tools/emjc/make.py (the repository's own: a pattern, generated text and
noise; no third-party design), for the tests of the LZFSE decoder and of iOS's emoji pictures.
The decoder follows Apple's lzfse (BSD licence, tools/emjc/LICENSE-lzfse.txt).
