# Benchmarks and performance targets

Part of the [multiplatform PRD](PRD.md). Everything under "Measured" was run on 22 December
2026, unless it says 23 December. No figure here comes from a phone, a simulator or an emulator.

**Reference machine:** Apple M5, 10 cores, 16 GB, macOS 26.6.2, Xcode 27.3, Android NDK 28.2,
build-tools 36.0.0. Compiler: Suraes 0.7.0-dev at `c0e2a914`. Package: `71c1e7c` (one commit
before fonts and drag and drop). Load average 1.5 to 3 for the rows marked *quiet*.

## Measured

### Hot reload

The todo example under `app mcp`, the headless agent host. *Quiet.*

**23 December 2026** (Suraes `3cfddf21`):

| | Result |
|---|---|
| A reload of todo, ten in a row | 1,693 to 1,889 ms; **median 1.8 s** |
| A reload of `examples/helpdesk-mobile`, five in a row | 1,796 to 1,928 ms; median 1.8 s |
| A reload of an app of 200 screens, 60,213 lines, three in a row | 5,163 to 5,259 ms; median 5.2 s |
| The same with 560 screens, 168,483 lines, three in a row | 15.2 to 16.8 s; median 16.3 s |
| Of which compiling todo | about 1.6 s |
| Memory of the host after 50 reloads | 11.0 MB, from 9.0 |

**27 December 2026.** Since Suraes `c04f4c72` a build at a save makes only the machine code of the functions
that changed. The same script with the compiler before and after it, one after the other. *Not quiet* (load
average 7 to 10), so compare the two rows with each other and not with the table above:

| | Result |
|---|---|
| A reload of todo, five in a row, before | 4,967 to 5,286 ms; median 5.0 s |
| The same, after | 1,970 to 2,080 ms; **median 2.0 s** |
| From a key typed in Surinity, the IDE for Suraes, to the changed app in its preview, before and after | 5.8 s and 2.4 s |

