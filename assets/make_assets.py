"""Makes the README artwork in this folder: banners, package icons, and benchmark charts,
each in a light and a dark version (`<picture>` in the READMEs picks one). The look
follows the Suraes website: ink, a mist glow, a fading dot grid, large type.

    python3 assets/make_assets.py

The Suraes mark is Suraes's own (docs/design/logo.md in the Suraes repository). The
logos of products (BRANDS) are from Simple Icons (CC0), that of gRPC from the artwork of the
CNCF; the names and logos are trademarks of their owners, used here only to say what each
package talks to.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

INK, PAPER, MIST, DARK_MIST = "#0b0d0f", "#f4f5f5", "#9fbab4", "#4f6b65"
FONT = "'Avenir Next', Avenir, 'Segoe UI', Inter, -apple-system, Helvetica, Arial, sans-serif"
MONO = "'SF Mono', ui-monospace, Menlo, Consolas, monospace"

MARK = "M59 30A20 20 0 1 0 39 50H61A20 20 0 1 1 41 70"

# brand colour on light, brand colour on dark, path (None: read from <name>-icon.path)
BRANDS = {
    "postgres": ("#4169E1", "#7f9cf5", None),
    "redis": ("#FF4438", "#ff6a5f", None),
    "mysql": ("#4479A1", "#6fa3c7", None),
    "mongodb": ("#47A248", "#5cbf5d", None),
    "kafka": ("#231F20", "#f4f5f5", None),
    "amqp": ("#FF6600", "#ff7f2a", None),
    "nats": ("#27AAE1", "#4dbdeb", None),
    "mqtt": ("#660066", "#c07ac0", None),
    "clickhouse": ("#161616", "#FFCC01", None),
    "openai": ("#101010", "#f4f5f5", None),
    "anthropic": ("#191919", "#f4f5f5", None),
    "hf": ("#FF9D00", "#FFD21E", None),
    "mcp": ("#101010", "#f4f5f5", None),
    "otel": ("#425CC7", "#8397ea", None),
    "s3": ("#569A31", "#74bd4d", None),
    "jwt": ("#101010", "#f4f5f5", None),
    "yaml": ("#CB171E", "#ee5359", None),
    "markdown": ("#101010", "#f4f5f5", None),
    "grpc": ("#244C5A", "#74cbca", None),
    "elasticsearch": ("#005571", "#2fb6c4", None),
    "sqlserver": ("#CC2927", "#ee5a55", None),
    "pulsar": ("#188FFF", "#5AB0FF", None),
    "grafana": ("#F46800", "#F46800", None),
    "keycloak": ("#4D4D4D", "#c9c9c9", None),
    "surrealdb": ("#FF00A0", "#FF5CC4", None),
    "cloudflare": ("#F38020", "#F38020", None),
    "wordpress": ("#21759B", "#3FA3CE", None),
    "shopify": ("#7AB55C", "#95BF47", None),
    "jira": ("#0052CC", "#2684FF", None),
    "gitlab": ("#fc6d26", "#fca326", None),
    "consul": ("#f24c53", "#ff7a80", None),
    "bigquery": ("#669df6", "#8ab4f8", None),
    "parquet": ("#50ABF1", "#7cc3f7", None),
    "ssh": ("#C49A00", "#F2CA30", None),
    "chrome": ("#4285F4", "#8ab4f8", None),
    "prometheus": ("#E6522C", "#ff7a52", None),
    "gcs": ("#4285F4", "#8ab4f8", None),
    "temporal": ("#000000", "#ffffff", None),
    "azblob": ("#0078D4", "#4aa3e8", None),
    "supabase": ("#3ecf8e", "#3fcf8e", None),
    "etcd": ("#419eda", "#7cc0ea", None),
    "pubsub": ("#4285f4", "#aecbfa", None),
    "vault": ("#1a1a1a", "#ffec6e", None),
    "kubernetes": ("#326ce5", "#7aa5f5", None),
    "docker": ("#2496ED", "#4fb0f5", None),
    "firestore": ("#DD2C00", "#ff7a52", None),
    "notion": ("#000000", "#ffffff", None),
    "sentry": ("#362D59", "#a79bd9", None),
    "sheets": ("#34A853", "#6fcf8a", None),
    "influxdb": ("#22ADF6", "#5cc4f9", None),
    "ollama": ("#000000", "#f2f2f2", None),
    "meilisearch": ("#FF5CAA", "#ff8cc4", None),
    "github": ("#181717", "#f5f5f0", None),
    "whatsapp": ("#25D366", "#5fe08f", None),
    "qdrant": ("#DC244C", "#f0708c", None),
    "neo4j": ("#4581C3", "#8fb8e6", None),
    "discord": ("#5865F2", "#8f98f7", None),
    "gemini": ("#8E75B2", "#c3aee3", None),
    "cassandra": ("#1287B1", "#7cc7e2", None),
    "slack": ("#4A154B", "#d9a5dc", None),
    "telegram": ("#26A5E4", "#5cc0f0", None),
    "dynamodb": ("#4053D6", "#8a97f5", None),
    "stripe": ("#635BFF", "#9a95ff", None),
}

# (the strokes of drawn icons, on light and on dark)
STROKES = {DARK_MIST: MIST, "#2f7a55": "#63b98c", "#24544a": "#74b8a8", "#8a4b2a": "#d9966e", "#3a5f95": "#8fb3e6"}

# the version each package's banner shows
VERSIONS = {"postgres": "0.2.0", "redis": "0.2.0", "mysql": "0.2.0"}


def brand_path(name):
    # the icon paths are long: each is kept in <name>-icon.path, next to this script
    return open(os.path.join(HERE, f"{name}-icon.path")).read().strip()


def theme(dark):
    if dark:
        return dict(dark=True, bg="#0b0d0f", line="#23282c", ink=PAPER, soft="#c6cacd",
                    muted="#8d9399", s=PAPER, accent=MIST, accent2="#cddbd8",
                    other="#353b41", dot=MIST, dot_op=0.22, glow_op=0.08,
                    tile="#ffffff", tile_op=0.035, tile_line=MIST, tile_line_op=0.28)
    return dict(dark=False, bg="#fafbfb", line="#dfe2e4", ink=INK, soft="#2f353a",
                muted="#656b71", s=INK, accent=DARK_MIST, accent2="#9fbab4",
                other="#d5d9dc", dot=DARK_MIST, dot_op=0.22, glow_op=0.08,
                tile="#ffffff", tile_op=0.9, tile_line=DARK_MIST, tile_line_op=0.22)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write(name, svg):
    with open(os.path.join(HERE, name), "w") as f:
        f.write(svg + "\n")


def mark(x, y, h, t):
    w = h * 78 / 96
    return (f'<svg x="{x}" y="{y}" width="{w:.1f}" height="{h}" viewBox="11 2 78 96">'
            f'<path fill="none" stroke="{t["s"]}" stroke-width="14.2" d="{MARK}"/></svg>')


def brand(name, x, y, size, t):
    color = BRANDS[name][1] if t["dark"] else BRANDS[name][0]
    if name == "grpc":
        # (a wide logo of many pieces)
        body = open(os.path.join(HERE, "grpc-logo.part.svg")).read().strip()
        return (f'<svg x="{x - 3}" y="{y - 3}" width="{size + 6}" height="{size + 6}" viewBox="-3 103 366 157">'
                f'<g fill="{color}">{body}</g></svg>')
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24">'
            f'<path fill="{color}" d="{brand_path(name)}"/></svg>')


def backdrop(W, H, t, glow_x, glow_y, glow_r):
    """The card: ink (or paper), a mist glow, and a dot grid that fades out from it."""
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs>',
        f'<radialGradient id="glow" cx="{glow_x}" cy="{glow_y}" r="{glow_r}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{MIST}" stop-opacity="{t["glow_op"]}"/>'
        f'<stop offset="1" stop-color="{MIST}" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="fade" cx="{glow_x}" cy="{glow_y}" r="{glow_r * 1.2}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>',
        f'<mask id="dots"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>',
        f'<pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse">'
        f'<circle cx="11" cy="11" r="1.1" fill="{t["dot"]}" fill-opacity="{t["dot_op"]}"/></pattern>',
        f'<linearGradient id="mist" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["accent2"]}"/>'
        f'<stop offset="1" stop-color="{t["accent"]}"/></linearGradient>',
        f'<linearGradient id="edge" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["tile_line"]}" stop-opacity="{t["tile_line_op"] * 1.6:.2f}"/>'
        f'<stop offset="1" stop-color="{t["tile_line"]}" stop-opacity="{t["tile_line_op"] * 0.4:.2f}"/></linearGradient>',
        f'<clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath>',
        '</defs>',
        '<g clip-path="url(#card)">',
        f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
        f'<rect width="{W}" height="{H}" fill="url(#grid)" mask="url(#dots)"/>',
        f'<rect width="{W}" height="{H}" fill="url(#glow)"/>',
        '</g>',
        f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="24" fill="none" stroke="{t["line"]}"/>',
    ]


def tile(x, y, s, t):
    """A glass square for a logo."""
    return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s*0.24:.0f}" fill="{t["tile"]}" fill-opacity="{t["tile_op"]}" '
            f'stroke="url(#edge)" stroke-width="1.5"/>')


def eyebrow(x, y, text, t, anchor="start"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{MONO}" font-size="15" letter-spacing="2.4" '
            f'fill="{t["accent"]}">{esc(text.upper())}</text>')


def headline(x, y, lines, t, size=66):
    out = []
    for i, line in enumerate(lines):
        fill = t["ink"]
        out.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="500" letter-spacing="-1.6" '
                   f'fill="{fill}">{esc(line)}</text>')
        y += size * 1.15
    return out, y


def caption(x, y, text, t, anchor="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{MONO}" font-size="13" letter-spacing="2" '
            f'fill="{t["muted"]}">{esc(text.upper())}</text>')


def package_banner(pkg, product, lines, sub, dark):
    t = theme(dark)
    W, H = 1280, 480
    out = backdrop(W, H, t, 1010, 110, 560)
    out.append(eyebrow(80, 112, f"Suraes packages · {pkg} v{VERSIONS[pkg]}", t))
    words, y = headline(76, 196, lines, t)
    out += words
    out.append(f'<text x="80" y="{y + 4}" font-family="{FONT}" font-size="21" fill="{t["muted"]}">{esc(sub)}</text>')
    out.append(f'<text x="80" y="{y + 58}" font-family="{MONO}" font-size="19" fill="{t["muted"]}">'
               f'<tspan fill="{t["accent"]}">import</tspan> pkg.<tspan fill="{t["ink"]}">{esc(pkg)}</tspan></text>')
    # the two marks, joined
    s = 168
    x1, x2, ty = 812, 1032, 138
    out.append(tile(x1, ty, s, t))
    out.append(tile(x2, ty, s, t))
    out.append(mark(x1 + 38, ty + 26, 116, t))
    out.append(brand(pkg, x2 + 34, ty + 34, 100, t))
    cy, cx = ty + s / 2, (x1 + s + x2) / 2
    out.append(f'<path d="M{x1 + s + 10} {cy}H{x2 - 10}" stroke="{t["accent"]}" stroke-opacity="0.6" stroke-width="1.5" stroke-dasharray="1 6" stroke-linecap="round"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{t["accent"]}" fill-opacity="0.16"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="3.6" fill="{t["accent2"]}"/>')
    out.append(caption(x1 + s / 2, ty + s + 40, "Suraes", t))
    out.append(caption(x2 + s / 2, ty + s + 40, product, t))
    out.append('</svg>')
    write(f"banner-{pkg}-{'dark' if dark else 'light'}.svg", "\n".join(out))


# the packages on the front banner, in rows of eight: the products first
ROOT_PACKAGES = ["postgres", "mysql", "redis", "sqlite", "sqlserver", "mongodb", "dynamodb", "firestore", "supabase", "surrealdb", "elasticsearch", "meilisearch", "clickhouse", "influxdb", "prometheus", "grafana", "chrome", "kafka", "pulsar", "pubsub",
                 "amqp", "nats", "mqtt", "s3", "azblob", "gcs", "bigquery", "stripe", "shopify", "wordpress", "cloudflare", "keycloak", "telegram", "slack", "sheets", "notion", "discord", "github", "gitlab", "jira", "docker", "kubernetes", "etcd", "consul", "temporal", "vault", "ssh", "parquet", "whatsapp", "cassandra", "neo4j", "qdrant", "openai", "ollama", "gemini", "anthropic", "hf", "mcp",
                 "otel", "sentry", "grpc", "jwt", "yaml", "markdown",
                 "web", "websocket", "session", "auth", "passkeys", "oauth", "webhooks", "live", "ratelimit",
                 "templates", "ui", "smtp", "push", "jobs", "lease", "cache", "pgvector", "embed",
                 "pdf", "docx", "xlsx", "image", "zstd"]


def package_glyph(pkg, x, y, size, t):
    """The inside of a package's icon (icon-<pkg>.svg, from make_glyph_icons.py and
    icon()), without its own tile."""
    src = open(os.path.join(HERE, f"icon-{pkg}.svg")).read()
    body = src.split(">", 1)[1].rsplit("</svg>", 1)[0]
    lines = [l for l in body.strip().splitlines() if not l.startswith("<rect")]
    if t["dark"]:
        light, dark, _ = BRANDS.get(pkg, ("", "", None))
        swaps = {light: dark} if light else STROKES
        lines = [re.sub("#[0-9a-zA-Z]{6}", lambda m: swaps.get(m.group(), m.group()), l) for l in lines]
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 64 64">'
            + "".join(lines) + "</svg>")


def root_banner(dark):
    t = theme(dark)
    W, H = 1280, 480
    out = backdrop(W, H, t, 990, 130, 560)
    out.append(mark(80, 78, 58, t))
    out.append(f'<text x="138" y="122" font-family="{FONT}" font-size="32" font-weight="500" fill="{t["ink"]}">Suraes</text>')
    out.append(f'<text x="242" y="122" font-family="{FONT}" font-size="19" fill="{t["accent"]}">packages</text>'
               .replace(FONT, MONO))
    words, y = headline(76, 234, ["Eighty-seven packages,", "written in Suraes."], t, size=60)
    out += words
    out.append(f'<text x="80" y="{y + 4}" font-family="{FONT}" font-size="21" fill="{t["muted"]}">'
               f'Databases, messaging, the web and AI. No C library, no OpenSSL.</text>')
    # ten in a row, in the middle of the height
    n, s, gap, x0 = 10, 41, 7, 750
    rows = (len(ROOT_PACKAGES) + n - 1) // n
    y0 = (H - rows * (s + gap) + gap) // 2
    for i, pkg in enumerate(ROOT_PACKAGES):
        x = x0 + (i % n) * (s + gap)
        yy = y0 + (i // n) * (s + gap)
        out.append(tile(x, yy, s, t))
        out.append(package_glyph(pkg, x + 5, yy + 5, s - 10, t))
    out.append('</svg>')
    write(f"banner-root-{'dark' if dark else 'light'}.svg", "\n".join(out))


# the example projects, from the first program to the flagship, with the packages each uses
EXAMPLES = [
    ("hello", "first web app", ["web"]),
    ("uptime", "CLI monitor", ["yaml", "sqlite", "smtp"]),
    ("notes-service", "REST API", ["web", "jwt", "postgres", "redis"]),
    ("docs-qa", "RAG over your docs", ["web", "postgres", "openai"]),
    ("payments-webhook", "webhook + outbox", ["web", "postgres", "nats"]),
    ("shop-mcp", "MCP server", ["mcp", "sqlite"]),
    ("helpdesk", "flagship", ["web", "websocket", "postgres", "redis", "openai", "s3"]),
    ("helpdesk-mobile", "its iOS + Android app", ["ui"]),
]


def examples_banner(dark):
    """The banner of examples/README.md: the headline on the left, the ladder of
    projects on the right, each with the packages it uses."""
    t = theme(dark)
    W, H = 1280, 480
    out = backdrop(W, H, t, 990, 130, 560)
    out.append(mark(80, 78, 58, t))
    out.append(f'<text x="138" y="122" font-family="{FONT}" font-size="32" font-weight="500" fill="{t["ink"]}">Suraes</text>')
    out.append(f'<text x="242" y="122" font-family="{MONO}" font-size="19" fill="{t["accent"]}">examples</text>')
    words, y = headline(76, 234, ["Real projects,", "built with Suraes."], t, size=60)
    out += words
    out.append(f'<text x="80" y="{y + 4}" font-family="{FONT}" font-size="21" fill="{t["muted"]}">'
               f'From a first web app to a multi-tenant AI helpdesk.</text>')
    out.append(f'<text x="80" y="{y + 40}" font-family="{FONT}" font-size="21" fill="{t["muted"]}">'
               f'Every one tested and run by CI.</text>')
    x0, y0, rh, rw = 700, 32, 52, 540
    for i, (name, what, pkgs) in enumerate(EXAMPLES):
        yy = y0 + i * rh
        flagship = name == "helpdesk"
        out.append(f'<rect x="{x0}" y="{yy}" width="{rw}" height="{rh - 9}" rx="12" fill="{t["tile"]}" '
                   f'fill-opacity="{t["tile_op"]}" stroke="{t["accent"] if flagship else "url(#edge)"}" '
                   f'stroke-opacity="{0.7 if flagship else 1}" stroke-width="1.2"/>')
        out.append(f'<text x="{x0 + 18}" y="{yy + 30}" font-family="{MONO}" font-size="13" fill="{t["accent"]}">{i:02d}</text>')
        out.append(f'<text x="{x0 + 52}" y="{yy + 30}" font-family="{MONO}" font-size="17" '
                   f'fill="{t["ink"]}">{esc(name)}</text>')
        out.append(f'<text x="{x0 + 262}" y="{yy + 30}" font-family="{FONT}" font-size="14" '
                   f'fill="{t["muted"]}">{esc(what)}</text>')
        g = 30
        for k, pkg in enumerate(reversed(pkgs)):
            out.append(package_glyph(pkg, x0 + rw - 14 - (k + 1) * (g + 2), yy + (rh - 9 - g) / 2, g, t))
    out.append('</svg>')
    write(f"banner-examples-{'dark' if dark else 'light'}.svg", "\n".join(out))


def icon(pkg):
    t = theme(False)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">',
           '<rect x="0.5" y="0.5" width="63" height="63" rx="16" fill="#fafbfb" stroke="#dfe2e4"/>', brand(pkg, 14, 14, 36, t), '</svg>']
    write(f"icon-{pkg}.svg", "\n".join(out))


# the language of each client, named as in Suraes's own benchmarks
LANG = {"hiredis": "C", "libpq": "C", "redis-rs": "Rust", "tokio-postgres": "Rust", "deadpool": "Rust",
        "go-redis": "Go", "pgx": "Go", "pgxpool": "Go", "ioredis": "JavaScript", "node-postgres": "JavaScript",
        "redis-py": "Python", "psycopg": "Python", "libmysqlclient": "C", "MariaDB Connector/C": "C",
        "mysql crate": "Rust", "mysql_async": "Rust", "go-sql-driver": "Go", "mysql2": "JavaScript",
        "mysqlclient": "Python"}


def chart(pkg, eyebrow_text, title, note, rows, dark):
    """rows: (workload, Suraes ms, [(client, ms), …]): Suraes against the fastest other."""
    t = theme(dark)
    W = 1280
    top, row_h = 206, 68
    H = top + row_h * len(rows) + 70
    out = backdrop(W, H, t, W - 140, 30, 700)
    out.append(eyebrow(64, 74, eyebrow_text, t))
    out.append(f'<text x="62" y="132" font-family="{FONT}" font-size="46" font-weight="500" letter-spacing="-1.2" fill="{t["ink"]}">'
               f'{esc(title[0])}<tspan fill="{t["ink"]}">{esc(title[1])}</tspan>{esc(title[2])}</text>')
    out.append(f'<rect x="64" y="160" width="24" height="7" rx="3.5" fill="url(#mist)"/>')
    out.append(f'<text x="98" y="168" font-family="{FONT}" font-size="16" fill="{t["soft"]}">Suraes</text>')
    out.append(f'<rect x="172" y="160" width="24" height="7" rx="3.5" fill="{t["other"]}"/>')
    out.append(f'<text x="206" y="168" font-family="{FONT}" font-size="16" fill="{t["soft"]}">the fastest client of C, Rust, Go, JavaScript, Python</text>')
    out.append(f'<text x="{W - 64}" y="168" text-anchor="end" font-family="{FONT}" font-size="16" fill="{t["muted"]}">milliseconds · lower is better</text>')
    out.append(f'<line x1="64" y1="{top - 8}" x2="{W - 64}" y2="{top - 8}" stroke="{t["line"]}"/>')
    bar_x, bar_w = 280, 560
    for i, (work, ms, others) in enumerate(rows):
        y = top + i * row_h
        best_name, best_ms = min(others, key=lambda o: o[1])
        scale = bar_w / max(ms, best_ms)
        out.append(f'<line x1="64" y1="{y + row_h - 8}" x2="{W - 64}" y2="{y + row_h - 8}" stroke="{t["line"]}"/>')
        out.append(f'<text x="64" y="{y + 36}" font-family="{FONT}" font-size="21" fill="{t["ink"]}">{esc(work)}</text>')
        b1, b2 = y + 15, y + 35
        out.append(f'<rect x="{bar_x}" y="{b1}" width="{ms * scale:.1f}" height="8" rx="4" fill="url(#mist)"/>')
        out.append(f'<text x="{bar_x + ms * scale + 12:.1f}" y="{b1 + 8}" font-family="{FONT}" font-size="15" font-weight="600" fill="{t["ink"]}">{fmt(ms)}</text>')
        out.append(f'<rect x="{bar_x}" y="{b2}" width="{best_ms * scale:.1f}" height="8" rx="4" fill="{t["other"]}"/>')
        out.append(f'<text x="{bar_x + best_ms * scale + 12:.1f}" y="{b2 + 8}" font-family="{FONT}" font-size="15" fill="{t["muted"]}">'
                   f'{fmt(best_ms)} · {esc(LANG[best_name])} {esc(best_name)}</text>')
        out.append(f'<text x="{W - 64}" y="{y + 40}" text-anchor="end" font-family="{FONT}" font-size="30" font-weight="500" '
                   f'letter-spacing="-0.5" fill="{t["accent"]}">{best_ms / ms:.2f}×</text>')
    out.append(f'<text x="64" y="{H - 30}" font-family="{FONT}" font-size="15" fill="{t["muted"]}">{esc(note)}</text>')
    out.append('</svg>')
    write(f"bench-{pkg}-{'dark' if dark else 'light'}.svg", "\n".join(out))


def fmt(ms):
    return f"{ms:.0f} ms" if ms >= 100 else f"{ms:.1f} ms"


REDIS_LINUX = [
    ("set", 269, [("hiredis", 459), ("go-redis", 638), ("redis-rs", 457), ("ioredis", 605), ("redis-py", 750)]),
    ("get", 271, [("hiredis", 454), ("go-redis", 630), ("redis-rs", 458), ("ioredis", 602), ("redis-py", 723)]),
    ("mget", 22.7, [("hiredis", 29.1), ("go-redis", 32.1), ("redis-rs", 42.1), ("ioredis", 38.1), ("redis-py", 76.2)]),
    ("pipeline", 17.9, [("hiredis", 35.5), ("go-redis", 25.4), ("redis-rs", 32.0), ("ioredis", 100.1), ("redis-py", 201.6)]),
    ("big values", 16.9, [("hiredis", 29.1), ("go-redis", 37.4), ("redis-rs", 34.9), ("ioredis", 44.0), ("redis-py", 32.7)]),
    ("hgetall", 43.4, [("hiredis", 79.7), ("go-redis", 84.1), ("redis-rs", 120.4), ("ioredis", 124.1), ("redis-py", 108.9)]),
    ("lrange", 51.8, [("hiredis", 85.9), ("go-redis", 76.0), ("redis-rs", 153.3), ("ioredis", 107.0), ("redis-py", 74.6)]),
]

PG_LINUX = [
    ("point queries", 334, [("libpq", 654), ("pgx", 820), ("tokio-postgres", 671), ("psycopg", 643), ("node-postgres", 686)]),
    ("rows", 180, [("libpq", 255), ("pgx", 188), ("tokio-postgres", 185), ("psycopg", 563), ("node-postgres", 300)]),
    ("rows into structs", 178, [("pgx", 241), ("tokio-postgres", 209), ("psycopg", 372), ("node-postgres", 357)]),
    ("rows by name", 177, [("libpq", 293), ("pgx", 272), ("tokio-postgres", 212), ("psycopg", 557), ("node-postgres", 373)]),
    ("inserts", 172, [("libpq", 336), ("pgx", 348), ("tokio-postgres", 345), ("psycopg", 334), ("node-postgres", 372)]),
    ("pipeline", 12.3, [("libpq", 13.2), ("pgx", 16.7), ("tokio-postgres", 59.1), ("psycopg", 71.2), ("node-postgres", 372)]),
    ("COPY", 28.7, [("libpq", 38.0), ("pgx", 32.5), ("tokio-postgres", 29.1), ("psycopg", 37.9), ("node-postgres", 38.7)]),
    ("pool, 16 tasks", 238, [("pgxpool", 325), ("deadpool", 268), ("node-postgres", 441)]),
]

MYSQL_LINUX = [
    ("point queries", 344, [("MariaDB Connector/C", 626), ("go-sql-driver", 662), ("mysql crate", 738), ("mysqlclient", 756), ("mysql2", 812)]),
    ("rows", 102, [("MariaDB Connector/C", 110), ("go-sql-driver", 123), ("mysql crate", 106), ("mysqlclient", 411), ("mysql2", 218)]),
    ("rows into structs", 107, [("go-sql-driver", 123), ("mysql crate", 115), ("MariaDB Connector/C", 132), ("mysqlclient", 390), ("mysql2", 230)]),
    ("rows by name", 100, [("MariaDB Connector/C", 111), ("go-sql-driver", 136), ("mysql crate", 108), ("mysqlclient", 364), ("mysql2", 203)]),
    ("inserts", 194, [("MariaDB Connector/C", 343), ("go-sql-driver", 358), ("mysql crate", 400), ("mysqlclient", 430), ("mysql2", 438)]),
    ("batch inserts", 75.0, [("MariaDB Connector/C", 343), ("go-sql-driver", 364), ("mysql crate", 403), ("mysqlclient", 428), ("mysql2", 416)]),
    ("LOAD DATA", 129, [("MariaDB Connector/C", 132), ("go-sql-driver", 136), ("mysql crate", 133), ("mysqlclient", 181), ("mysql2", 129)]),
    ("pool, 16 tasks", 250, [("go-sql-driver", 292), ("mysql crate", 947), ("mysql2", 404), ("mysqlclient", 1664)]),
]

if __name__ == "__main__":
    for name in BRANDS:
        icon(name)
    for dark in (False, True):
        root_banner(dark)
        examples_banner(dark)
        package_banner("postgres", "PostgreSQL", ["PostgreSQL,", "in pure Suraes."],
                       "No libpq, no OpenSSL. TLS 1.3, pools, migrations, COPY.", dark)
        package_banner("redis", "Redis", ["Redis,", "in pure Suraes."],
                       "No hiredis, no OpenSSL. TLS, pools, pub/sub, Lua scripts.", dark)
        package_banner("mysql", "MySQL", ["MySQL,", "in pure Suraes."],
                       "No libmysqlclient, no OpenSSL. TLS, pools, migrations, LOAD DATA.", dark)
        chart("mysql", "benchmark · linux · mysql 8.0 · median of 3", ("Up to ", "4.6× faster", " than any other client"),
              "Each row: Suraes against the fastest of MariaDB Connector/C, the mysql crate, go-sql-driver, mysql2 and mysqlclient.", MYSQL_LINUX, dark)
        chart("redis", "benchmark · linux · redis 7 · best of 5", ("", "1.3–1.8× faster", " in every workload"),
              "Each row: Suraes against the fastest of hiredis, redis-rs, go-redis, ioredis and redis-py.", REDIS_LINUX, dark)
        chart("postgres", "benchmark · linux · postgresql 17 · median of 3", ("The ", "fastest", " in every workload"),
              "Each row: Suraes against the fastest of libpq, tokio-postgres, pgx, node-postgres and psycopg.", PG_LINUX, dark)
