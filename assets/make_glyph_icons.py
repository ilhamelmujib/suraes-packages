"""Makes the README icons of the packages that stand for no product: a plain glyph in the accent colour on the tile of make_assets.py.

    python3 assets/make_glyph_icons.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_assets as m  # noqa: E402

# each glyph is drawn in a 100 x 100 box, stroked
GLYPHS = {
    # a globe: the web
    "web": '<circle cx="50" cy="50" r="38"/><path d="M12 50H88"/>'
           '<path d="M50 12C36 26 36 74 50 88M50 12C64 26 64 74 50 88" stroke-opacity="0.55"/>',
    # two arrows going both ways: a WebSocket
    "websocket": '<path d="M14 36H82M66 20L82 36L66 52"/><path d="M86 64H18M34 48L18 64L34 80" stroke-opacity="0.55"/>',
    # an envelope: mail
    "smtp": '<path d="M12 24H88V78H12Z"/><path d="M12 26L50 54L88 26" stroke-opacity="0.55"/>',
    # a picture: hills and a sun in a frame
    "image": '<path d="M12 18H88V82H12Z"/><path d="M12 70L38 46L58 64L70 54L88 70" stroke-opacity="0.55"/>'
             '<circle cx="68" cy="36" r="7"/>',
    # a shield with a check: delegated sign-in
    "oauth": '<path d="M50 8L84 22V50C84 70 70 84 50 92C30 84 16 70 16 50V22Z"/>'
             '<path d="M34 50L46 62L68 36" stroke-opacity="0.55"/>',
    # a list of tasks, two done, and a clock for the ones that wait: background jobs
    "jobs": '<path d="M10 14H26V30H10ZM10 42H26V58H10ZM10 70H26V86H10Z" stroke-opacity="0.55"/>'
            '<path d="M14 22L18 26L23 18M14 50L18 54L23 46"/><path d="M36 22H66M36 50H58M36 78H50"/>'
            '<circle cx="76" cy="72" r="16"/><path d="M76 63V72L83 77"/>',
    # vectors from one point, and the one nearest to a question: a vector search
    "pgvector": '<path d="M14 86L30 14M14 86L90 74" stroke-opacity="0.55"/>'
                '<path d="M14 86L64 36M48 36H64V52"/><circle cx="80" cy="20" r="7"/>',
    # slots of memory, and a bolt: what is kept comes back at once
    "cache": '<path d="M10 14H54V34H10ZM10 42H54V62H10ZM10 70H54V90H10Z" stroke-opacity="0.55"/>'
             '<path d="M82 10L64 50H84L66 90"/>',
    # a page with a hole in it, and the braces that fill it: a template
    "templates": '<path d="M14 10H62L78 26V90H14Z" stroke-opacity="0.55"/>'
                 '<path d="M26 30H50M26 76H54"/><path d="M36 44Q30 44 30 50Q30 54 26 54Q30 54 30 58Q30 64 36 64"/>'
                 '<path d="M56 44Q62 44 62 50Q62 54 66 54Q62 54 62 58Q62 64 56 64"/>',
    # a phone with a title, lines of text and a button: a UI suraes draws itself
    "ui": '<path d="M32 6H68Q78 6 78 16V84Q78 94 68 94H32Q22 94 22 84V16Q22 6 32 6Z" stroke-opacity="0.55"/>'
          '<path d="M34 24H58M34 40H66M34 52H60" /><path d="M34 70H66V80H34Z"/>',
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