The compiler uses every core and does less work twice. The rest came from macOS, which scans each
new library for 0.5 to 0.8 s when it is first opened: the dev host now maps it itself
(`ui/src/devload.sur`). And the agent host stops waiting when nothing on the screen moves. In the iOS
simulator the app tool said 1.6 to 1.7 s for a build. The large app, its build times and its sizes
are in [ui/bench/README.md](../../ui/bench/README.md#a-large-app-large).

**22 December 2026**, before that work:

| Step | Result |
|---|---|
| From nothing to the first answer (host, runtime and app are built) | 19.2 s |
| A reload, five in a row | 7,978 · 8,073 · 8,101 · 8,509 · 8,594 ms; **median 8.1 s** |
| Of which compiling (`suraes build --lib`), three runs | 7.06 · 7.09 · 7.11 s |
| `suraes check` on the same project | 2.4 s |
| Reading the screen, then a screenshot (first call each) | 365 ms, 410 ms |

The compiler accounts for about 7 of the 8 seconds: `ui` (39,000 lines) is compiled again on each
save. The windowed and Android `dev` commands were not timed; they use the same compile step.

### Size

One architecture (arm64), stripped.

| App | Android library | Android APK (debug) | iOS program |
|---|---|---|---|
| counter | - | 6,230,460 | - |
| todo | 6,233,360 | 6,259,132 | 4,169,536 |
| gallery (most widgets) | 6,257,984 | about 6.28 MB | 4,179,520 (simulator) |
| helpdesk-mobile | - | 6,451,644 | about 4.3 MB, the whole `.app` (simulator) |
| *a one-line console program* | | | *186,584 (macOS)* |

- **Compressed:** `gzip -9` of the todo library is 1.80 MB on Android and 1.28 MB on iOS. That is
  a hint of the download, not a store's own figure.
- **Nothing is left out.** The counter is as large as the gallery, so code an app never calls is
  still in it (WP-09).
- **Android is 1.5 times iOS**, and 99% of both is one section, `.text`. The cause is not known.
- `ui/README.md` says the APK is 2.2 MB. That is out of date.

### Building

| Target | Time (one run, load 3) | Compiler's peak memory |
|---|---|---|
| macOS arm64 | 7.0 s | 819 MB |
| iOS | 12.7 s | 831 MB |
| Android arm64 | 10.2 s | 829 MB |

### Frames, without a window

A 390 × 844 screen at 3x, a list of 1,000 rows (a list item, an avatar and a badge each). CPU
drawing only: no display, no copy to the screen. Three runs, *quiet*.

| | median | p95 | p99 |
|---|---|---|---|
| Scrolling 7 points a frame, 1,000 frames | 0.45 to 0.46 ms | 0.51 to 0.54 | 0.54 to 0.62 |
| A tap (both of its frames) | 0.79 to 0.80 ms | 0.80 to 0.82 | 0.86 to 0.88 |
| Repainting the whole screen | 2.27 to 2.32 ms | 2.4 to 2.7 | 2.7 to 3.4 |

**Frosted glass** (`frames_frosted_scroll` in `ui/bench/frames`, added 22 December 2026 for
WP-21): a frosted bar of 390 × 90 points at 3x over a list of 200 rows scrolling 6 points a
frame, the list's pixels slid and the bar blurred again each frame. Three runs of 300 frames,
load average about 2: median 2.38 to 2.40 ms, p99 2.8 to 3.5 ms. The blur alone (`blurArea`,
sigma 20 points): 1.5 ms, from 33 ms before it worked on a copy 8 times smaller.

First frame 5.0 to 5.8 ms after loading the system's fonts in 1.5 to 2.1 ms. Peak memory of the
program: 25.5 MB. The agent host with the todo app holds 19.9 MB.

### The rasterizer

Medians of three, milliseconds, *quiet*. What each does is in
[ui/bench/README.md](../../ui/bench/README.md).

| | | | |
|---|---|---|---|
| fill_screen 0.36 | fill_screen_alpha 2.16 | roundrect_12_cards 1.41 | roundrect_stroke_12 0.18 |
| text_40_cold_51 3.45 | text_40_warm_51 2.42 | text_40_cold_17 1.56 | text_40_warm_17 1.17 |
| scroll_copy 0.45 | blit_full 0.45 | blit_full_blend 2.61 | measure_40_17 0.10 |

Blending a full screen (2.2 to 2.6 ms) costs more than anything else here. It is the first place
to use SIMD.

### Tests

38 files, 412 tests, all passing, 159 s with four at a time under load. At `c045060`: 40 files,
445 tests, all passing.

## Measured earlier, by others or on a simulator

`ui/README.md` compares Suraes with SwiftUI, Compose, Compose Multiplatform, React Native and
Flutter **on an iOS simulator and an Android emulator**, with an earlier and smaller build. The
order of the results is useful; the numbers must not be repeated as claims about phones. The one
place Suraes was behind is Android scrolling: about 40 ms for the slowest 1% of frames, against 31
(Compose) and 35 (Flutter). Handing the CPU-drawn frame to the window took 9 to 10 ms of it.

**What the others publish about themselves:**

- JetBrains: Compose Multiplatform adds about 9 MB to an iOS app over the same app in SwiftUI
  (May 2025). `ui/ROADMAP.md` says 23 MB with no source; correct it.
- Independent comparisons from 2026 that were found contradict each other (Flutter's idle memory
  is "20 to 40 MB" in one and 145 MB in another) and give no code to repeat them. None is used
  here. If a comparison is wanted, it has to be ours: roadmap phase 3, item 1.

## Targets

*Now* is the measured value. *Gate* is what CI or the device script enforces from beta on.

### On the reference machine (CI can check these)

| | Now | Alpha | 1.0 |
|---|---|---|---|
| Hot reload, todo, median | 1.8 s | 2 s | 1 s |
| Android library, todo, stripped | 6.23 MB | no growth | 4.2 MB (as iOS now) |
| Android library, todo, `gzip -9` | 1.80 MB | no growth | 1.5 MB |
| Counter's size as a share of gallery's | 99% | - | 60% or less |
| Scroll frame, p99 | 0.62 ms | 1 ms | 1 ms |
| Tap, p99 | 0.88 ms | 1.5 ms | 1.5 ms |
| Full repaint, median | 2.3 ms | 3 ms | 2 ms |
| Frosted bar over a scrolling list, median | 2.4 ms | 3 ms | 3 ms |

"No growth" allows 3% in one commit; more needs a line in the changelog saying what it buys. The
time gates leave room above today's value because CI machines vary. Compare with the previous
commit on the same machine and fail at 15% slower.

### On the two reference phones (WP-04 gets the first values)

There is nothing to compare these with yet. They are proposals, to be confirmed or changed once
WP-04 has numbers.

| | Target | Why this value |
|---|---|---|
| Frames later than the display's interval, scrolling 1,000 rows for 30 s | 1% or fewer | what a user calls smooth; 16.7 ms at 60 Hz, 8.3 ms at 120 Hz |
| Frames over 700 ms | none | Android calls these frozen |
| Cold start to the first frame | 500 ms or less | the emulator took 234 to 311 ms |
| Tap to the frame that shows it, p95 | 16 ms or less | one interval at 60 Hz |
| Memory with the gallery open | 60 MB or less | the emulator showed 24 MB with an earlier build |
| Battery: idle app in front, 10 minutes | no frame drawn | nothing should be moving |

**120 Hz.** iOS will not give an iPhone app more than the default rate unless `Info.plist` has
`CADisableMinimumFrameDurationOnPhone` and the display link asks for a range. Neither is there
today (WP-11).

## Repeating the measurements

Close other programs; wait for a load average under 3; run one measurement at a time.

```sh
export SURAES=/path/to/suraes
cd ui/tools/app && $SURAES build && cd -          # -> ui/tools/app/build/app
APP=$PWD/ui/tools/app/build/app

# Size and build time: a project whose src/main.sur is ui/examples/todo.sur
cd todo
/usr/bin/time -l $SURAES build --lib --target aarch64-android -o todo.so
"$NDK_BIN/llvm-strip" --strip-unneeded todo.so && stat -f %z todo.so && gzip -9 -c todo.so | wc -c
/usr/bin/time -l $SURAES build --target aarch64-ios -o todo-ios && strip -x todo-ios

# Packages, and the 16 KB page check
$APP android --release --project . ; $APP ios --sim --release --project .
zipalign -c -P 16 -v 4 build/app/android/*.apk

# The rasterizer and the headless frames (3 rounds each)
cd ui/bench && sh run.sh
```

Hot reload: `ui/bench/reload/run.sh` copies `ui/examples/todo.sur` to a scratch folder, starts
`app mcp` on it, speaks MCP on its standard input, edits `src/main.sur` and calls `reload`
five times, timing each call. On 22 December 2026 it gave 8,524 · 8,677 · 9,017 ms in a
three-reload run (median 8,677 ms), and 8,319 ms on the gate run; the table above, taken with
a hand-driven agent, gave 8.1 s. Frames: `ui/bench/frames` (built by `ui/bench/run.sh`, also
listed in `ui/bench/README.md`) builds a screen, makes a `Ui`, and times `prepare` and `paint`
for 600 frames of scrolling 8 points and 600 of resizing between 390 × 844 and 844 × 390. On
22 December 2026, three runs: scrolling median 0.566 to 0.584 ms, p99 0.66 to 0.92 ms;
resizing median 0.562 to 0.605 ms, p99 0.68 to 0.83 ms. Its screen is simpler than the one
in the table above (a text and a button per row, no avatar or badge), so its median is
higher and the two are not the same measurement.

`ui/bench/gate.sh` compares a run with `ui/bench/baseline.txt` and refuses a tree that is 15%
slower, over an Alpha limit of this page, or 3% larger with no line in `ui/CHANGELOG.md`.
The gate is run by hand, not in CI.

**Not measured, and needed:** anything on a phone; a store's own download size; a release APK;
memory with a window open; the windowed and Android reload; Compose, Flutter and React
Native beside Suraes on the same phones.
