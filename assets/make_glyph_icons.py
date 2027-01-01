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
    # a plug between two sides
    "api": '<path d="M10 50H30M70 50H90"/><path d="M30 30H48V70H30ZM52 38H70V62H52" stroke-opacity="0.55"/>',
    # a page with a route and its answer
    "openapi": '<path d="M16 10H84V90H16Z" stroke-opacity="0.55"/><path d="M28 30H44M54 30H72M28 50H44M54 50H72M28 70H44M54 70H72"/>',
    # a list that goes on below
    "remote": '<path d="M14 14H86V34H14ZM14 42H86V62H14Z"/><path d="M50 70V90M38 80L50 92L62 80" stroke-opacity="0.55"/>',
    # a field with a tick
    "validate": '<path d="M10 30H90V70H10Z" stroke-opacity="0.55"/><path d="M30 50L44 62L70 38"/>',
    # two fields and a button
    "form": '<path d="M12 12H88V32H12ZM12 42H88V62H12Z" stroke-opacity="0.55"/><path d="M12 72H52V90H12Z"/>',
    # a question to a table
    "sql": '<path d="M12 14H88V86H12ZM12 36H88" stroke-opacity="0.55"/><path d="M28 52L40 62L28 72M50 72H70"/>',
    # three sliders
    "config": '<path d="M10 24H90M10 50H90M10 76H90" stroke-opacity="0.55"/><circle cx="34" cy="24" r="8"/><circle cx="66" cy="50" r="8"/><circle cx="42" cy="76" r="8"/>',
    # a folder
    "files": '<path d="M10 22H40L50 34H90V84H10Z"/><path d="M10 48H90" stroke-opacity="0.55"/>',
    # an arrow into a tray
    "upload": '<path d="M50 64V12M30 32L50 12L70 32"/><path d="M12 60V88H88V60" stroke-opacity="0.55"/>',
    # a letter with lines
    "mail": '<path d="M12 20H88V80H12Z"/><path d="M26 38H74M26 52H74M26 66H50" stroke-opacity="0.55"/>',
    # a phone with a tick
    "local": '<path d="M30 8H70V92H30Z"/><path d="M40 50L48 58L62 42" stroke-opacity="0.55"/>',
    # a question that goes to one of several
    "llm": '<path d="M12 50H38M38 50L62 20H88M38 50H88M38 50L62 80H88" stroke-opacity="0.55"/><circle cx="24" cy="50" r="10"/>',
    # a page and a glass
    "rag": '<path d="M14 10H64V90H14Z" stroke-opacity="0.55"/><circle cx="64" cy="56" r="16"/><path d="M76 68L90 84"/>',
    # a head with two eyes
    "agent": '<path d="M18 30H82V80H18ZM50 30V12"/><circle cx="38" cy="54" r="4" stroke-opacity="0.55"/><circle cx="62" cy="54" r="4" stroke-opacity="0.55"/>',
    # questions marked right and wrong
    "evals": '<path d="M40 24H88M40 50H88M40 76H88" stroke-opacity="0.55"/><path d="M12 24L18 30L28 16M12 50L18 56L28 42M14 70L26 82M26 70L14 82"/>',
    # a text cut in pieces
    "tokens": '<path d="M8 38H30V62H8ZM38 38H52V62H38ZM60 38H92V62H60Z"/><path d="M34 24V76M56 24V76" stroke-opacity="0.55"/>',
    # a glass over a page
    "search": '<circle cx="42" cy="42" r="28"/><path d="M62 62L88 88"/><path d="M30 36H54M30 48H46" stroke-opacity="0.55"/>',
    # two lines that become one
    "merge": '<path d="M14 16C14 50 50 40 50 62M86 16C86 50 50 40 50 62"/><path d="M50 62V90" stroke-opacity="0.55"/>',
    # three pieces in a row, packed
    "protobuf": '<path d="M10 34L30 24L50 34V58L30 68L10 58ZM50 34L70 24L90 34V58L70 68L50 58Z"/><path d="M30 46V68M70 46V68" stroke-opacity="0.55"/>',
    # bytes between brackets
    "cbor": '<path d="M28 16H12V84H28M72 16H88V84H72"/><path d="M32 50H40M48 50H56M64 50H68" stroke-opacity="0.55"/>',
    # a bracketed heading and lines
    "toml": '<path d="M14 14H28M14 14V34H28M72 14H86V34H72"/><path d="M14 54H86M14 74H60" stroke-opacity="0.55"/>',
    # braces with a tick
    "schema": '<path d="M34 12Q22 12 22 26V40L12 50L22 60V74Q22 88 34 88M66 12Q78 12 78 26V40L88 50L78 60V74Q78 88 66 88" stroke-opacity="0.55"/><path d="M38 50L47 60L63 40"/>',
    # waves from a point
    "feed": '<circle cx="22" cy="78" r="7"/><path d="M14 46A40 40 0 0 1 54 86"/><path d="M14 18A68 68 0 0 1 82 86" stroke-opacity="0.55"/>',
    # a page with pages under it
    "sitemap": '<path d="M36 10H64V32H36ZM10 68H34V90H10ZM66 68H90V90H66Z"/><path d="M50 32V50M22 68V50H78V68" stroke-opacity="0.55"/>',
    # a card with a picture
    "unfurl": '<path d="M10 16H90V84H10ZM10 56H90"/><path d="M22 48L40 30L54 42L64 34L78 48M22 70H64" stroke-opacity="0.55"/>',
    # a title that becomes an address
    "slug": '<path d="M10 28H62" stroke-opacity="0.55"/><path d="M10 70H30M40 70H54M64 70H90M34 62L32 78"/>',
    # a row of signs
    "ids": '<path d="M10 30H90V70H10Z" stroke-opacity="0.55"/><path d="M24 42V58M38 42H50V58H38ZM62 42H76M69 42V58"/>',
    # steps going up
    "semver": '<path d="M10 84H34V62H58V40H82V18"/><path d="M70 28L82 16L94 28" stroke-opacity="0.55"/>',
    # two speech bubbles of two languages
    "texts": '<path d="M10 12H58V46H34L22 58V46H10Z"/><path d="M66 38H90V72H80V86L66 72H44V58" stroke-opacity="0.55"/>',
    # a coin
    "money": '<circle cx="50" cy="50" r="38"/><path d="M62 36Q50 26 40 36T50 50T60 64Q50 74 38 64M50 22V30M50 70V78" stroke-opacity="0.55"/>',
    # a flag on a pole
    "countries": '<path d="M20 10V92"/><path d="M20 16H82L70 34L82 52H20" stroke-opacity="0.55"/>',
    # a handset
    "phone": '<path d="M24 12L38 14L44 34L34 42Q42 60 58 66L66 56L86 62L88 76Q86 90 70 88Q16 78 12 28Q12 14 24 12Z"/>',
    # a place on the ground
    "geo": '<path d="M50 84Q22 54 22 36A28 28 0 0 1 78 36Q78 54 50 84Z"/><circle cx="50" cy="36" r="9" stroke-opacity="0.55"/>',
    # a list that goes in by a funnel
    "intake": '<path d="M10 14H90L60 50V86L40 74V50Z"/><path d="M26 26H74" stroke-opacity="0.55"/>',
    # a door with a key hole
    "access": '<path d="M24 10H76V90H24Z" stroke-opacity="0.55"/><circle cx="50" cy="46" r="8"/><path d="M50 54V68"/>',
    # a list with a clock
    "audit": '<path d="M12 14H64M12 34H50M12 54H40M12 74H36" stroke-opacity="0.55"/><circle cx="68" cy="64" r="22"/><path d="M68 52V64L76 70"/>',
    # one house with separate rooms
    "tenant": '<path d="M12 12H88V88H12Z"/><path d="M50 12V88M12 50H88" stroke-opacity="0.55"/>',
    # one that passes, one that waits
    "once": '<path d="M10 50H72M56 32L74 50L56 68"/><path d="M86 20V80" stroke-opacity="0.55"/>',
    # a bell
    "notify": '<path d="M24 70V44A26 26 0 0 1 76 44V70L86 78H14Z"/><path d="M42 88H58" stroke-opacity="0.55"/>',
    # a switch
    "flags": '<path d="M30 28H70A22 22 0 0 1 70 72H30A22 22 0 0 1 30 28Z" stroke-opacity="0.55"/><circle cx="70" cy="50" r="13"/>',
    # a beat
    "health": '<path d="M8 52H28L40 24L56 80L68 52H92"/><path d="M12 90H88" stroke-opacity="0.55"/>',
    # a shield over a page
    "secure": '<path d="M50 10L82 22V48Q82 74 50 90Q18 74 18 48V22Z"/><path d="M36 42H64M36 56H56" stroke-opacity="0.55"/>',
    # a person
    "human": '<circle cx="50" cy="30" r="16"/><path d="M18 88Q20 56 50 56Q80 56 82 88" stroke-opacity="0.55"/>',
    # a letter with a seal
    "seal": '<path d="M12 22H88V80H12Z" stroke-opacity="0.55"/><path d="M12 24L50 52L88 24"/><circle cx="50" cy="62" r="10"/>',
    # bars that grow
    "strength": '<path d="M14 70H28V88H14ZM43 46H57V88H43Z"/><path d="M72 20H86V88H72Z" stroke-opacity="0.55"/>',
    # an arrow that goes round
    "retry": '<path d="M80 34A36 36 0 1 0 86 56"/><path d="M84 12V36H60" stroke-opacity="0.55"/>',
    # three lines side by side
    "parallel": '<path d="M10 24H78M66 12L80 24L66 36M10 76H78M66 64L80 76L66 88"/><path d="M10 50H90" stroke-opacity="0.55"/>',
    # a mask
    "pretend": '<path d="M12 26Q50 14 88 26Q88 78 50 86Q12 78 12 26Z"/><path d="M28 44H42M58 44H72M38 64Q50 72 62 64" stroke-opacity="0.55"/>',
    # a die
    "fake": '<path d="M14 14H86V86H14Z"/><circle cx="34" cy="34" r="4" stroke-opacity="0.55"/><circle cx="66" cy="34" r="4" stroke-opacity="0.55"/><circle cx="50" cy="50" r="4" stroke-opacity="0.55"/><circle cx="34" cy="66" r="4" stroke-opacity="0.55"/><circle cx="66" cy="66" r="4" stroke-opacity="0.55"/>',
    # many that pass, one that does not
    "property": '<circle cx="20" cy="24" r="7" stroke-opacity="0.55"/><circle cx="50" cy="24" r="7" stroke-opacity="0.55"/><circle cx="80" cy="24" r="7" stroke-opacity="0.55"/><circle cx="20" cy="54" r="7" stroke-opacity="0.55"/><circle cx="50" cy="54" r="7" stroke-opacity="0.55"/><path d="M70 44L90 64M90 44L70 64"/><path d="M14 84H86" stroke-opacity="0.55"/>',
    # a gauge
    "pressure": '<path d="M12 72A40 40 0 1 1 88 72"/><path d="M50 64L70 36M12 84H88" stroke-opacity="0.55"/>',
    # a prompt
    "terminal": '<path d="M8 16H92V84H8Z" stroke-opacity="0.55"/><path d="M22 36L36 50L22 64M46 64H68"/>',
    # an arrow down into a box
    "updates": '<path d="M50 8V52M34 38L50 54L66 38"/><path d="M12 46V88H88V46" stroke-opacity="0.55"/>',
    # one that calls and is heard
    "discover": '<circle cx="50" cy="50" r="8"/><path d="M30 30A28 28 0 0 0 30 70M70 30A28 28 0 0 1 70 70"/><path d="M16 16A48 48 0 0 0 16 84M84 16A48 48 0 0 1 84 84" stroke-opacity="0.55"/>',
    # a line away and a line more
    "diff": '<path d="M12 30H60M12 70H60" stroke-opacity="0.55"/><path d="M72 30H92M72 70H92M82 60V80"/>',
    # an arrow back
    "undo": '<path d="M14 36H62A24 24 0 0 1 62 84H36"/><path d="M32 16L12 36L32 56" stroke-opacity="0.55"/>',
    # code with a marker
    "highlight": '<path d="M34 26L12 50L34 74M66 26L88 50L66 74"/><path d="M42 50H58" stroke-opacity="0.55"/>',
    # a root
    "math": '<path d="M8 54H22L36 84L56 16H92"/><path d="M62 46L82 76M82 46L62 76" stroke-opacity="0.55"/>',
    # bars and axes
    "chart": '<path d="M12 10V88H92" stroke-opacity="0.55"/><path d="M28 72V54M48 72V34M68 72V46M86 72V22"/>',
    # boxes joined by lines
    "diagram": '<path d="M10 12H44V36H10ZM56 64H90V88H56Z"/><path d="M27 36V76H56" stroke-opacity="0.55"/>',
    # boxes with a curve between them
    "nodes": '<path d="M8 18H38V44H8ZM62 56H92V82H62Z"/><path d="M38 31C58 31 42 69 62 69" stroke-opacity="0.55"/>',
    # a table with one cell chosen
    "grid": '<path d="M10 14H90V86H10ZM10 38H90M10 62H90M36 14V86M64 14V86" stroke-opacity="0.55"/><path d="M36 38H64V62H36Z"/>',
    # a page with a pen
    "editor": '<path d="M12 12H70V34M12 12V88H46" stroke-opacity="0.55"/><path d="M84 36L94 46L62 80L48 84L52 70Z"/>',
    # a face
    "emoji": '<circle cx="50" cy="50" r="38"/><circle cx="36" cy="42" r="3"/><circle cx="64" cy="42" r="3"/><path d="M32 60Q50 78 68 60" stroke-opacity="0.55"/>',
    # a folded map
    "maps": '<path d="M10 22L36 12L64 22L90 12V78L64 88L36 78L10 88Z"/><path d="M36 12V78M64 22V88" stroke-opacity="0.55"/>',
    # a frame with corners
    "crop": '<path d="M26 6V74H94M6 26H74V94"/><path d="M36 64L50 46L64 62" stroke-opacity="0.55"/>',
    # a line written by hand
    "signature": '<path d="M10 62C22 20 40 20 34 56C30 76 48 58 54 46C58 40 56 64 68 54L88 48"/><path d="M10 84H90" stroke-opacity="0.55"/>',
    # bars of a sound
    "wave": '<path d="M14 42V58M30 28V72M46 12V88"/><path d="M62 32V68M78 22V78M92 44V56" stroke-opacity="0.55"/>',
    # a note of music
    "tags": '<circle cx="28" cy="76" r="13"/><circle cx="74" cy="66" r="13"/><path d="M41 76V24L87 14V66"/><path d="M41 42L87 32" stroke-opacity="0.55"/>',
    # a picture that is not sharp yet
    "blur": '<path d="M12 16H88V84H12Z"/><circle cx="36" cy="40" r="11" stroke-opacity="0.55"/><path d="M20 74Q44 48 60 64T82 60" stroke-opacity="0.55"/>',
    # a page under a glass
    "pdfview": '<path d="M16 8H62L78 24V46M16 8V90H46" stroke-opacity="0.55"/><circle cx="66" cy="66" r="16"/><path d="M78 78L92 92"/>',
    # an open book
    "epub": '<path d="M50 22Q30 10 8 18V80Q30 72 50 84Q70 72 92 80V18Q70 10 50 22Z"/><path d="M50 22V84" stroke-opacity="0.55"/>',
    # a slide on a stand
    "pptx": '<path d="M8 14H92V66H8ZM50 66V80M30 92L50 80L70 92"/><path d="M24 32H60M24 48H46" stroke-opacity="0.55"/>',
    # a curve with its handles
    "vector": '<path d="M14 80C14 30 86 70 86 20"/><path d="M14 80V40M86 20V60" stroke-opacity="0.55"/><circle cx="14" cy="34" r="6" stroke-opacity="0.55"/><circle cx="86" cy="66" r="6" stroke-opacity="0.55"/>',
    # layers over each other
    "scene": '<path d="M50 10L90 30L50 50L10 30Z"/><path d="M10 50L50 70L90 50M10 68L50 88L90 68" stroke-opacity="0.55"/>',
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
