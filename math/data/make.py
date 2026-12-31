"""Makes src/font.sur and src/names.sur.

    python3 make.py latinmodern-math.otf katex/src/symbols.ts

The shapes and measures are those of Latin Modern Math 1.959 (GUST Font License, see LICENSE-FONT.txt),
the names of the symbols those of KaTeX (MIT). Needs fonttools.
"""
import re, sys, json
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen

font = TTFont(sys.argv[1]); src = open(sys.argv[2]).read()
gs = font.getGlyphSet(); cmap = font.getBestCmap(); math = font['MATH'].table
order = {n: i for i, n in enumerate(font.getGlyphOrder())}

# ---- names
KIND = dict(mathord='o', textord='o', bin='b', rel='r', open='(', close=')', op='p', punct='t', inner='i', accent='a', spacing='')
names = {}
for m in re.finditer(r'defineSymbol\(math, (\w+), (\w+), ("(?:[^"\\]|\\.)*"), ("(?:[^"\\]|\\.)*")', src):
    g, c, n = m.group(2), json.loads(m.group(3)), json.loads(m.group(4))
    if not n.startswith('\\') or not KIND.get(g) or len(c) != 1 or 0xe000 <= ord(c) < 0xf900: continue
    names.setdefault(n[1:], (ord(c), KIND[g]))
more = '''ne ≠ r|neq ≠ r|notin ∉ r|notni ∌ r|not ̸ r|vdots ⋮ o|iff ⟺ r|implies ⟹ r|impliedby ⟸ r|coloneqq ≔ r|Coloneqq ⩴ r|eqqcolon ≕ r|vcentcolon ∶ r|dblcolon ∷ r|coloneq ≔ r|colon : t
|ldots … i|dots … i|dotsc … i|dotso … i|cdots ⋯ i|dotsb ⋯ i|dotsm ⋯ i|dotsi ⋯ i|ddots ⋱ i|iddots ⋰ i|cdot ⋅ b|copyright © o|TeX T o|varnothing ∅ o|emptyset ∅ o|bullet • b|ulcorner ⌜ (|urcorner ⌝ )|llcorner ⌞ (|lrcorner ⌟ )
|lbrace { (|rbrace } )|lbrack [ (|rbrack ] )|{ { (|} } )|langle ⟨ (|rangle ⟩ )|lvert | (|rvert | )|lVert ‖ (|rVert ‖ )|vert | o|Vert ‖ o|\\| ‖ o|lfloor ⌊ (|rfloor ⌋ )|lceil ⌈ (|rceil ⌉ )|lgroup ⟮ (|rgroup ⟯ )|llbracket ⟦ (|rrbracket ⟧ )|backslash \\\\ o
|varGamma \U0001d6e4 o|varDelta \U0001d6e5 o|varTheta \U0001d6e9 o|varLambda \U0001d6ec o|varXi \U0001d6ef o|varPi \U0001d6f1 o|varSigma \U0001d6f4 o|varUpsilon \U0001d6f6 o|varPhi \U0001d6f7 o|varPsi \U0001d6f9 o|varOmega \U0001d6fa o
|epsilon \U0001d716 o|varepsilon ε o|phi \U0001d719 o|varphi φ o|omicron ο o|Alpha Α o|Beta Β o|Epsilon Ε o|Zeta Ζ o|Eta Η o|Iota Ι o|Kappa Κ o|Mu Μ o|Nu Ν o|Omicron Ο o|Rho Ρ o|Tau Τ o|Chi Χ o
|_ _ o|% % o|$ $ o|# # o|& & o|S § o|P ¶ o|pounds £ o|euro € o|yen ¥ o|degree ° o|checkmark ✓ o|maltese ✠ o|i ı o|j ȷ o|imath \U0001d6a4 o|jmath \U0001d6a5 o|hbar ℏ o|Bbbk \U0001d55c o|R ℝ o|N ℕ o|Z ℤ o|Q ℚ o|C ℂ o
|intop ∫ p|int ∫ p|iint ∬ p|iiint ∭ p|oint ∮ p|oiint ∯ p|oiiint ∰ p|smallint ∫ p|longmapsto ⟼ r|leadsto ⇝ r|to → r|gets ← r|ni ∋ r|owns ∋ r|land ∧ b|lor ∨ b|lnot ¬ o|neg ¬ o|ge ≥ r|le ≤ r|geq ≥ r|leq ≤ r|mid ∣ r|nmid ∤ r|parallel ∥ r|perp ⟂ r|ast ∗ b|star ⋆ b|circ ∘ b|setminus ∖ b|smallsetminus ∖ b
|empty ∅ o|infin ∞ o|part ∂ o|real ℜ o|image ℑ o|weierp ℘ o|alef ℵ o|alefsym ℵ o|sub ⊂ r|sube ⊆ r|supe ⊇ r|isin ∈ r|exist ∃ o|sdot ⋅ b|lang ⟨ (|rang ⟩ )|harr ↔ r|rarr → r|larr ← r|lrarr ↔ r|Rarr ⇒ r|rArr ⇒ r|Larr ⇐ r|lArr ⇐ r|hArr ⇔ r|Harr ⇔ r|uarr ↑ r|darr ↓ r|plusmn ± b|clubs ♣ o|diamonds ♢ o|hearts ♡ o|spades ♠ o|thetasym \U0001d717 o'''
for x in more.replace('\n', '').split('|'):
    pass
