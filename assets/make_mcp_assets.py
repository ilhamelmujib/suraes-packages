"""Makes the README artwork of the mcp package: banners, the icon, and the benchmark chart,
each in a light and a dark version, in the look of make_assets.py (which it imports).

    python3 assets/make_mcp_assets.py

(To be merged into make_assets.py: `package_banner` there wants a brand icon in
`<name>-icon.path`; MCP has no Simple Icons entry, so this draws a plain glyph of its own:
two nodes and the line between them.)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_assets as m  # noqa: E402

HERE = m.HERE
VERSION = "0.1.0"


def glyph(x, y, size, t):
    """Two nodes joined by a line: a client and a server."""
    color = t["accent"]
    u = size / 100
    return (f'<g transform="translate({x} {y}) scale({u})" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round">'
            f'<circle cx="24" cy="50" r="14"/><circle cx="76" cy="50" r="14"/><path d="M38 50H62"/>'
            f'<path d="M24 22V10M76 90V78" stroke-opacity="0.45"/></g>')


def banner(dark):
    t = m.theme(dark)
    W, H = 1280, 480
    out = m.backdrop(W, H, t, 1010, 110, 560)
    out.append(m.eyebrow(80, 112, f"suraes packages · mcp v{VERSION}", t))
    words, y = m.headline(76, 196, ["MCP, the Model", "Context Protocol."], t, size=60)
    out += words
    out.append(f'<text x="80" y="{y + 4}" font-family="{m.FONT}" font-size="21" fill="{t["muted"]}">'
               f'A server and a client, both eras, stdio and HTTP. No SDK, no C library.</text>')
    out.append(f'<text x="80" y="{y + 58}" font-family="{m.MONO}" font-size="19" fill="{t["muted"]}">'
               f'<tspan fill="{t["accent"]}">import</tspan> pkg.<tspan fill="{t["ink"]}">mcp</tspan></text>')
    s = 168
    x1, x2, ty = 812, 1032, 138
    out.append(m.tile(x1, ty, s, t))
    out.append(m.tile(x2, ty, s, t))
    out.append(m.mark(x1 + 38, ty + 26, 116, t))
    out.append(glyph(x2 + 30, ty + 30, 108, t))
    cy, cx = ty + s / 2, (x1 + s + x2) / 2
    out.append(f'<path d="M{x1 + s + 10} {cy}H{x2 - 10}" stroke="{t["accent"]}" stroke-opacity="0.6" stroke-width="1.5" stroke-dasharray="1 6" stroke-linecap="round"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{t["accent"]}" fill-opacity="0.16"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="3.6" fill="{t["accent2"]}"/>')
    out.append(m.caption(x1 + s / 2, ty + s + 40, "suraes", t))
    out.append(m.caption(x2 + s / 2, ty + s + 40, "MCP", t))
    out.append('</svg>')
    m.write(f"banner-mcp-{'dark' if dark else 'light'}.svg", "\n".join(out))


def icon():
    t = m.theme(False)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">',
           '<rect x="0.5" y="0.5" width="63" height="63" rx="16" fill="#fbfaf6" stroke="#e4e1d6"/>', glyph(14, 14, 36, t), '</svg>']
    m.write("icon-mcp.svg", "\n".join(out))


def chart(rows, dark):
    """rows: (workload, suraes calls/s, [(sdk, calls/s), …]): suraes against the fastest other SDK."""
    t = m.theme(dark)
    W = 1280
    top, row_h = 206, 68
    H = top + row_h * len(rows) + 70
    out = m.backdrop(W, H, t, W - 140, 30, 700)
    out.append(m.eyebrow(64, 74, "benchmark · macOS · median of 5 · modern revision", t))
    out.append(f'<text x="62" y="132" font-family="{m.FONT}" font-size="46" font-weight="500" letter-spacing="-1.2" fill="{t["ink"]}">'
               f'<tspan fill="url(#brass)">More calls a second</tspan> than every official SDK</text>')
    out.append(f'<rect x="64" y="160" width="24" height="7" rx="3.5" fill="url(#brass)"/>')
    out.append(f'<text x="98" y="168" font-family="{m.FONT}" font-size="16" fill="{t["soft"]}">suraes</text>')
    out.append(f'<rect x="172" y="160" width="24" height="7" rx="3.5" fill="{t["other"]}"/>')
    out.append(f'<text x="206" y="168" font-family="{m.FONT}" font-size="16" fill="{t["soft"]}">the fastest official SDK (Rust, Go, TypeScript, Python)</text>')
    out.append(f'<text x="{W - 64}" y="168" text-anchor="end" font-family="{m.FONT}" font-size="16" fill="{t["muted"]}">tool calls a second · higher is better</text>')
    out.append(f'<line x1="64" y1="{top - 8}" x2="{W - 64}" y2="{top - 8}" stroke="{t["line"]}"/>')
    bar_x, bar_w = 340, 520
    for i, (work, ours, others) in enumerate(rows):
        y = top + i * row_h
        best_name, best = max(others, key=lambda o: o[1])
        scale = bar_w / max(ours, best)
        out.append(f'<line x1="64" y1="{y + row_h - 8}" x2="{W - 64}" y2="{y + row_h - 8}" stroke="{t["line"]}"/>')
        out.append(f'<text x="64" y="{y + 36}" font-family="{m.FONT}" font-size="21" fill="{t["ink"]}">{m.esc(work)}</text>')
        b1, b2 = y + 15, y + 35
        out.append(f'<rect x="{bar_x}" y="{b1}" width="{ours * scale:.1f}" height="8" rx="4" fill="url(#brass)"/>')
        out.append(f'<text x="{bar_x + ours * scale + 12:.1f}" y="{b1 + 8}" font-family="{m.FONT}" font-size="15" font-weight="600" fill="{t["ink"]}">{ours:,.0f}</text>')
        out.append(f'<rect x="{bar_x}" y="{b2}" width="{best * scale:.1f}" height="8" rx="4" fill="{t["other"]}"/>')
        out.append(f'<text x="{bar_x + best * scale + 12:.1f}" y="{b2 + 8}" font-family="{m.FONT}" font-size="15" fill="{t["muted"]}">{best:,.0f} · {m.esc(best_name)}</text>')
        out.append(f'<text x="{W - 64}" y="{y + 40}" text-anchor="end" font-family="{m.FONT}" font-size="30" font-weight="500" '
                   f'letter-spacing="-0.5" fill="{t["accent"]}">{ours / best:.2f}×</text>')
    out.append(f'<text x="64" y="{H - 30}" font-family="{m.FONT}" font-size="15" fill="{t["muted"]}">Each row: suraes against the fastest of rmcp (Rust), go-sdk (Go), the TypeScript SDK and the Python SDK, the same driver for all.</text>')
    out.append('</svg>')
    m.write(f"bench-mcp-{'dark' if dark else 'light'}.svg", "\n".join(out))


if __name__ == "__main__":
    # the rows come from bench/results/raw.jsonl (median of the runs), modern revision
    raw = os.path.join(HERE, "..", "mcp", "bench", "results", "raw.jsonl")
    rows = [json.loads(l) for l in open(raw)]
    rows = [r for r in rows if r["rep"] > 0 and r["era"] == "modern"]
    import statistics
    scen = ["stdio sequential", "stdio pipelined", "stdio pipelined, 10 KB", "http sequential", "http 16 connections", "http 16 connections, 10 KB"]
    names = {"rust": "Rust rmcp", "go": "Go go-sdk", "typescript": "TypeScript", "python": "Python"}
    table = []
    for sc in scen:
        by = {}
        for r in rows:
            if r["scenario"] == sc:
                by.setdefault(r["server"], []).append(r["per_second"])
        med = {k: statistics.median(v) for k, v in by.items()}
        table.append((sc, med["suraes"], [(names[k], v) for k, v in med.items() if k != "suraes"]))
    for dark in (False, True):
        banner(dark)
        chart(table, dark)
    icon()
