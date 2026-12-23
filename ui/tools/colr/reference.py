"""Draws the colour glyphs of a font with Skia (through BlackRenderer) into a sheet of cells, the way
`ui` draws them (the same box: the glyph's clip box, else the em box from the font's ascent and
descent, at `size` pixels per em), for tests/colr_test.sur to compare with.

    python3 reference.py FONT.ttf SIZE CELL COLUMNS OUT.png U+E000 U+E001 ...

The glyphs are given by code point (U+1F600) or as a text that HarfBuzz shapes into one glyph
(text:<the characters>: a flag, a skin tone, a family), in the order of the cells, row by row. Needs fontTools,
blackrenderer and skia-python (a virtualenv: `pip install fonttools "blackrenderer[skia]"`).
"""
import math
import sys
import tempfile
from PIL import Image
from blackrenderer.font import BlackRendererFont
from blackrenderer.backends import getSurfaceClass

path, size, cell, cols, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
items = sys.argv[6:]
font = BlackRendererFont(path)
tt = font.ttFont
cmap = tt.getBestCmap()
order = tt.getGlyphOrder()


def glyph_name(item):
    if item.startswith("text:"):
        import uharfbuzz as hb
        buf = hb.Buffer()
        buf.add_str(item[5:])
        buf.guess_segment_properties()
        hb.shape(font.hbFont, buf, None)
        assert len(buf.glyph_infos) == 1, item
        return order[buf.glyph_infos[0].codepoint]
    return cmap[int(item.replace("U+", ""), 16)]

upem = tt["head"].unitsPerEm
s = size / upem
clips = {}
colr = tt["COLR"].table
if getattr(colr, "ClipList", None):
    clips = colr.ClipList.clips
rows = (len(items) + cols - 1) // cols
sheet = Image.new("RGBA", (cols * cell, rows * cell), (0, 0, 0, 0))
for i, item in enumerate(items):
    name = glyph_name(item)
    if name in clips:
        b = clips[name]
        x0, y0, x1, y1 = b.xMin, b.yMin, b.xMax, b.yMax
    else:
        x0, y0 = 0, tt["hhea"].descent
        x1, y1 = tt["hmtx"][name][0], tt["hhea"].ascent
    bx0, bx1 = math.floor(x0 * s), math.ceil(x1 * s)
    by0, by1 = math.floor(y0 * s), math.ceil(y1 * s)
    w, h = bx1 - bx0, by1 - by0
    assert w <= cell and h <= cell, (name, w, h)
    surface = getSurfaceClass("skia", ".png")()
    with surface.canvas((bx0, by0, bx1, by1)) as canvas:
        canvas.scale(s)
        font.drawGlyph(name, canvas, palette=font.getPalette(0))
    with tempfile.NamedTemporaryFile(suffix=".png") as t:
        surface.saveImage(t.name)
        img = Image.open(t.name).convert("RGBA")
    assert img.size == (w, h), (name, img.size, (w, h))
    sheet.paste(img, ((i % cols) * cell, (i // cols) * cell))
sheet.save(out, optimize=True)
