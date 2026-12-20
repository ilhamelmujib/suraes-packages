# Changelog

## Unreleased

- **`ui.background(work, done)`**: runs `work` on a task of its own and then `done(result)`
  on the UI thread before the next frame; the screen is built again after it. Frames keep
  coming only while work waits. In a hot-reloaded library the work goes to the dev host's
  queue.
- **Password fields**: `field(…, keyboard="password")` draws a dot for each character, asks
  the keyboard for no suggestions (iOS `secureTextEntry`, Android
  `TYPE_TEXT_VARIATION_PASSWORD`), copies nothing and gives screen readers only the dots.
- **`app.android.permissions`** in `suraes.toml` (for example `["INTERNET"]`) puts
  `uses-permission` entries in the Android manifest.
- **Hot reload**: `suraes app ios dev`, `suraes app android dev` and `suraes app dev` build
  the app's own code into a library that a running dev host loads after each save (under a
  second for the todo example), on the iOS simulator, Android (a debuggable `<id>.dev` APK;
  the libraries are copied into the app with `run-as`) and the macOS desktop. `ui.run` and `runNavigator` hand
  the screen to the host when they run inside one; `ui.runDev` and `Ui.reload` are new. The
  app's state starts again on each reload.
- Android: a tick hook (`Ui.onTick`), or work started with the app, gets frames from the
  start, not only after the first input.
- A list element read from an unnamed list is bound to a name first in the platform layers
  (a compiler bug lost it).

## 0.1.0

First version. Needs suraes 0.6.

- **Self-drawn UI**: suraes lays out and paints every pixel; no Swift, Kotlin, Java,
  Objective-C or platform widgets in an app. iOS through the Objective-C runtime (classes
  made at run time, scene lifecycle), Android as a NativeActivity APK with no Java code,
  macOS as an NSWindow; all reached through dlopen/dlsym.
- **Builders**: `column`, `row`, `scroll`, `list` (only the rows in view are built), `text`,
  `button`, `field`, `image`, `appBar`, `spacer`; state with `signal`.
- **Input**: taps with press feedback and slide-off cancel; drag scrolling with fling;
  scroll wheel on macOS; text fields with Unicode-correct editing, caret, selection and IME
  composition on all three platforms; copy and paste on macOS.
- **Navigation**: `navigator` with `push`, `pop`, `replace`, a slide transition, the iOS edge
  swipe and the Android back key; each screen keeps its own scroll and focus.
- **Text**: a TrueType engine (`font`): glyph outlines, kerning, variable weights, fallback,
  wrapping, a glyph cache; the system font is used (SF, Roboto).
- **Images**: PNG (every colour type and bit depth, Adam7) and JPEG (baseline, progressive,
  restart intervals) decoders; bilinear drawing with `contain`, `cover`, `fill` and rounded
  corners; an LRU image cache; bundled assets.
- **Painting**: a CPU rasterizer (`raster`) with anti-aliased shapes; one paint per display
  frame, damage-rect repaint, and on iOS two alternating IOSurfaces shown without a copy.
- **Accessibility**: VoiceOver and the macOS accessibility tree from the node tree; on
  Android invisible proxy views, built only while a screen reader runs.
- **Android presentation options** (off by default): OpenGL ES that uploads only the
  changed rectangles and slides one scroll view on the GPU (`setGpu`), and a thread that
  hands frames to the window so the UI thread never waits for a buffer (`setThreaded`).
- **Scrolling by copy**: a scroll moves the pixels already drawn and paints only the strip
  that comes into view; on the iOS simulator a scroll frame costs 0.2 ms of suraes work.
- **Examples**: `counter`, `todo` and `gallery`.
- **App packager** (`tools/app`): builds and signs the iOS `.app` and the Android APK, and
  installs and launches them on a simulator or emulator. Settings in `[app]` of
  `suraes.toml`; wildcard provisioning profiles sign as `TEAM.<bundle id>`. The compiler
  after 0.6 runs it as `suraes app …`; with 0.6, build `tools/app` and run it directly.
