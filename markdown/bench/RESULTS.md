# Results

Best of the runs, each library in a process of its own, one thread. A render takes the Markdown text and returns the HTML as a string.

## Time per render (ns, lower is better)

| | suraes markdown | goldmark (Go) | pulldown-cmark (Rust) | comrak (Rust) |
|---|---:|---:|---:|---:|
| docs: twelve READMEs, 130 KB | 1,505,683 | 1,557,383 | **286,865** | 776,496 |
| inline: emphasis, links, code, 146 KB | 3,150,689 | 2,765,122 | **623,689** | 1,267,896 |
| small: release notes, 174 B | 3,933 | 5,185 | **991** | 2,704 |

## Throughput (MB of Markdown a second, higher is better)

| | suraes markdown | goldmark (Go) | pulldown-cmark (Rust) | comrak (Rust) |
|---|---:|---:|---:|---:|
| docs | 86.2 | 83.3 | **452.3** | 167.1 |
| inline | 46.3 | 52.7 | **233.8** | 115.0 |
| small | 44.2 | 33.6 | **175.5** | 64.3 |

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
| CPU per render, docs (ns) | 1,500,000 | 1,890,000 | **285,000** | 775,000 |
| CPU per render, inline (ns) | 3,135,000 | 4,055,000 | **620,000** | 1,260,000 |
| CPU per render, small (ns) | 3,910 | 6,210 | **990** | 2,690 |
| peak memory (MB) | 6.3 | 17.7 | **5.4** | 16.6 |
| binary size (MB) | 0.6 | 3.9 | 1.2 | 1.2 |
