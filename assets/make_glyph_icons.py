"""Makes the README icons of the packages that have no brand mark of their own (or whose
brand mark is not shown): a plain glyph in the accent colour on the tile of make_assets.py.

    python3 assets/make_glyph_icons.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_assets as m  # noqa: E402

# each glyph is drawn in a 100 x 100 box, stroked
GLYPHS = {
    # a leaf: a document store, without the MongoDB logo
    "mongodb": '<path d="M50 8C28 30 22 52 34 74C40 84 46 90 50 94C54 90 60 84 66 74C78 52 72 30 50 8Z"/>'
               '<path d="M50 30V94" stroke-opacity="0.55"/>',
    # a globe: the web
    "web": '<circle cx="50" cy="50" r="38"/><path d="M12 50H88"/>'
           '<path d="M50 12C36 26 36 74 50 88M50 12C64 26 64 74 50 88" stroke-opacity="0.55"/>',
    # two arrows going both ways: a WebSocket
    "websocket": '<path d="M14 36H82M66 20L82 36L66 52"/><path d="M86 64H18M34 48L18 64L34 80" stroke-opacity="0.55"/>',
    # indented lines: YAML
    "yaml": '<path d="M14 18H56"/><path d="M32 40H86M32 62H74" stroke-opacity="0.55"/><path d="M14 84H64"/>',
}


def glyph(pkg, x, y, size, t):
    u = size / 100
    return (f'<g transform="translate({x} {y}) scale({u})" fill="none" stroke="{t["accent"]}" stroke-width="7" '
            f'stroke-linecap="round" stroke-linejoin="round">{GLYPHS[pkg]}</g>')


def icon(pkg):
    t = m.theme(False)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">',
           '<rect x="0.5" y="0.5" width="63" height="63" rx="16" fill="#fbfaf6" stroke="#e4e1d6"/>',
           glyph(pkg, 14, 14, 36, t), '</svg>']
    m.write(f"icon-{pkg}.svg", "\n".join(out))


if __name__ == "__main__":
    for name in GLYPHS:
        icon(name)
