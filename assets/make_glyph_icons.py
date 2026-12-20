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
    # a bucket: object storage
    "s3": '<path d="M16 26H84L76 86H24Z"/><path d="M16 26C16 36 84 36 84 26" stroke-opacity="0.55"/>',
    # an arrow into a tray: models downloaded from a hub
    "hf": '<path d="M50 12V62M30 44L50 64L70 44"/><path d="M16 70V86H84V70" stroke-opacity="0.55"/>',
    # an envelope: mail
    "smtp": '<path d="M12 24H88V78H12Z"/><path d="M12 26L50 54L88 26" stroke-opacity="0.55"/>',
    # a speech bubble: a chat with a model
    "openai": '<path d="M14 18H86V66H44L26 84V66H14Z"/><path d="M32 36H68M32 50H56" stroke-opacity="0.55"/>',
    # a point that sends to rings around it: publish and subscribe
    "mqtt": '<circle cx="24" cy="76" r="6"/><path d="M24 48A28 28 0 0 1 52 76"/>'
            '<path d="M24 22A54 54 0 0 1 78 76" stroke-opacity="0.55"/>',
    # a hub with three subjects: a message bus
    "nats": '<circle cx="50" cy="50" r="10"/><path d="M42 44L22 24M58 44L78 24M50 60V82" stroke-opacity="0.55"/>'
            '<circle cx="18" cy="20" r="6"/><circle cx="82" cy="20" r="6"/><circle cx="50" cy="88" r="6"/>',
    # a key: signed tokens
    "jwt": '<circle cx="32" cy="50" r="18"/><path d="M50 50H90"/><path d="M76 50V66M88 50V62" stroke-opacity="0.55"/>',
    # a picture: hills and a sun in a frame
    "image": '<path d="M12 18H88V82H12Z"/><path d="M12 70L38 46L58 64L70 54L88 70" stroke-opacity="0.55"/>'
             '<circle cx="68" cy="36" r="7"/>',
    # two boxes that call each other: a remote procedure call
    "grpc": '<path d="M6 28H28V72H6Z"/><path d="M72 28H94V72H72Z"/>'
            '<path d="M38 40H62M54 32L62 40L54 48"/><path d="M62 60H38M46 52L38 60L46 68" stroke-opacity="0.55"/>',
    # three partitions of a log, records appended at the end: an event stream
    "kafka": '<path d="M10 24H62M10 50H80M10 76H50"/>'
             '<path d="M26 18V30M42 18V30M26 44V56M42 44V56M58 44V56M26 70V82" stroke-opacity="0.55"/>'
             '<path d="M70 24H90M82 16L90 24L82 32"/>',
    # messages waiting in a queue, and one going out: a broker
    "amqp": '<path d="M8 28H68V72H8Z"/><path d="M28 28V72M48 28V72" stroke-opacity="0.55"/>'
            '<path d="M76 50H94M86 42L94 50L86 58"/>',
    # a shield with a check: delegated sign-in
    "oauth": '<path d="M50 8L84 22V50C84 70 70 84 50 92C30 84 16 70 16 50V22Z"/>'
             '<path d="M34 50L46 62L68 36" stroke-opacity="0.55"/>',
    # the bars of a trace, each span starting inside its parent: telemetry
    "otel": '<path d="M10 22H66M26 42H78M42 62H90"/><path d="M10 82H90" stroke-opacity="0.55"/>',
    # the columns of a table, the middle one read value by value: a column store
    "clickhouse": '<path d="M8 16H28V84H8ZM72 16H92V84H72Z" stroke-opacity="0.55"/>'
                  '<path d="M40 16H60V84H40Z"/><path d="M48 34H52M48 50H52M48 66H52"/>',
    # a question and a longer answer: a conversation with a model
    "anthropic": '<path d="M10 12H54V40H28L18 50V40H10Z" stroke-opacity="0.55"/>'
                 '<path d="M30 48H90V84H82V94L70 84H30Z"/><path d="M44 62H76M44 72H64"/>',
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
    # an M and an arrow down in a frame: Markdown
    "markdown": '<path d="M8 22H92V78H8Z" stroke-opacity="0.55"/>'
                '<path d="M22 64V36L34 51L46 36V64"/><path d="M70 36V62M59 51L70 62L81 51"/>',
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
