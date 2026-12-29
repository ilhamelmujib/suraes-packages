"""Makes the README icons of the packages that stand for no product, and of
those whose product's owner wants permission for any use of the logo: a plain glyph in the accent colour on the tile of make_assets.py.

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
    # a phone with a title, lines of text and a button: a UI Suraes draws itself
    "ui": '<path d="M32 6H68Q78 6 78 16V84Q78 94 68 94H32Q22 94 22 84V16Q22 6 32 6Z" stroke-opacity="0.55"/>'
          '<path d="M34 24H58M34 40H66M34 52H60" /><path d="M34 70H66V80H34Z"/>',
    # a page of a calendar, with days and the one that comes back: repeating events
    "calendar": '<path d="M12 20H88V88H12ZM32 10V28M68 10V28"/>'
                '<path d="M12 40H88M28 56H36M46 56H54M28 72H36" stroke-opacity="0.55"/><circle cx="68" cy="67" r="9"/>',
    # a tray, and a letter that comes down into it: a mailbox that is read
    "imap": '<path d="M10 56H32L38 68H62L68 56H90V88H10Z"/><path d="M26 44V12H74V44M26 14L50 34L74 14" stroke-opacity="0.55"/>',
    # barcode: a small code between the corners of a viewfinder
    "barcode": '<path d="M10 30V10H30M70 10H90V30M90 70V90H70M30 90H10V70"/><path d="M28 30V70M42 30V70M56 30V70M72 30V70" stroke-opacity="0.55"/>',
    # html: a tag, with its slash
    "html": '<path d="M32 26L10 50L32 74M68 26L90 50L68 74"/><path d="M58 18L42 82" stroke-opacity="0.55"/>',
    # ldap: a badge with somebody on it
    "ldap": '<rect x="20" y="22" width="60" height="66" rx="10"/><path d="M50 10V30" stroke-opacity="0.55"/><circle cx="50" cy="48" r="9"/><path d="M34 74C35 60 65 60 66 74"/>',
    # saml: through the door of another house, with an arrow
    "saml": '<path d="M44 18H76Q82 18 82 24V76Q82 82 76 82H44"/><path d="M18 50H58"/><path d="M44 35L59 50L44 65"/><circle cx="69" cy="50" r="2.5" stroke-opacity="0.55"/>',
    # The owners of these products want permission for any use of their logo (read on
    # 2026-12-29), so what the package does is drawn instead, in nothing like the logo.
    # a table with a key column: SQL Server
    "sqlserver": '<path d="M12 18H88V82H12Z"/><path d="M12 38H88" /><path d="M40 38V82M12 60H88" stroke-opacity="0.55"/>',
    # files in a tray: Azure Blob Storage
    "azblob": '<path d="M10 56H32L38 68H62L68 56H90V86H10Z"/><path d="M24 44V14H60L76 30V44M40 34H60" stroke-opacity="0.55"/>',
    # a closed box: objects in S3
    "s3": '<path d="M50 10L86 28V70L50 90L14 70V28Z"/><path d="M14 28L50 48L86 28M50 48V90" stroke-opacity="0.55"/>',
    # a key and the item it leads to: DynamoDB
    "dynamodb": '<circle cx="24" cy="30" r="13"/><path d="M37 30H70M58 30V42M70 30V42"/>'
                '<path d="M12 62H88V86H12ZM38 62V86" stroke-opacity="0.55"/>',
    # a glass over lines of text: Elasticsearch
    "elasticsearch": '<path d="M12 18H88M12 40H34M12 62H30M12 84H46" stroke-opacity="0.55"/>'
                     '<circle cx="60" cy="54" r="18"/><path d="M73 67L90 84"/>',
    # a measured line over time: InfluxDB
    "influxdb": '<path d="M12 12V88H90" stroke-opacity="0.55"/><path d="M24 66L40 44L54 56L68 26L86 38"/>',
    # one place that knows where the others are: Consul
    "consul": '<path d="M50 38V24M40 58L26 70M60 58L74 70" stroke-opacity="0.55"/><circle cx="50" cy="50" r="12"/>'
              '<path d="M40 8H60V24H40ZM10 70H30V88H10ZM70 70H90V88H70Z"/>',
    # a key: secrets in Vault
    "vault": '<circle cx="32" cy="68" r="20"/><path d="M46 54L86 14M70 30L84 44"/><path d="M58 42L68 52" stroke-opacity="0.55"/>',
    # messages that wait in a line and leave it: RabbitMQ
    "amqp": '<path d="M10 34H26V66H10ZM34 34H50V66H34Z"/><path d="M60 50H90M78 36L90 50L78 64" stroke-opacity="0.55"/>',
    # two people writing: WhatsApp
    "whatsapp": '<path d="M10 14H64V48H34L22 60V48H10Z"/><path d="M76 38H90V74H80V86L68 74H42V62" stroke-opacity="0.55"/>',
    # servers near everyone: Cloudflare
    "cloudflare": '<path d="M36 14H64V34H36ZM10 66H38V86H10ZM62 66H90V86H62Z"/>'
                  '<path d="M44 34L28 66M56 34L72 66M38 76H62" stroke-opacity="0.55"/>',
    # a model on your own computer: Ollama
    "ollama": '<path d="M20 18H80V66H20ZM8 82H92"/><path d="M50 28V56M36 42H64" stroke-opacity="0.55"/>',
    # a question and its answer: the OpenAI API
    "openai": '<path d="M12 14H88V70H48L30 88V70H12Z"/><path d="M28 34H72M28 50H56" stroke-opacity="0.55"/>',
}


def glyph(pkg, x, y, size, t):
    u = size / 100
    return (f'<g transform="translate({x} {y}) scale({u})" fill="none" stroke="{t["accent"]}" stroke-width="7" '
            f'stroke-linecap="round" stroke-linejoin="round">{GLYPHS[pkg]}</g>')


def icon(pkg):
    t = m.theme(False)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">',
           '<rect x="0.5" y="0.5" width="63" height="63" rx="16" fill="#fafbfb" stroke="#dfe2e4"/>',
           glyph(pkg, 14, 14, 36, t), '</svg>']
    m.write(f"icon-{pkg}.svg", "\n".join(out))


if __name__ == "__main__":
    for name in GLYPHS:
        icon(name)
