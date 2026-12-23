"""Writes tests/data/colr-paints.ttf: a font of 1000 units to the em whose glyphs U+E000 on are
COLR paints (and U+2611, a plain square), one for each kind the specification has (gradients with every extend mode, sweeps,
every transform, a PaintColrGlyph, version 0 layers, and all 28 composite modes). The shapes are
plain squares, circles and triangles, so the file is the author's own work and has no licence
of its own beyond the repository's.

    python3 synthetic.py ../../tests/data/colr-paints.ttf

Needs fontTools (a virtualenv: `pip install fonttools`).
"""
import sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.ttLib.tables import otTables as ot

NAMES = []


def square(x0, y0, x1, y1):
    p = TTGlyphPen(None)
    p.moveTo((x0, y0)); p.lineTo((x0, y1)); p.lineTo((x1, y1)); p.lineTo((x1, y0)); p.closePath()
    return p.glyph()


def circle(cx, cy, r):
    k = 0.5522847498 * r
    p = TTGlyphPen(None)
    # TrueType quadratics: eight off-curve points on the circumscribed octagon
    import math
    pts = []
    for i in range(8):
        a = math.radians(45 * i)
        a2 = math.radians(45 * i + 22.5)
        pts.append(("on", (cx + r * math.cos(a), cy + r * math.sin(a))))
        d = r / math.cos(math.radians(22.5))
        pts.append(("off", (cx + d * math.cos(a2), cy + d * math.sin(a2))))
    p.moveTo(tuple(round(v) for v in pts[0][1]))
    i = 1
    while i < len(pts):
        off = pts[i][1]
        on = pts[(i + 1) % len(pts)][1]
        p.qCurveTo(tuple(round(v) for v in off), tuple(round(v) for v in on))
        i += 2
    p.closePath()
    return p.glyph()


def triangle():
    p = TTGlyphPen(None)
    p.moveTo((100, 100)); p.lineTo((400, 700)); p.lineTo((700, 100)); p.closePath()
    return p.glyph()


# palette: 0 red, 1 yellow, 2 teal, 3 blue, 4 orange (alpha .9), 5 green, 6 translucent magenta
PALETTE = [(1, 0.1, 0.1, 1), (1, 0.9, 0.1, 1), (0.1, 0.7, 0.7, 1), (0.1, 0.2, 0.9, 1), (1, 0.55, 0.0, 0.9), (0.1, 0.7, 0.2, 1), (0.9, 0.1, 0.7, 0.5)]


def solid(i, a=1.0):
    return {"Format": ot.PaintFormat.PaintSolid, "PaletteIndex": i, "Alpha": a}


def stops(*s):
    return [{"StopOffset": o, "PaletteIndex": i, "Alpha": a} for o, i, a in s]


def lin(p0, p1, p2, st, extend="pad"):
    return {"Format": ot.PaintFormat.PaintLinearGradient, "ColorLine": {"Extend": extend, "ColorStop": st},
            "x0": p0[0], "y0": p0[1], "x1": p1[0], "y1": p1[1], "x2": p2[0], "y2": p2[1]}


def rad(c0, r0, c1, r1, st, extend="pad"):
    return {"Format": ot.PaintFormat.PaintRadialGradient, "ColorLine": {"Extend": extend, "ColorStop": st},
            "x0": c0[0], "y0": c0[1], "r0": r0, "x1": c1[0], "y1": c1[1], "r1": r1}


def sweep(c, a0, a1, st, extend="pad"):
    return {"Format": ot.PaintFormat.PaintSweepGradient, "ColorLine": {"Extend": extend, "ColorStop": st},
            "centerX": c[0], "centerY": c[1], "startAngle": a0, "endAngle": a1}


def glyph(name, paint):
    return {"Format": ot.PaintFormat.PaintGlyph, "Glyph": name, "Paint": paint}


GRAD3 = stops((0, 0, 1.0), (0.5, 1, 0.6), (1, 3, 1.0))
SQ = (100, 100, 700, 700)
colour = {}


def add(name, paint):
    NAMES.append(name)
    colour[name] = paint


