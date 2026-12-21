# Results

Best of the runs, each library in a process of its own, one thread. A render takes the Markdown text and returns the HTML as a string.

## Time per render (ns, lower is better)

| | suraes markdown | goldmark (Go) | pulldown-cmark (Rust) | comrak (Rust) |
|---|---:|---:|---:|---:|
| docs: twelve READMEs, 130 KB | 574,587 | 1,548,297 | **247,332** | 751,694 |
| inline: emphasis, links, code, 146 KB | 1,066,273 | 2,755,210 | **566,935** | 1,332,354 |
| small: release notes, 174 B | 1,946 | 4,846 | **856** | 2,947 |

## Throughput (MB of Markdown a second, higher is better)

| | suraes markdown | goldmark (Go) | pulldown-cmark (Rust) | comrak (Rust) |
|---|---:|---:|---:|---:|
| docs | 225.8 | 83.8 | **524.6** | 172.6 |
| inline | 136.8 | 52.9 | **257.3** | 109.5 |
| small | 89.4 | 35.9 | **203.3** | 59.0 |

## Bytes of HTML

suraes and comrak write the same bytes. goldmark aligns table cells with `style="text-align:…"` instead of `align`; pulldown-cmark leaves `"` unescaped in text, writes tables without line breaks and has no extension for links without brackets.

| | suraes markdown | goldmark (Go) | pulldown-cmark (Rust) | comrak (Rust) |
|---|---:|---:|---:|---:|
| docs | 167392 | 171506 | 168500 | 167392 |
| inline | 199958 | 199958 | 199958 | 199958 |
| small | 258 | 258 | 258 | 258 |

## CPU and memory

CPU is user+sys of the whole process over the renders; memory is its peak resident size.

| | suraes markdown | goldmark (Go) | pulldown-cmark (Rust) | comrak (Rust) |
|---|---:|---:|---:|---:|
| CPU per render, docs (ns) | 570,000 | 1,895,000 | **245,000** | 745,000 |
| CPU per render, inline (ns) | 1,060,000 | 4,150,000 | **565,000** | 1,325,000 |
| CPU per render, small (ns) | 1,940 | 5,850 | **850** | 2,930 |
| peak memory (MB) | 6.7 | 38.7 | **5.3** | 15.3 |
| binary size (MB) | 0.6 | 3.9 | 1.2 | 1.2 |
