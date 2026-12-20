# markdown benchmarks

The same Markdown rendered to HTML by each library, each in a process of its own, one
thread. A render starts from the Markdown text and ends with the HTML as a string (a
`String`, a Go `string`, a Rust `String`), with the GitHub extensions on (tables,
strikethrough, task lists; links without brackets where the library has them) and raw
HTML passed through.

| Workload | Renders | What it is |
|---|---:|---|
| `docs` | 2,000 | [data/docs.md](data/docs.md): the READMEs of this repository and eleven of its packages, 130 KB of headings, lists, tables, code blocks and links: what a docs site renders |
| `inline` | 2,000 | [data/inline.md](data/inline.md): 400 paragraphs full of emphasis, strong emphasis, code spans, links, strikethrough and entities, 146 KB: the inline parser |
| `small` | 1,000,000 | [data/small.md](data/small.md): release notes of 174 bytes: the fixed cost of a render, as for comments or chat messages |

The libraries:

- **suraes markdown**: [suraes/](suraes/), this package, `markdown.toHtml(s)`.
- **goldmark** v1.8.8 (Go): [go/](go/), with `extension.GFM` and `html.WithUnsafe()`.
- **pulldown-cmark** 0.13.6 (Rust): [rust/](rust/), tables, strikethrough and task lists on;
  it has no links without brackets.
- **comrak** 1.4.0 (Rust): [rust/](rust/), a port of GitHub's cmark-gfm, with table,
  strikethrough, autolink and tasklist on and `unsafe` (raw HTML kept).

Each program prints one line: the workload, the renders, the seconds, 0, 0, and the bytes of
the last render (a check that the libraries made the same page). With `MDBENCH_OUT=file`
set, it also writes the last render to that file, so the pages can be compared.

## Running

```sh
(cd suraes && suraes build)
(cd go && go build -o gobench .)
(cd rust && cargo build --release)
python3 run.py            # 5 runs each; writes results.json and RESULTS.md
python3 run.py --runs 1 "suraes markdown" docs
```

`BENCH_LOCK=/some/dir python3 run.py` waits until it can create that directory and removes
it at the end, so benchmarks of several programs on one machine take turns.