# linear gradients: perpendicular p2, pad / repeat / reflect, and a p2 that is not at right angles
add("lin_pad", glyph("sq", lin((200, 200), (600, 600), (200 - 400, 200 + 400), GRAD3)))
add("lin_repeat", glyph("sq", lin((300, 300), (400, 300), (300, 400), GRAD3, "repeat")))
add("lin_reflect", glyph("sq", lin((300, 300), (300, 420), (400, 300), GRAD3, "reflect")))
add("lin_skewed", glyph("sq", lin((150, 150), (650, 250), (350, 650), GRAD3)))
# radial: concentric, offset circles with a start radius, reflect, and one circle inside the other
add("rad_pad", glyph("sq", rad((400, 400), 0, (400, 400), 300, GRAD3)))
add("rad_offset", glyph("sq", rad((300, 300), 40, (500, 450), 260, GRAD3)))
add("rad_reflect", glyph("sq", rad((400, 400), 50, (400, 400), 150, GRAD3, "reflect")))
add("rad_repeat", glyph("sq", rad((250, 400), 20, (550, 400), 120, GRAD3, "repeat")))
add("rad_cone", glyph("sq", rad((200, 400), 30, (600, 400), 200, GRAD3)))
# sweep
add("sweep_pad", glyph("ci", sweep((400, 400), 30, 300, GRAD3)))
add("sweep_repeat", glyph("ci", sweep((400, 400), 0, 90, GRAD3, "repeat")))
add("sweep_reflect", glyph("ci", sweep((400, 400), 45, 135, GRAD3, "reflect")))
add("sweep_wrap", glyph("ci", sweep((350, 450), 270, 450, GRAD3)))
# transforms around a gradient triangle
tri = lambda: glyph("tri", lin((100, 100), (700, 100), (100, 700), GRAD3))
add("t_translate", {"Format": ot.PaintFormat.PaintTranslate, "Paint": tri(), "dx": 120, "dy": -60})
add("t_scale", {"Format": ot.PaintFormat.PaintScale, "Paint": tri(), "scaleX": 1.0, "scaleY": 0.5})
add("t_scale_center", {"Format": ot.PaintFormat.PaintScaleAroundCenter, "Paint": tri(), "scaleX": 0.5, "scaleY": 1.0, "centerX": 400, "centerY": 400})
add("t_scale_uniform", {"Format": ot.PaintFormat.PaintScaleUniform, "Paint": tri(), "scale": 0.6})
add("t_scale_uniform_center", {"Format": ot.PaintFormat.PaintScaleUniformAroundCenter, "Paint": tri(), "scale": 0.6, "centerX": 400, "centerY": 100})
add("t_rotate", {"Format": ot.PaintFormat.PaintRotate, "Paint": tri(), "angle": 20})
add("t_rotate_center", {"Format": ot.PaintFormat.PaintRotateAroundCenter, "Paint": tri(), "angle": -35, "centerX": 400, "centerY": 400})
add("t_skew", {"Format": ot.PaintFormat.PaintSkew, "Paint": tri(), "xSkewAngle": 20, "ySkewAngle": 0})
add("t_skew_y", {"Format": ot.PaintFormat.PaintSkew, "Paint": tri(), "xSkewAngle": 0, "ySkewAngle": -15})
add("t_skew_center", {"Format": ot.PaintFormat.PaintSkewAroundCenter, "Paint": tri(), "xSkewAngle": -25, "ySkewAngle": 10, "centerX": 400, "centerY": 400})
add("t_matrix", {"Format": ot.PaintFormat.PaintTransform, "Paint": tri(), "Transform": {"xx": 0.8, "yx": 0.3, "xy": -0.2, "yy": 0.7, "dx": 150, "dy": 20}})
add("t_nested", {"Format": ot.PaintFormat.PaintRotate, "Paint": {"Format": ot.PaintFormat.PaintTranslate, "Paint": {"Format": ot.PaintFormat.PaintScale, "Paint": tri(), "scaleX": 0.7, "scaleY": 0.7}, "dx": 200, "dy": 0}, "angle": 15})
# layers, another colour glyph, a clip made of a clip
add("layers", {"Format": ot.PaintFormat.PaintColrLayers, "Layers": [glyph("sq", solid(2)), glyph("ci", solid(6)), glyph("tri", solid(4, 0.7))]})
add("colr_glyph", {"Format": ot.PaintFormat.PaintTranslate, "Paint": {"Format": ot.PaintFormat.PaintColrGlyph, "Glyph": "lin_pad"}, "dx": 60, "dy": 60})
add("glyph_in_glyph", glyph("ci", glyph("sq", lin((100, 100), (700, 700), (100, 700), GRAD3))))
# all composite modes: a translucent teal square onto an orange-to-yellow circle
back = lambda: glyph("ci", lin((100, 400), (700, 400), (100, 800), stops((0, 0, 1.0), (1, 1, 1.0))))
src = lambda: glyph("sq", solid(2, 0.8))
MODES = ["CLEAR", "SRC", "DEST", "SRC_OVER", "DEST_OVER", "SRC_IN", "DEST_IN", "SRC_OUT", "DEST_OUT", "SRC_ATOP", "DEST_ATOP", "XOR", "PLUS", "SCREEN", "OVERLAY", "DARKEN", "LIGHTEN", "COLOR_DODGE", "COLOR_BURN", "HARD_LIGHT", "SOFT_LIGHT", "DIFFERENCE", "EXCLUSION", "MULTIPLY", "HSL_HUE", "HSL_SATURATION", "HSL_COLOR", "HSL_LUMINOSITY"]
for m in MODES:
    add("mode_" + m.lower(), {"Format": ot.PaintFormat.PaintComposite, "SourcePaint": src(), "CompositeMode": m, "BackdropPaint": back()})
# version 0: layers of one colour each
V0 = {"v0": [("sq", 3), ("ci", 4), ("tri", 1)]}

out = sys.argv[1]
order = [".notdef", "sq", "ci", "tri"] + NAMES + list(V0) + ["ballot"]
fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder(order)
cmap = {0xE000 + i: n for i, n in enumerate(NAMES + list(V0))}
# a text character with an outline and no colours, for the tests of which font draws "☑"
cmap[0x2611] = "ballot"
fb.setupCharacterMap(cmap)
glyphs = {".notdef": square(0, 0, 0, 0), "sq": square(*SQ), "ci": circle(400, 400, 300), "tri": triangle(), "ballot": square(150, 150, 650, 650)}
for n in NAMES + list(V0):
    glyphs[n] = square(0, 0, 0, 0)
fb.setupGlyf(glyphs)
metrics = {}
for n in order:
    g = glyphs[n]
    g.recalcBounds(None) if hasattr(g, "recalcBounds") and g.numberOfContours else None
    metrics[n] = (1000, g.xMin if g.numberOfContours else 0)
fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=800, descent=-200)
fb.setupNameTable({"familyName": "ColrPaints", "styleName": "Regular"})
fb.setupOS2(sTypoAscender=800, sTypoDescender=-200, usWinAscent=800, usWinDescent=200)
fb.setupPost()
fb.font["CPAL"] = buildCPAL([PALETTE])
cg = dict(colour)
cg.update(V0)
fb.font["COLR"] = buildCOLR(cg, glyphMap=fb.font.getReverseGlyphMap())
fb.save(out)
print(len(NAMES) + 1, "colour glyphs")
