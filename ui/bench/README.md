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

The text screens use Roboto Regular (`../fonts`), kerning, and four glyph positions between
pixels, like a UI would. The reference for the numbers in the changelog was a C program of
the same workloads on stb_truetype v1.28 (the signed-area rasterizer) and plain `-O3` loops
with the same blend arithmetic, run on the same machine.
