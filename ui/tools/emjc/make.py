"""Writes the fixtures of tests/emjc_test.sur into tests/data/:

  lzfse-text.bin    600 lines of text ("<i> squared is <i*i>"), LZFSE (a `bvx2` block)
  lzfse-noise.bin   5000 bytes of a linear congruential generator, as an LZFSE `bvx-` block
  lzfse-small.bin   a short text, LZFSE (a `bvxn` block, which ui does not read)
  emjc-picture.emjc a 64 by 48 picture in the form of iOS's emoji (see src/emjc.sur)
  emjc-picture.rgba its pixels: R, G, B, A, not multiplied by alpha
  emjc-test.ttf     a font whose `sbix` table has that picture at U+E000, the same mirrored
                    ('flip') at U+E001, again ('dupe') at U+E002 and a kind that is not read
                    at U+E003

    python3 make.py ../../tests/data

The picture is a pattern made here, so the files are the repository's own. The compressing is
done by macOS's libcompression, so this runs on a Mac; the font needs fontTools (a virtualenv:
`pip install fonttools`).
"""
import ctypes
import struct
import sys

lib = ctypes.CDLL('/usr/lib/libcompression.dylib')
lib.compression_encode_buffer.restype = ctypes.c_size_t
lib.compression_encode_buffer.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_int]
lib.compression_decode_buffer.restype = ctypes.c_size_t
lib.compression_decode_buffer.argtypes = lib.compression_encode_buffer.argtypes
LZFSE = 0x801


def lzfse(data):
    out = ctypes.create_string_buffer(len(data) * 2 + 4096)
    n = lib.compression_encode_buffer(out, len(out), data, len(data), None, LZFSE)
    assert n > 0
    return out.raw[:n]


def unlzfse(data, size):
    out = ctypes.create_string_buffer(size + 1)
    n = lib.compression_decode_buffer(out, size + 1, data, len(data), None, LZFSE)
    return out.raw[:n]


def half(v):
    """Half, rounded towards zero."""
    return -((-v) // 2) if v < 0 else v // 2


def to_base(r, g, b):
    """Red, green and blue as the format's base and two differences."""
    p = r - b
    t = b + half(p)
    q = g - t
    return t + half(q), p, q


def picture(w, h):
    """A pattern with flat parts, slopes, hard edges and a see-through corner."""
    px = []
    for y in range(h):
        for x in range(w):
            r = (x * 4) % 256
            g = (y * 5) % 256
            b = ((x + y) * 3) % 256
            a = 255
            if (x // 8 + y // 8) % 3 == 0:
                r, g, b = 250, 20, 5
            if x > 40 and y < 16:
                r, g, b = 0, 0, 255 if (x + y) % 2 else 0
            if x < 12 and y > 36:
                a = (x * 20) % 256
            if x * x + y * y < 100:
                r, g, b, a = 0, 0, 0, 0
            px.append((r, g, b, a))
    return px


def emjc(w, h, px):
    """The picture as an emjc file; the rows take the filters 0 to 4 in turn."""
    v = [to_base(r, g, b) for (r, g, b, a) in px]
    stored = bytearray()
    appendix = bytearray()
    last = 0        # the number the appendix would reach next
    at = 0
    filters = bytearray()
    for y in range(h):
        f = y % 5
        filters.append(f)
        for x in range(w):
            i = y * w + x
            left = v[i - 1] if x > 0 else None
            up = v[i - w] if y > 0 else None
            pred = (0, 0, 0)
            if f == 1:
                if left and up:
                    corner = v[i - w - 1]
                    pred = up if abs(left[0] - corner[0]) < abs(up[0] - corner[0]) else left
                else:
                    pred = left or up or pred
            elif f == 2:
                pred = left or pred
            elif f == 3:
                pred = up or pred
            elif f == 4:
                if left and up:
                    pred = tuple(half(left[c] + up[c] + 1) for c in range(3))
                else:
                    pred = left or up or pred
            for c in range(3):
                d = v[i][c] - pred[c]
                more = min(abs(d) // 128, 3)
                rest = abs(d) - more * 128
                assert rest < 128, d
                stored.append(rest * 2 + (1 if d < 0 else 0))
                if more:
                    gap = at - last
                    while gap > 63:
                        # an entry that adds nothing, to step on
                        appendix.append(63 * 4)
                        gap -= 64
                    appendix.append(gap * 4 + more)
                    last = at + 1
                at += 1
    alpha = bytes(a for (r, g, b, a) in px)
    body = alpha + bytes(filters) + bytes(stored) + bytes(appendix)
    packed = lzfse(body)
    assert packed[:4] == b'bvx2', packed[:4]
    return b'emj1' + struct.pack('<HHHHHH', 1, 0xa101, w, h, len(appendix), 0) + packed


def font(path, data):
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables.sbixStrike import Strike
    from fontTools.ttLib.tables.sbixGlyph import Glyph
    names = ['.notdef', 'picture', 'mirrored', 'again', 'unread']
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap({0xE000: 'picture', 0xE001: 'mirrored', 0xE002: 'again', 0xE003: 'unread'})
    fb.setupGlyf({n: TTGlyphPen(None).glyph() for n in names})
    fb.setupHorizontalMetrics({n: (1000, 0) for n in names})
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable({'familyName': 'Emjc Test', 'styleName': 'Regular'})
    fb.setupOS2()
    fb.setupPost()
    sbix = newTable('sbix')
    sbix.version = 1
    sbix.flags = 1
    strike = Strike(ppem=48, resolution=72)
    strike.glyphs = {
        '.notdef': Glyph(glyphName='.notdef'),
        'picture': Glyph(glyphName='picture', graphicType='emjc', originOffsetX=2, originOffsetY=-6, imageData=data),
        'mirrored': Glyph(glyphName='mirrored', graphicType='flip'),
        'again': Glyph(glyphName='again', graphicType='dupe'),
        'unread': Glyph(glyphName='unread', graphicType='jpg ', imageData=b'\xff\xd8\xff\xd9'),
    }
    # both name the glyph whose picture they take
    strike.glyphs['mirrored'].referenceGlyphName = 'picture'
    strike.glyphs['again'].referenceGlyphName = 'picture'
    sbix.strikes = {48: strike}
    fb.font['sbix'] = sbix
    fb.save(path)


def main(out):
    text = ''.join('%d squared is %d\n' % (i, i * i) for i in range(600)).encode()
    packed = lzfse(text)
    assert packed[:4] == b'bvx2'
    open(out + '/lzfse-text.bin', 'wb').write(packed)
    s = 12345
    noise = bytearray()
    for _ in range(5000):
        s = (s * 1103515245 + 12345) % 2147483648
        noise.append((s >> 16) & 0xff)
    # a block of bytes as they are, then the end: written here, and read back by the library
    packed = b'bvx-' + struct.pack('<I', len(noise)) + bytes(noise) + b'bvx$'
    assert unlzfse(packed, len(noise)) == bytes(noise)
    open(out + '/lzfse-noise.bin', 'wb').write(packed)
    packed = lzfse(b'a short text, a short text, a short text')
    assert packed[:4] == b'bvxn', packed[:4]
    open(out + '/lzfse-small.bin', 'wb').write(packed)
    w, h = 64, 48
    px = picture(w, h)
    data = emjc(w, h, px)
    open(out + '/emjc-picture.emjc', 'wb').write(data)
    open(out + '/emjc-picture.rgba', 'wb').write(bytes(c for p in px for c in p))
    font(out + '/emjc-test.ttf', data)


main(sys.argv[1])
