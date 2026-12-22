# Benchmarks of the text and 2D engine

`suraes/src/main.sur` times `src/font.sur` and `src/raster.sur` on a phone-sized screen
(1179 × 2556, BGRA). Each workload prints its name, the best time in milliseconds (at least
`n` runs and 150 ms), and a number that keeps the work from being optimized away.

| Workload | What it does |
|---|---|
| `ascii_cold_17` | outline decode and rasterization of the 95 printable ASCII glyphs at 17 px, no cache |
| `ascii_warm_17` | the same 95 glyphs from the glyph cache |
| `fill_screen` | an opaque fill of the whole screen |
| `fill_screen_alpha` | a translucent fill of the whole screen (a blend of every pixel) |
| `roundrect_12_cards` | 12 anti-aliased rounded rectangles, 1107 × 176, radius 48 |
| `roundrect_stroke_12` | the same as 3 px outlines |
| `text_40_cold_51` / `_17` | a screen of 40 lines of about 65 characters (51 px: a phone at 3x; 17 px), with an empty glyph cache: layout, rasterizing, drawing |
| `text_40_warm_51` / `_17` | the same screen again, glyphs cached (clear, layout and blend) |
| `measure_40_17` | `measure` of 40 lines wrapped to 300 px |
| `scroll_copy` | `copyRect` of the screen up by 120 rows |
| `blit_full` / `blit_full_blend` | a copy, and a source-over blend, of the whole screen to another surface |

```sh
sh run.sh        # builds, takes the lock (BENCH_LOCK), runs each workload 3 times, prints the median
```

`run.sh` also runs the two frame workloads below (from `frames/`), appending their medians to
the same list. It is run by hand on the reference machine before a release, not by CI: CI
machines vary too much for the millisecond numbers to mean anything (and GitHub Actions on
this repository is refused for billing today).

## Frames, without a window (`frames/`)

`frames/src/main.sur` builds a screen the way an app does — a header, a field and a `list` of
1,000 rows (a text and a button each) — makes a `Ui`, resizes it to 390 × 844, and times each
frame as a host times one: `prepare()` (layout and the damaged region), then `paint()` into a
`Surface` at scale 3. No window, no GPU, no copy to a screen.

| Workload | What it does |
|---|---|
| `frames_list_scroll` | 600 frames, scrolling 8 points back and forth each frame |
| `frames_rotate` | 600 frames, resizing between 390 × 844 and 844 × 390 each frame |

Each line is `name median_ms p99_ms frames`. `SURAES_FRAMES` sets the frame count (600).

## Hot reload (`reload/`)

`reload/run.sh` copies `ui/examples/todo.sur` into a scratch folder, starts `app mcp` on it,
speaks MCP on its standard input, edits `src/main.sur` (a comment) and calls `reload`,
timing each call. It prints `reload_ms median p99 n` and the raw times. `RELOADS` sets how
many (5). This measures the same thing a coding agent waits for, compiler and load included.

## The gate (`gate.sh`)

```sh
sh gate.sh                  # compare with baseline.txt, refuse over a limit
sh gate.sh --update         # write baseline.txt from this run
sh gate.sh --update --note "what the size buys"   # ... with a line in ui/CHANGELOG.md
```

It runs the rasterizer bench, the frame bench, the reload bench and the size of the todo
library (the Android one when an NDK is found, else this machine's `aarch64` object), then
refuses (exit 1) when a value is 15% slower than `baseline.txt`, over an Alpha limit of
[benchmarks.md](../../docs/multiplatform/benchmarks.md#targets), or the library is 3% larger
with no note in `ui/CHANGELOG.md`. `SKIP_RELOAD=1` and `SKIP_SIZE=1` leave those out for a
quick run.

On 22 December 2026 the gate refuses the tree it was written on: hot reload medians 8.3 to
8.7 s against the Alpha limit of 2 s (WP-03, the compiler).

The text screens use Roboto Regular (`../fonts`), kerning, and four glyph positions between
pixels, like a UI would. The reference for the numbers in the changelog was a C program of
the same workloads on stb_truetype v1.28 (the signed-area rasterizer) and plain `-O3` loops
with the same blend arithmetic, run on the same machine.