# (the separator is a name itself, so it is cut by hand)
for m in re.finditer(r'(?:^|\|)(\\\\\||[^\s|]+) (.) ([obrpit()a])', more.replace('\n', '')):
    names[m.group(1).replace('\\\\', '\\').replace('\\|', '|')] = (ord(m.group(2)), m.group(3))
names['|'] = (0x2016, 'o'); names['backslash'] = (0x5c, 'o'); names['vert'] = (0x7c, 'o')
names['lvert'] = (0x7c, '('); names['rvert'] = (0x7c, ')'); names.pop('TeX', None); names['not'] = (0x338, 'r')

# (the nearest that the font has)
for n, c in dict(bigstar=0x22c6, blacklozenge=0x25c6, triangleleft=0x25c1, triangleright=0x25b7, precapprox=0x227e, succapprox=0x227f, precneqq=0x2280, succneqq=0x2281, precnapprox=0x22e8, succnapprox=0x22e9, dashrightarrow=0x21e2, dashleftarrow=0x21e0, diagup=0x2f, diagdown=0x5c, subseteqq=0x2286, supseteqq=0x2287, subsetneqq=0x228a, supsetneqq=0x228b).items():
    if c in cmap: names[n] = (c, names[n][1])

# ---- glyphs
def rng(a, b): return list(range(a, b + 1))
want = set(rng(0x20, 0x7e) + rng(0xa0, 0x17f) + rng(0x1d400, 0x1d7ff) + rng(0x391, 0x3f6) + [0x210e, 0x2102, 0x210d, 0x2115, 0x2119, 0x211a, 0x211d, 0x2124, 0x212c, 0x2130, 0x2131, 0x210b, 0x2110, 0x2112, 0x2133, 0x211b, 0x212f, 0x210a, 0x2134, 0x212d, 0x210c, 0x2111, 0x211c, 0x2128])
want |= {c for c, _ in names.values()} | set(rng(0x2018, 0x201e)) | set(rng(0x2032, 0x2037)) | {0x2013, 0x2014, 0x2020, 0x2021, 0x2212, 0x221a, 0x2044, 0x3a3}
# wide and stretching: accents, braces, arrows
STRETCH = [0x302, 0x303, 0x30c, 0x306, 0x20d7, 0x20d6, 0x23de, 0x23df, 0x23b4, 0x23b5, 0x23dc, 0x23dd, 0x2190, 0x2192, 0x2194, 0x21d0, 0x21d2, 0x21d4, 0x21a6, 0x21a9, 0x21aa, 0x21c0, 0x21c1, 0x21bc, 0x21bd, 0x21cc, 0x21cb, 0x3d, 0x20d0, 0x20d1, 0x20e1, 0x2191, 0x2193, 0x2195, 0x21d1, 0x21d3, 0x21d5]
want |= set(STRETCH) | {0x300, 0x301, 0x304, 0x307, 0x308, 0x30a, 0x30b, 0x20db, 0x20dc, 0x27ee, 0x27ef, 0x23b0, 0x23b1, 0x2016}
# (letters that nobody asks for with a command)
want -= set(rng(0x1d468 + 0, 0x1d467)) | set(rng(0x1d5d4, 0x1d607)) | set(rng(0x1d63c, 0x1d66f)) | set(rng(0x1d608, 0x1d63b)) | set(rng(0x1d56c, 0x1d59f)) | set(rng(0x1d4d0, 0x1d503)) | set(rng(0x1d756, 0x1d7cb)) | set(rng(0x1d7ec, 0x1d7f5))
rows, index = [], {}
italics = dict(zip(math.MathGlyphInfo.MathItalicsCorrectionInfo.Coverage.glyphs, [v.Value for v in math.MathGlyphInfo.MathItalicsCorrectionInfo.ItalicsCorrection]))
accents = dict(zip(math.MathGlyphInfo.MathTopAccentAttachment.TopAccentCoverage.glyphs, [v.Value for v in math.MathGlyphInfo.MathTopAccentAttachment.TopAccentAttachment]))

