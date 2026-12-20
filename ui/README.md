# ui

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/ui-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="runs on" src="https://img.shields.io/badge/runs%20on-iOS%20%C2%B7%20Android%20%C2%B7%20macOS-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Declarative UI for iOS, Android and macOS, drawn by suraes.** One codebase; suraes lays out
and paints every pixel itself, like Flutter. There is no Swift, Kotlin, Java or Objective-C in
an app, and no platform widgets: the OS is reached only through its C interfaces (the
Objective-C runtime on Apple platforms, NativeActivity and JNI on Android). Fonts (TrueType),
PNG and JPEG are decoded in suraes too.

```sh
suraes add ui                # or ui@0.1.0
```

**Status: 0.1, early.** The parts below work and are tested on the iOS simulator, the Android
emulator and macOS. Not yet tried on real phones.

## Quick start

```suraes
import pkg.ui
import pkg.ui.{Node, signal, column, row, text, button, field, list}

fun app() -> () -> Node {
    let count = signal(0)
    let draft = signal("")
    return {
        column([
            text("Count: {count.get()}", size=28, bold=true),
            row([
                button("−") { count.set(count.get() - 1) },
                button("+") { count.set(count.get() + 1) },
            ], gap=8),
            field(draft.get(), placeholder="What needs doing?") { s -> draft.set(s) },
            list(1000, itemHeight=48) { i -> text("Row {i}") },
        ], gap=12, padding=16)
    }
}

// On iOS and Android an app is built as a library and the platform layer calls this;
// on macOS `main` does.
@export("suraes_ui_main")
public unsafe fun uiMain() { ui.run(app()) }

fun main() { unsafe { uiMain() } }
```

A component sets up its state once (`signal`) and returns a render function. After a tap, an
edit or a scroll, the render function runs again; the tree is laid out, and only the parts
that changed are painted.

Build and run it with the app packager in [`tools/app`](tools/app/README.md), which the
compiler after 0.6 runs as `suraes app` (with 0.6, build `tools/app` and run it as `app`):

```sh
suraes app ios run          # build the .app, boot a simulator, install, launch
suraes app android run      # build the APK, start an emulator, install, launch
suraes app run              # macOS window
suraes app ios dev          # hot reload: save a file, the running app updates
suraes app android dev      # the same on an Android device or emulator
```

With `dev`, each save builds only the app's own code (well under a second) and the running
app loads it, on the iOS simulator, an Android device or emulator, or in a macOS window. The app's state starts again from
what its code sets up, as with Flutter's hot restart, but without starting the app again.

## Examples

- [`examples/counter.sur`](examples/counter.sur): a signal and two buttons.
- [`examples/todo.sur`](examples/todo.sur): a text field and a `list` of todos.
- [`examples/gallery.sur`](examples/gallery.sur): screens with `navigator` and pictures from the app's assets.
- [`examples/helpdesk-mobile`](../examples/helpdesk-mobile): a whole app, the agent inbox of the
  helpdesk example. It signs in with a password field, talks to a server with `background`, and
  uses three screens.

## What it does

| | |
|---|---|
| Layout | `column`, `row`, `scroll`, `spacer`, flex, gap, padding, alignment |
| Lists | `list(count) { i -> … }` builds, lays out, paints and hit-tests only the rows in view; each row is as tall as its content (or all `itemHeight` tall, faster still); `scroll` and `list` refresh when pulled down (`onRefresh`, `refreshing`) |
| Widgets | `text`, `button`, `field`, `image`, `appBar`, `checkbox`, `toggle` (a switch), `spinner` |
| Over the screen | `dialog(title, message, actions)` and `sheet(content)` (in the tree while open, wherever; a tap outside or back closes them, screen readers see only them); `toast(message)` for a few seconds |
| Tabs | `tabs([(title, screen)])`: a bottom bar (or `top=true`), each tab keeps its state; `tabBar` alone |
| Input | tap, press feedback, drag-to-scroll with fling; text fields with caret, selection and IME composition (CJK), one line or many (`maxLines`: wraps, grows, return starts a new line); e-mail, URL, number, phone and password keyboards |
| Storage | `storage()`: text values by key kept on the device between runs (settings, a sign-in token), written so a crash never leaves half of them |
| Work off the UI thread | `background(work) { result -> … }`: `work` runs on a task of its own (a network call, a file), `done` gets its result on the UI thread and the screen is drawn again |
| Navigation | `navigator(root)`: `push`, `pop`, `replace`; slide transition; iOS edge swipe; Android back |
| Images | PNG (every type, interlaced) and JPEG (baseline and progressive); `contain`, `cover`, `fill`; rounded corners; bundled assets via `asset(name)`; LRU cache |
| Text | the system font (SF, Roboto) read by suraes: kerning, variable weights, wrapping, sub-pixel positioning |
| Accessibility | VoiceOver and the macOS accessibility tree; on Android a tree of invisible proxy views, built only while a screen reader runs |
| Painting | CPU rasterizer with anti-aliased shapes; damage-rect repaint; one paint per display frame |

On iOS and Android, keyboards and screen readers need an object the OS knows: the package
keeps one hidden input view (and, for TalkBack, invisible proxy views). They draw nothing.

## Performance

Measured against SwiftUI, Jetpack Compose, Compose Multiplatform, React Native and Flutter
on an iOS simulator and an Android emulator (one Mac; not phones):

| | ui | Others |
|---|---|---|
| Android APK | 2.2 MB | Compose 2.1, Flutter 16.2, React Native 18.3 |
| Android cold start | 234–311 ms | Compose 344, CMP 328, Flutter 496 |
| Tap on a 1,000-row list (iOS) | 1.0 ms | SwiftUI 5.3, CMP 8.0 |
| Memory, Android / iOS | 24 / 19 MB | Compose 27, Flutter 64 / SwiftUI 17, CMP 24 |
| Android scroll, slowest 1% of frames | about 40 ms | Compose 31, Flutter 35 |

Android scrolling is still behind: suraes needs about 0.6 ms per frame, but handing a full
CPU-drawn frame to the emulator's window takes 9–10 ms. A GPU-backed buffer path is the next
step.

## Not yet

- Real-device testing; App Store and Play Store signing are written but untested.
- GPU rendering; SIMD in the rasterizer.
- Right-to-left text and complex scripts (Arabic, Indic), ligatures, colour emoji, CFF (`.otf`) fonts.
- GIF, WebP, SVG; EXIF rotation.
- Hot reload on an iPhone (iOS runs only signed code), and keeping the app's state across a
  reload.
- Windows and Linux windows.

## Fonts

`fonts/` holds Roboto (SIL Open Font License, see `fonts/OFL.txt`) for the tests. Apps use
the system font and do not bundle these.
