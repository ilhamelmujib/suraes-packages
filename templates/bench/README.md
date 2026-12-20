# templates benchmarks

The same three pages rendered by each engine, each in a process of its own, one thread. A
render starts from the data and ends with the page as a string (a `String`, a Go `string`
from a `strings.Builder`, a Rust `String`), so every engine pays for its buffer and the copy
at the end.

| Workload | Renders | What it is |
|---|---:|---|
| `bigtable` | 2,000 | a 100 × 100 table of numbers (`<tr><td>…</td></tr>`), 130 KB: the cost of writing numbers and small pieces of markup |
| `teams` | 1,000,000 | a small page (a title, a list of four teams with an `if`), 239 bytes: the fixed cost of a render |
| `escape` | 100,000 | 100 list items whose title and text are full of `&`, `<`, `>`, `"` and `'`, 10 KB: escaping |

The engines:

- **suraes templates**: [suraes/](suraes/), this package; the templates in
  `suraes/templates/` are turned into `suraes/src/views.sur` by `suraes run tools/views.sur`.
- **templ** v0.3.1118 (Go): [go/](go/), `views.templ`, compiled to Go by `templ generate`.
- **html/template** (Go 1.27): [go/](go/), the standard library; the templates are parsed once,
  before the timing.
- **askama** 0.14.0 (Rust): [rust/](rust/), `templates/*.html`, compiled by a derive macro.
- **sailfish** 0.9.1 (Rust): [rust/](rust/), `templates/*.stpl`, compiled by a derive macro.

Each program prints one line: the workload, the renders, the seconds, 0, 0, and the bytes of
the last render (a check that the engines made the same page).

## Running

```sh
(cd suraes && suraes run tools/views.sur && suraes build)
(cd go && go run github.com/a-h/templ/cmd/templ@v0.3.1118 generate && go build -o gobench .)
(cd rust && cargo build --release)
python3 run.py            # 5 runs each; writes results.json and RESULTS.md
python3 run.py --runs 1 "suraes templates" teams
```

`BENCH_LOCK=/some/dir python3 run.py` waits until it can create that directory and removes
it at the end, so benchmarks of several programs on one machine take turns.