def path(name):
    pen = DecomposingRecordingPen(gs); gs[name].draw(pen); out = ''; x = y = 0
    def p(q):
        return round(q[0]), -round(q[1])
    def num(v): return ('' if v < 0 else ' ') + str(v)
    def rel(qs):
        nonlocal x, y
        s = ''.join(num(a - x) + num(b - y) for a, b in qs); x, y = qs[-1]
        return s.strip()
    for op, a in pen.value:
        if op == 'moveTo': out += 'm' + rel([p(a[0])]); start = (x, y)
        elif op == 'lineTo': out += 'l' + rel([p(a[0])])
        elif op == 'curveTo': out += 'c' + rel([p(q) for q in a])
        elif op == 'closePath': out += 'z'; x, y = start
        else: raise SystemExit(op)
    return out

def add(name, cp=0):
    if name in index: return index[name]
    b = BoundsPen(gs); gs[name].draw(b); x0, y0, x1, y1 = b.bounds or (0, 0, 0, 0)
    adv = round(gs[name].width); index[name] = len(rows)
    rows.append(f"{cp} {adv} {italics.get(name, 0)} {accents.get(name, adv // 2 if adv else round((x0 + x1) / 2))} {round(y1)} {round(-y0)} {round(x0)} {round(x1)},{path(name)}")
    return index[name]

missing = [c for c in sorted(want) if c not in cmap]
for c in sorted(want):
    if c in cmap: add(cmap[c], c)
V = math.MathVariants; grow = []
for way, cov, cons, only in (('v', V.VertGlyphCoverage.glyphs, V.VertGlyphConstruction, None), ('h', V.HorizGlyphCoverage.glyphs, V.HorizGlyphConstruction, STRETCH)):
    for g, k in zip(cov, cons):
        cps = [c for c, n in cmap.items() if n == g and c in want and (only is None or c in only)]
        if not cps: continue
        sizes = [f"{add(r.VariantGlyph)}:{r.AdvanceMeasurement}" for r in k.MathGlyphVariantRecord]
        parts = []
        if k.GlyphAssembly:
            parts = [f"{add(p.glyph)}:{p.StartConnectorLength}:{p.EndConnectorLength}:{p.FullAdvance}:{p.PartFlags & 1}" for p in k.GlyphAssembly.PartRecords]
        for c in cps: grow.append(f"{way}{c} {' '.join(sizes)},{' '.join(parts)}")

def lit(s): return s.replace('\\', '\\\\').replace('"', '\\"').replace('{', '\\{').replace('}', '\\}')
def table(name, items, sep, about):
    # (in pieces: a line of the source is not longer than people can bear)
    out, line = [], ''
    for i in items:
        if len(line) + len(i) > 3000: out.append(line); line = ''
        line += (sep if line else '') + i
    out.append(line)
    return f"/// {about}\npublic const {name} = [\n" + ''.join(f'    "{lit(l)}",\n' for l in out) + "]\n"
head = "// Made by data/make.py: do not change it by hand.\n"
open('../src/shapes.sur', 'w').write("//! The shapes and measures of the letters: from Latin Modern Math 1.959, under the GUST Font License (data/LICENSE-FONT.txt).\n" + head + "\n" +
    table('SHAPES', rows, ';', 'For each shape: its letter (0: none), width, slant, middle of an accent, height, depth, left and right edge, and its outline.') + "\n" +
    table('GROWING', grow, ';', 'For each letter that grows up (v) or wide (h): its larger shapes, and the parts it is put together from.'))
open('../src/names.sur', 'w').write("//! The names of symbols: from KaTeX (MIT), and more.\n" + head + "\n" +
    table('NAMES', [f"{n} {c} {k}" for n, (c, k) in sorted(names.items()) if c in cmap and n[0] != '@'], ';', 'The name, its letter, and what it is: a letter, an operator, a relation and so on.'))
print(len(rows), 'shapes', sum(map(len, rows)), 'bytes', len(grow), 'grow', len(names), 'names; without a shape:', [(n, hex(c)) for n, (c, k) in names.items() if c not in cmap], [hex(c) for c in missing][:40])
