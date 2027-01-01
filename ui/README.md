# ui

<p>
  <a href="CHANGELOG.md"><img alt="version 0.2.0" src="https://img.shields.io/badge/ui-v0.2.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="runs on" src="https://img.shields.io/badge/runs%20on-iOS%20%C2%B7%20Android%20%C2%B7%20macOS-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Declarative UI for iOS, Android and macOS, drawn by Suraes.** One codebase; Suraes lays out
and paints every pixel itself, like Flutter. There is no Swift, Kotlin, Java or Objective-C in
an app, and no platform widgets: the OS is reached only through its C interfaces (the
Objective-C runtime on Apple platforms, NativeActivity and JNI on Android). Fonts (TrueType and colour
emoji), PNG, JPEG, GIF, WebP and SVG are decoded in Suraes too.

```sh
suraes add ui                # or ui@0.2.0
```

**Status: 0.1, early.** The parts below work and are tested on the iOS simulator, the Android
emulator and macOS. Not yet tried on real phones.

**Linux, a first step.** `ui.run` opens a Wayland window (`suraes build --target aarch64-linux`
or `x86_64-linux`): pixels through `wl_shm` with only what changed, fractional scale, mouse,
wheel and one finger, keyboards through libxkbcommon with compose keys, the clipboard, dark mode,
fonts through fontconfig, and a title bar through the compositor or libdecor. Checked on a
headless compositor (sway) in a container, by `tools/linux/check.sh`; not on GNOME, KDE or a real
machine. No input method, screen reader or X11 yet, and sound, camera and video answer "not
available". See [`tools/linux`](tools/linux/README.md).

**Windows, a first step.** `ui.run` opens a Win32 window (`suraes build --target x86_64-windows`,
linked with MinGW-w64): per-monitor DPI aware, painted by the same rasteriser into a DIB section
with only what changed, mouse, wheel, keyboard layouts with dead keys and surrogate pairs, the
clipboard, dark mode and text size from the user's settings, Segoe UI and the system's other
fonts, the Credential Manager for `secureStorage()`, `openUrl` and the file dialogs.
`suraes app windows` lays out a folder with the program, its manifest and `assets/`. Checked
only under Wine in a container, by `tools/windows/check.sh` and `tools/windows/wintest.sh`; never
on real Windows. Wine cannot show a DPI change between monitors, the dark title bar, an input
method, touch or pen, precision touchpads, Windows' own size loop, or Segoe UI itself. No input
method drawing inside the field, screen reader, touch or pen yet, and speech, sound, camera,
notifications and Windows Hello answer "not available". See
[`tools/windows`](tools/windows/README.md).

## Quick start

```suraes
import pkg.ui.*

fun app() -> Component {
    var count = 0
    var draft = ""
    return {
        Column(gap: 12, padding: 16) [
            Text("Count: {count}", size: 28, bold: true)
            Row(gap: 8) [
                Button("−", style: .soft) { count -= 1 }
                Button("+") { count += 1 }
            ]
            Field(draft, placeholder: "What needs doing?") { draft = it }
            ListView(1000, itemHeight: 48) { i -> Text("Row {i}") }
        ]
    }
}

fun main() {
    run(app())
}
```

`import pkg.ui.*` brings every name; in a file with many of its own, name the ones it uses
(`import pkg.ui.{Button, Column}`), or write `import pkg.ui` and `ui.run`.

A component sets up its state once (a `var` for each value) and returns the closure that draws it. After a tap, an
edit or a scroll, that closure runs again; the tree is laid out, and only the parts
that changed are painted.

What a view is given after it is made is written after it, one step a line, in the order it
happens:

```suraes
Icon(.heart, size: 28)
    .transform(scale: pop.get())
    .opacity(0.8)
    .positioned(align: .topLeft, x: 40, y: 120)

Column([photo, caption])
    .flex()
    .clip(radius: 12)
    .pressable(shade: false) { open(p) }
    .appear(from: .up, to: .fade)
```

Each of these is the function of the same name with the view as its first argument
(`n.opacity(0.8)` is `Opacity(n, 0.8)`), so both ways mean the same; the ones named for a
property (`flex`, `key`, `label`, `width`, `height`, `bg`, `radius`, `border`, `shadow`,
`disabled`) set it, and `padded(x: 16, y: 8)` leaves room round a view. The list is in
[`src/chain.sur`](src/chain.sur). `suraes fmt --wrap` breaks a long chain, a long call and a
long list into lines like these.

This version of `ui` needs Suraes 0.7 (it was checked with Suraes main; ui 0.1.0 works with
0.6). Build and run an app with the app packager in [`tools/app`](tools/app/README.md), which
the compiler runs as `suraes app`:

```sh
suraes app ios run          # build the .app, boot a simulator, install, launch
suraes app android run      # build the APK, start an emulator, install, launch
suraes app run              # macOS window
suraes app web run          # a browser tab: builds app.wasm and its page, serves http://localhost:8080
suraes app ios dev          # hot reload: save a file, the running app updates
suraes app android dev      # the same on an Android device or emulator
```

**On the web** the app is a `wasm32-wasi` module that a small page runs: the canvas shows the same
pixels the other platforms get, and the browser gives the events, a hidden text field for typing and
input methods, the clipboard, the address (`#/screen/argument`) and a tree for screen readers. The
page has two files that are not Suraes, the same for every app: `web/loader.js`, and `web/media.js`, which is fetched only when an app plays, records or films. It needs WebAssembly JavaScript Promise Integration (Chrome and Edge 137, Firefox 153, Safari 27; MDN's data); an older browser gets a message in the page. Tried in Playwright's Chromium, Firefox and WebKit, not yet on a phone or with a real screen reader. Storage lasts across reloads (IndexedDB) and `http`/`std.httpclient` work through `fetch`, with the limits of a browser (CORS). WebSockets work through the page's own (the `websocket` package). Sound, video, recording and the camera work too (`<audio>`, a `<video>` under the canvas, `MediaRecorder`, `getUserMedia`, `MediaSession`; checked with fake devices, not on a phone). The device services answer too, with a browser's limits: file pickers and saving (a chooser, a Save dialog or a download), `pickPhoto`, `share`, `locate`, notifications now (no scheduled ones, no push), the badge, the screen wake lock, battery (Chromium), network, `deviceInfo`, permissions, orientation lock where allowed, `browserSession` for sign-in (a pop-up that comes back to an address of the site) and `?link=` deep links; `authenticate`, `secureStorage` and the media picker's grid stay not available, and `app web` writes a web app manifest and icons. See
[`web/README.md`](web/README.md) for what works, what does not yet, and the check that compares the
canvas with a native render, pixel for pixel, in Chromium, Firefox and WebKit.

With `dev`, each save builds only the app's own code and the running
app loads it, on the iOS simulator, an Android device or emulator, or in a macOS window. A
reload took 1.8 s median for the todo example, 1.8 s for the helpdesk app and 5.2 s for an app of
60,000 lines on 23 December 2026 (Apple M5, measured through `app mcp`, which uses the same
compile step; see [benchmarks](../docs/multiplatform/benchmarks.md)). The
screens the app opened by name (`nav.route`, `nav.go`) are opened again by the new code, so it
stays on the screen it was on, and the state keeps its values: the variables of a component,
the signals, and the objects given to `ui.kept`. A variable declared where the app sets itself
up, or where a named screen is built, is matched with the one of the same name and type that the
code before had on that screen. A signal or a kept object has no name and is matched by its
position among them; from the first one that changed, those start again from what the new code
sets up, as with React Native's Fast Refresh and Flutter's stateful hot reload.

How an app keeps its state, how a screen is written, and where each piece goes, is in
[STATE.md](STATE.md): the standard for apps in Suraes.

## Examples

- [`examples/counter.sur`](examples/counter.sur): a variable and two buttons.
- [`examples/todo.sur`](examples/todo.sur): a text field and a `ListView` of todos.
- [`examples/search.sur`](examples/search.sur): a screen with a `Store`: typing that pauses, loading, late answers.
- [`examples/gallery.sur`](examples/gallery.sur): screens with `navigatorFrom` and pictures from the app's assets.
- [`examples/helpdesk-mobile`](../examples/helpdesk-mobile): a whole app, the agent inbox of the
  helpdesk example. It signs in with a password field, talks to a server with `background`, and
  uses three screens.

## What it does

| | |
|---|---|
| Names | one module, `pkg.ui`: what draws something is named like a type (`Column`, `Button`, `Image`, a function that returns a `Node`), what answers or does something like a function (`signal`, `run`, `theme`, `haptic`, `byWidth`). A styled component keeps the short name (`Button`) and the plain building block it restyles has `Plain` before it (`PlainButton`); see [docs/names.md](docs/names.md) for every name that changed |
| Layout | `Column`, `Row`, `Scroll`, `Spacer`, flex, gap, padding, alignment |
| Lists | `ListView(count) { i -> … }` builds, lays out, paints and hit-tests only the rows in view; each row is as tall as its content (or all `itemHeight` tall, faster still); `Scroll` and `List` refresh when pulled down (`onRefresh`, `refreshing`); `List(onEnd:)` asks for more when its last row comes near |
| Text and fields | `Text(align:, maxLines:, lineHeight:, italic:, underline:, strike:)`; `Field(autofocus:, onFocus:, maxLength:, filter:, enabled:)`; `fieldRef()` moves the focus, Tab and a "next" return key go to the next field |
| Drag and drop | `DragSource(child, data: id)` is held to lift it (a mouse drags at once), `DropTarget(child, accepts:, onOver:) { d -> }` takes it: outlined while it is over it, edges of scroll views scroll, what nothing takes slides back; screen readers pick up and drop |
| Styled text to write in | `DressedField(text, dress)`: paragraphs with looks of their own, for a package that makes an editor of it, as `editor` does |
| Files from other programs | `FileTarget(child, types: ["png"]) { d -> d.files }` takes what is dragged onto the window from the Finder, `DragSource(child, data: id, files: { [path] })` is dragged out to it (on a Mac) |
| Code | `CodeEditor(codeBuffer(text, language: CodeLanguage.suraes()))`: colours, line numbers, several carets (Alt-click), undo, marks under the text, only the lines in view laid out; `CodeBuffer` has the editing by itself (`replace`, `find`, `undo`, `onEdit`). No word wrap yet |
| Desktop | `appMenus` (the menu bar of a Mac), `windowTitle`, `onWindowClose`, `quit`, `pickFolder`; Surinity, the IDE for Suraes, is made with them |
| Selection | a long press or a double tap selects a word in a `Field` or a `SelectableText`, grips take more, a menu cuts, copies, pastes; the mouse and a right click on a Mac |
| Control | `scrollRef()` scrolls to a place, a row or the end, `onScroll` hears where it is; `adaptive { width -> … }` builds for the width it gets; `InterceptBack` asks before a screen is left; `after` and `every` are timers |
| Widgets | `Text`, `PlainButton`, `Field`, `Image`, `AppBar`, `PlainCheckbox`, `Toggle` (a switch), `Spinner` |
| Over the screen | `Dialog(title, message, actions)` and `Sheet(content)` (dragged down to close; `stops=[0.4, 0.9]` rests at heights in between; in the tree while open, wherever; a tap outside or back closes them, screen readers see only them); `toast(message)` for a few seconds |
| Forms | `PlainRadio`, `PlainRadioGroup`, `PlainSegmented`, `Stepper`, `PlainChip`; `Rating(value) { v -> }` (tap or slide along the stars) and `Stars(4.5)` to show a score; `PinField(code, length:, secure:, onComplete:)`, a box for each character of a code; `TagsField(tags, draft) { ts, d -> }` (a comma or return makes a tag, a cross takes it away); `SignaturePad(strokes) { s -> }` to sign with a finger; `PlainFormField(label, field, error:, help:)` puts a label over a field and an error or help under it; `RowGroup(rows, title:, footer:)` groups rows on a card with dividers, `Form(sections)` scrolls them |
| Pickers and menus | `Slider`, `RangeSlider`; `PlainDropdown(options, selected)` opens a menu under it; `MenuButton(options)` (three dots), `ContextMenu(child, options)` on a long press, `RightClick(child) { commands }` for the second button of a mouse (the system's own menu on a Mac), `PlainTooltip(child, message)`, `ActionSheet(options, destructive:)` from the bottom; the runtime places and closes the menus |
| Dates, times and search | `DateField(value)` opens a calendar, `TimeField(value, step:)` an hour and minute picker (the runtime runs both; values are "YYYY-MM-DD" and "HH:MM"); `SearchBar(query, suggestions:)` with a clear button; `Autocomplete(value, options)` lists what holds the text |
| Messages and links | `Snackbar(message, action:, onAction:)` at the bottom, gone by itself, taps passing by it; `Link(text, url)` and `openUrl(url)` open the browser or the app for `mailto:` and `tel:` |
| States | `PlainEmptyState(icon, title, message:, action:)`, `ErrorState(message) { retry }`, `Skeleton`, `SkeletonItem` placeholders while loading, a light sweeping over them all together; `Expandable(title, open:, children:)` opens to show more |
| Tabs | `tabScreens([(title, screen)])`: a bottom bar (or `top=true`), each tab keeps its state; `TabBar` alone; `tabNavigator(titles)`: a stack of screens for each tab (`nav.root(i, screen)`), the bar staying put as they push and pop |
| Gestures | `Pressable(child, onTap:, onLongPress:, onDoubleTap:)` (`onDoubleTapAt:` also gets where it was); `Swipeable(row) { dismissed }` slides a row away; `SwipeActions(row, buttons)` opens a row on buttons behind it; `Draggable(child, axis:) { drag -> … }`; `Hscroll(children)` scrolls sideways (trackpad too), and `Hlist(count, itemWidth:) { i -> … }` builds only the items in view. The innermost view that takes the direction a finger first moves in gets the touch; `TapArea(child) { … }` takes a tap anywhere in a page |
| Input | tap, press feedback, drag-to-scroll with fling; text fields with caret, selection and IME composition (CJK), one line or many (`maxLines`: wraps, grows, return starts a new line); e-mail, URL, number, phone and password keyboards |
| Wide screens and steps | `SplitView(list, detail, showDetail:)` puts the two side by side from `minWidth` (720) and one at a time under it; `NavigationRail(items, selected)` for side tabs; `Drawer(content)` slides a side menu in from the left, and `drawerSwipe { open }` lets a swipe in from the left edge open it; `FullScreenSheet(content, title:, actions:)` covers the screen; `PlainPopover(child, content:)` opens a bubble under a view (the runtime places and closes it), or next to it with `beside=true`; `HoldPicker(child, labels, onPick:)` opens a bar of options over a control, by a tap or by holding and sliding on to one (reactions); `Wizard(steps, current, content:)` numbers the steps with Back and Next |
| Every size of screen | `widthClass(width)` names a width "sm", "md", "lg", "xl" or "xxl" (from 600, 840, 1200 and 1600 points, the numbers Android and Material use for windows), `heightClass` a height; `byWidth(width, sm, md:, lg:, …)` picks a value; `forSpace { space -> … }` builds a view for its own width, the screen's size and the fold that crosses it; `TwoPane(first, second)` puts two panes side by side when wide, one at a time when narrow, and one on each side of a hinge or of a screen that stands bent, wherever on the screen it is; `NavigationFrame(items, selected, content)` is a bar of tabs on a phone, a short screen or a bent one, and a rail otherwise. The fold is read on Android (the system's display features and the hinge's angle, no Jetpack) and on an iPhone that folds (iOS 27.1). The same code serves a phone, a phone that unfolds, a tablet, a window and a browser |
| Pages and scrolling | `Pages(count, page, onPage:)` turns full pages one swipe at a time, `PageDots(count, page)` under them; `VerticalPages(count, page, onPage:)` turns them up and down (swipe, wheel or keys); `Carousel(count, itemWidth:)` comes to rest on a card (after a trackpad scroll too); `StickyHeader(child)` stays at the top of a `Scroll` until the next one pushes it up, and `List(headers:)` does the same in a lazy list; `LargeTitleScreen(title, content, actions:, search:)` has a large title that scrolls under the bar as its small title fades in; `ReorderableList(rows) { from, to -> }` moves a row dragged by its handle (scrolling at the edges; a screen reader picks a row up and puts it down with the handles) |
| Pinch, zoom, shared elements | `Pinchable(child) { p -> }` gets two-finger pinches and turns (`p.scale`, `p.turn`, `p.dx`, `p.dy`; a Mac trackpad's too); `Zoomable(child, maxZoom:)` zooms about the fingers, pans once zoomed, and zooms in or out on a double tap; `SharedElement(tag, child)` on two screens flies the view from one to the other as the navigator slides |
| Drawing and charts | `Drawing(height:) { p -> }` draws with a `Pen`: lines, rectangles, circles, filled polygons, arcs, wedges and text, cut to its box; `PlainLineChart(series, labels:, names:)`, `PlainBarChart(values, labels:)` and `PieChart(values, labels:)` with round axis values and keys, read out by screen readers; with `onPick` a finger reads a line or bar chart (`picked` shows a line and the values); `Gauge(value, max:, title:)`; `ColorPicker(selected) { c -> }` swatches and `ColorMixer(value) { c -> }` any colour (a saturation and brightness square and a hue bar; `hsvOf`, `hexOfHsv`) |
| Calendars, timelines, trees | `Calendar(month, selected:, marked:, onMonth:) { day -> }` shows a month with event dots; `Timeline(steps)` with done, current and coming steps; `TreeView(items, expanded:, selected:, onToggle:) { id -> }` with folders that open (`toggled` keeps the open ones); `PlainPagination(page, pages:) { p -> }`; `Breadcrumbs(places) { i -> }`; `AvatarGroup(names, max:)` with "+3" |
| Chat, boards, countdowns | `ChatView(messages)` shows `ChatMessage` bubbles by day, opening at the newest and staying there; `ChatComposer(draft) { draft, sent -> }` a growing field and a send button; `Kanban(columns, drag) { move -> }` cards dragged between columns (`kanbanMoved` applies the move); `PlainCountdown(until, onDone:)` ticks down each second |
| Spelling | `misspelt(text)` gives from where to where the words stand that the system does not know, `spellings(word)` what may have been meant, `learnWord(word)` teaches it one (on a Mac; elsewhere nothing is wrong) |
| Rich text, tables, Markdown | `RichText([span("Read the "), span("terms", link: url), span(" first", bold: true)])` wraps spans of several styles and opens links; `SelectableText(s)` is text to select and copy from (`copyText`, `pastedText` reach the clipboard); `Table(columns, rows, sortColumn:, onSort:)` sorts by a header, numbers as numbers; `MarkdownView(src)` shows Markdown (headings, lists, task boxes, code, quotes, tables, links) with the markdown package |
| Share and haptics | `share(text, subject:)` and `ShareButton(text)` open the system share sheet; `haptic("light" \| "medium" \| "heavy" \| "selection" \| "success" \| "warning" \| "error")` is felt in the hand (iOS feedback generators, Android haptic constants, a Mac's Force Touch trackpad) |
| Device, battery, network | `deviceInfo()` (platform, model, system version, the app's version and build), `battery()` (level, charging), `network()` (online, and over "wifi", "cellular", "ethernet"; views are built again when iOS or macOS tells of a change; Android asks each time and needs `ACCESS_NETWORK_STATE` in `[app] permissions`) |
| Screen, status bar, review | `keepScreenOn(on)` (iOS idle timer, Android `FLAG_KEEP_SCREEN_ON`, a Mac power assertion), `statusBarStyle(.light)`, `.dark` or `.auto` (iOS, Android), `requestReview()` (StoreKit on iOS and macOS; the Play Store page on Android) |
| Files and passwords | `pickFile(types) { path -> }` and `saveFile(name, bytes) { at -> }` (iOS document picker, macOS open and save panels; not yet on Android); `Field(autofill: "username" \| "password" \| "newPassword" \| "oneTimeCode" \| …)` for the system's saved passwords and codes |
| Languages | `locale()` (`tag`, `language`, `region`, `rtl`), `languages()`, `setLanguage(tag)`, `t(key, args)` and `tn(key, n, args)` from `assets/texts/<tag>.txt` with CLDR plurals, `useTexts(tag, content)`; a missing key stops `suraes app`; the components' own words ("Cancel", "Next page") follow the app's language in eleven languages, and `pkg.ui.cancel = …` in a texts file changes one; `formatNumber`, `formatMoney(amount, currency)`, `formatDate(day, style:)`, `formatTime`, `firstWeekday()`; calendars start on the region's first day; the views are mirrored for languages written from the right, and the caret in fields (one line or many) goes by the bidi order; `resetLanguages()` for tests |
| Speech, sound, motion | `speak(text, language:)`, `stopSpeaking()`, `playSound(path)`, `stopSound()`, `startRecording()` and `stopRecording()` (needs `microphone`), `motion()` (the accelerometer in g; none on a Mac), `lockOrientation("portrait" \| "landscape" \| "any")` |
| Audio player | `audioPlayer()`: a file or an `https://` URL (a long MP3, a live stream), or a queue; `play`, `pause`, `seek`, `skip`, `setRate` (0.5–2, pitch kept), `setVolume`, `next`, `previous`; `state` is a signal (loading, playing, paused, buffering, ended, failed, with position and length); `nowPlaying(title, artist:)` for the lock screen of iOS and macOS. AVPlayer on Apple, MediaPlayer on Android |
| Sound output | `soundOutput(rate:, channels:)`: sound the app makes itself, as samples written to it; `play`, `pause`, `clear`, `setSpeed` (0.5–3, pitch kept), `setVolume`; `position` and `waiting` in seconds. AVAudioEngine on Apple, AudioTrack on Android; not elsewhere yet |
| Recorder | `audioRecorder()`: `start(path)` into a `.wav` (16-bit PCM, one channel, 22 050 Hz by default) or `.m4a`; `pause`, `resume`, `stop { recording -> }`, `cancel`; `state` is a signal with the time recorded and a level from 0 to 1 about twenty times a second, for a waveform. Needs `microphone` |
| Video | `videoPlayer()` (an audio player with a picture: `load` a file or an `https://` URL, `play`, `pause`, `seek`, `setRate`, `setLoop`, `state` with the picture's size) shown with `Video(player, fit:, radius:, poster:)`. The picture plays on a layer under the canvas, so the processor copies no frame; what a `Stack` puts over it stays over it. `place:` crops, turns, tilts or mirrors the picture while it plays (an editor). On Android call `prepareVideo()` (or make the player) before `run` |
| Camera | `camera()`: `start(front:)`, `flip`, `setFlash`, `takePhoto(path)` (JPEG), `startRecording(path, sound:)` and `stopRecording` (MP4), `stop`, `state`; shown with `CameraPreview(cam, fit:, radius:)`, on a layer under the canvas like a video. Let go while the app is in the background. Needs `camera` (and `microphone` for sound); on Android make it before `run`. The iOS side has not run on a device yet |
| Video files | `readVideo(path) { file -> }`: its upright size, length and whether it has sound, and `still(seconds, maxSize:, exact:)` for a timeline or a cover; `Image.toJpeg(quality)` makes a file of one |
| Photo library | `mediaPicker(kinds:, most:)` with `MediaGrid(picker)`: a grid of the device's photos and videos to choose several from, numbered in order; `picker.files() { files -> }` copies them into the cache. Under it: `mediaAlbums`, `mediaItems`, `mediaThumb`, `mediaFile(m, webOnly:)` (HEIC to JPEG). Needs the `media` permission, which may be `partial` (the user shares only some) |
| Signing in through the browser | `browserSession(url, callback) { r -> }` shows a page in the system's browser over the app until it goes to `callback` (`com.example.app:/signed-in`): `.done(url)`, `.cancelled` or `.failed(why)`. With the [oauth](../oauth/) package it signs in with any OAuth or OpenID provider. On Android name the scheme under `[app.links]`; Google takes such an address for iOS clients only |
| Crash reports | `onCrash { report -> }` at the start of the app gives what went wrong before: a panic (with its place in the source), a crash in native code, a stack overflow, an app that did not answer (Android 11), and the app's own `reportError(message)`. Each has the calls that led to it, the last fifty `crashNote(text)`, the id given to `crashUser(id)`, the version, the system and the device. Nothing is sent: send `report.json()` where you want and then `forgetCrash(report)`. `app symbolicate report.json` names the functions |
| Screen edges | the UI stays inside the safe area: clear of the status bar, the notch or camera cutout (also beside it in landscape), the home indicator and the navigation bar, whose strips show the app's background. On Android 11 and later the app is drawn edge to edge, as Android 15 and 16 require, with bar icons that match the theme. The soft keyboard shortens the UI, and the scroll views around the field being typed in scroll to keep it in view; on Android a tap on the field brings back a keyboard put away with the back key. With `drawUnderBars()` the app draws under the bars instead (a header colour or a photo to the top edge), and `SafeArea(child)` keeps what must stay clear of them |
| Storage | `storage()`: text values by key kept on the device between runs (settings, the last screen), written so a crash never leaves half of them |
| Permissions | `permission(kind)` for camera, microphone, location, photos, media (photos and videos), contacts and notifications: `granted`, `ask`, `denied` (Android may ask again), `blocked` (only the settings change it: `openAppSettings()`); `askPermission(kind) { status -> }` shows the system's dialog and gives the answer before a frame. Name them in `suraes.toml` under `[app.permissions]` with the reason iOS shows (the app tool writes the manifest and Info.plist entries). On Android the answer is read when the app comes back from the dialog (a NativeActivity is not given the result). `permissions.useFake()` for tests. Not yet run on a phone |
| Notifications | `notify(title, body:, link:, after:, id:)` shows one outside the app; a tap opens the app at its `link` (as a deep link); `cancelNotification(id)`. iOS: now or after a delay, banners while the app is in front too. Android: now only (a later one needs a Java receiver), in a "Notifications" channel, with the app's icon. A Mac: bundled apps only. Ask for `notifications` first. Push on iOS (`push = true` in `[app.ios]`): `registerForPush { token -> }` gives the APNs token and `pushService()` says which of Apple's services it is for; a push with a `link` opens there when tapped, also when the app was closed. `onNotification { n -> }` hears what comes while the app is in front (and may keep it quiet) and what is tapped; `setBadge(n)`, `clearNotifications()`. Android push (FCM) needs Firebase's Java library, so there is none. Not yet run on a phone |
| Photos | `pickPhoto(maxSize:) { path -> }` (the iOS library, no permission needed) and `takePhoto(maxSize:) { path -> }` (the camera, iOS and Android 10+): a JPEG in the app's cache folder, upright, its longer side at most `maxSize`; "" when cancelled. On Android the camera app writes into a MediaStore entry that is read when the app comes back, then removed. On Android `pickPhoto` shows a grid of the runtime's own with the 60 newest photos (MediaStore thumbnails) and needs the `photos` permission, since the system's picker answers through an activity result a NativeActivity never gets; back or Cancel closes it with "". Not yet run on a phone |
| Device owner | `canAuthenticate()`; `authenticate(reason) { r -> }` gives "ok", "failed" or "unavailable". iOS and macOS: LocalAuthentication (Face ID or Touch ID, then the passcode; name the Face ID reason as `[app.permissions] biometrics`). Android: the system's screen-lock confirmation, its answer read from a Keystore key that works only within 3 seconds of the owner confirming (BiometricPrompt needs a Java callback class), so a confirmation in the 3 seconds before also counts. Not yet run on a phone |
| Location | `locate { l -> }` gives `latitude`, `longitude`, `accuracy` (m) and `age` (s), or nil. iOS and macOS: a fresh fix (`CLLocationManager.requestLocation`). Android: the newest fix the system already has (GPS, network, fused), since asking for a new one needs a Java listener; look at `age`. Ask for `location` first. Not yet run on a phone |
| Secure storage | `secureStorage()`: secrets by key (a sign-in token): the Keychain on iOS and macOS (this device only, after first unlock), and on Android values encrypted with an AES-GCM key that the Android Keystore makes and keeps, in the `no_backup` folder. On Android use it on the UI thread. Simulator builds carry the Keychain entitlements they need |
| Icons | `Icon(name, size:, color:, label:)`: 336 icons of our own, drawn by Suraes from outlines on a 24 grid (no font, no file; about 26 KB of text in the program), in any colour, grown with the system's text size, turned round in right-to-left layouts where they point somewhere; three styles (`line`, `soft`, `solid`: set `node.style`) and the old Material Symbols names still work (see [docs/icons.md](docs/icons.md); `iconNames()` lists the names). With a `label` a screen reader says it as a picture. `PlainIconButton(name, label) { … }`: a round target 44 points across |
| Panels and people | `Card(children, onTap:)`: the surface colour, rounded, with a thin border, pressable with `onTap`. `PlainDivider(vertical:, inset:)`: a hairline. `PlainAvatar(name, source:)`: a round picture, or the name's initials on a colour the name picks. `Column` and `Row` take `border` (a colour or role), `shadow` (a soft shadow that many points deep) and `gradient` (`gradient(from, to, across:)`); `Card(shadow:)` is raised instead of bordered |
| Badges and progress | `CountBadge(child, count:, dot:)`: a count ("99+" past 99) or a dot in a pill on the corner of an icon, icon button or avatar, read after it ("Inbox, 3"). `Progress(value)`: a bar, or with `ring` a ring, from 0 to 1, read as a percentage |
| Buttons and list rows | `PlainButton(text, style:, icon:, enabled:)`: text, filled, tonal or outlined, with an icon before the text; disabled ones are dimmed and do nothing. `ListItem(title, subtitle:, leading:, trailing:, onTap:)`: a list row read as one button. `Row(align:)` "center", "top" or "bottom" keeps every child at its own height there, and "baseline" lines its texts up on one baseline |
| Boxes and circles | `Box(size: 44, radius: 12, bg: .surface) [ Icon(.photo) ]`: a box of its own size with what is in it in the middle; with nothing in it a bar, a line or a placeholder (`Box(width: 20, height: 2, bg: .accent)`). `Circle(8, bg: .danger)`: a round one, for dots, badges and round buttons |
| Layers | `Stack(layers)`: views one over the other, the last on top; a tap goes to the top one under the finger. `Positioned(child, align:, margin:, x:, y:)` pins a layer at its own size to a side or corner, or at a place of its own. `Fab(icon, label, text:)`: a floating action button to pin over a screen. `Fit(child)` makes a row or column as wide as what is in it; `Center(child)`, `Align(child, at:)`, `Sized(child, width:, height:)` and `Aspect(child, ratio)` place and size one view |
| Flowing and grids | `Wrap(children, gap:, runGap:)`: children at their own width, onto the next line when one is full (tags, chips). `Grid(children, columns:, minWidth:)`: equal columns, a fixed number or as many as fit, rows as tall as their tallest cell; `LazyGrid(count, columns:, itemHeight:) { i -> … }` builds only the rows in view |
| Fonts | `useFont("Lora", ["fonts/Lora-Regular.ttf", "fonts/Lora-Bold.ttf"])` adds the app's own (`.ttf`, `.otf`, variable; each file says its weight and slope), `defaultFont("Lora")` uses it everywhere; `Text(font:, weight:, letterSpacing:)`, also in `span` and `TextStyle`; "mono" and "serif" are the system's |
| Text styles and opacity | `Text(s, .title)`: display, title, heading, subtitle, body, small or caption. An app adds its own in an `extension TextStyle { static let price = TextStyle(size: 20, bold: true) }` and writes `Text("$9", .price)`; `setTextStyle(.title, TextStyle(…))` changes a built-in one. `Opacity(child, value)` shows a view see-through; `Transform(child, dx:, dy:, scale:, rotate:)` paints it moved, scaled and turned (taps follow it), for motion with `animated`; `Appear(child, from:, to:)` makes a view fade, slide or grow in the first time it shows, and out when it leaves |
| Work off the UI thread | `background(work) { result -> … }`: `work` runs on a task of its own (a network call, a file), `done` gets its result on the UI thread and the screen is drawn again |
| Animation | `animated(v)`: a number that eases to a new value (`to(v, duration:, curve:)`, curves `easeOut`, `easeIn`, `easeInOut`, `linear`, `spring`), the screen drawn each frame only while it moves; `mixColor` for colours between two; switches and checkboxes slide, dialogs fade in and out, sheets slide up and down, screens slide |
| Components | about 150 ready, styled parts through one module, named like types: `import pkg.ui.{Button, Alert}` then `Button("Save") { … }` (written by area in `src/parts`: `actions`, `display`, `feedback`, `forms`, `navigation`, `overlays`, `layout` and the blocks `marketing`, `accounts`, `commerce`, `apps`): buttons, inputs, alerts, tabs, menus, dialogs, pricing, sign-in, carts. One model of `tone`, `style` and `size`, six computed themes in light and dark (`chooseTheme("harbor")`, `themeFromAccent("brand", Color("#0e7c86"))`), contrast checked in every theme, 44 point targets, right-to-left and text at twice the size tested. See [COMPONENTS.md](COMPONENTS.md) |
| Theme | light and dark, following the system (also while the app runs) unless the app picks one: `ui.theme(.dark)`; `ui.accentColor(Color("#16a34a"))` for its own accent. Colours are values of `Color`: roles that follow the theme (`.text`, `.muted`, `.surface`, `.accent`, `.danger`), `.white`, `.black`, or `Color("#ffffff\|#1c1f26")` with one for light and one for dark. An app names its own in an extension, `extension Color { static let quiet = Color("#74716c\|#a5a5a5") }`, and writes `color: .quiet`. `tint.opacity(0.22)` is a colour see-through, also a role (`Color.accent.opacity(0.22)`) or a pair. Text follows the system's text size (Dynamic Type, Android's font size), up to twice normal; fields grow with it. `Themed("dark") { … }` gives one part of the screen a scheme of its own. `ui.isDark()`, `ui.textScale()` |
| Another program's picture | `Viewport(image) { e -> … }` shows what something else draws and hears what is done on it; `app preview` (tools/app) runs an app with no window for it: frames on stdout, input on stdin, reloaded at each save (macOS) |
| One component by itself | A function under `@preview("Empty list", width: 300)` that gives a `Component` or a `Node` is shown alone, or beside the others of its file, by `app preview` and by an editor that uses it, with the data the function gives it. Nothing of it gets into the app |
| Agents | `app mcp` (tools/app) runs the app with no window as an MCP server on stdio: a coding agent reads the screen (the accessibility tree), taps, types, scrolls, goes back, takes screenshots and hot-reloads the code it edited (`ui.runAgent`, module `agent`) |
| Navigation | `navigatorFrom(root)`: `push`, `pop`, `replace`; named screens (`route`, `go("note", "7")`), which come back after a hot reload and after the system stopped the app (Android's saved instance state, iOS's scene restoration; not after the user closed it); links open them: `helpdesk://note/7` or `https://help.example.com/note/7` (set in `[app.links]`) opens `note` with `7`, and `nav.onLink { url -> }` sees each link first; `nav.onClose { }` in the function that makes a screen runs once it is gone for good, to end what it started; `nav.around { screens, width -> }` puts what stays still beside or over the screens (a side bar on a wide window). On Android a link while the app runs starts it again at the linked screen (NativeActivity has no `onNewIntent`). Not yet run on a phone; slide transition; iOS edge swipe; Android back |
| Images | PNG (every type, interlaced), JPEG (baseline and progressive; a photo turned upright as its EXIF orientation says), GIF (animated: transparency, interlacing, every disposal), WebP (lossy, lossless, with alpha, animated; pixel for pixel what libwebp gives) and SVG (paths, shapes, groups, `use`, transforms, viewBox, fills, strokes with caps, joins and dashes, gradients, opacity, a `<style>` sheet of names, classes and ids; drawn at 3 pixels a point, laid out at its size in points; no text, embedded images, clip paths, masks, patterns or filters). Animated images play in the `image` view; `contain`, `cover`, `fill`; rounded corners; bundled assets via `asset(name)`; LRU cache. Pictures on the web, `imageUrl("https://…")`: fetched in the background (the image shows its placeholder until then, a failed fetch is tried again after 15 s) and kept in the app's cache folder, so they show at once the next time and offline. On Android the app needs `permissions = ["INTERNET"]`; https checks the server against Android's own roots. Not yet tried on a real iPhone |
| Text | the system font (SF, Roboto) read by Suraes: kerning, variable weights, wrapping, sub-pixel positioning. What it lacks comes from the system's other fonts, mapped, not read: symbols such as ☐ and ✕ (Apple Symbols, Zapf Dingbats, Noto Sans Symbols), and Chinese, Japanese and Korean (PingFang, Hiragino Sans, Apple SD Gothic Neo, Noto Sans CJK: a variable CFF2 font on Android 16, its own bold), the font of the user's language first. Right-to-left text: the Unicode bidi algorithm (passes Unicode's conformance tests), Arabic joining, the font's OpenType substitutions (GSUB) and mark positioning (GPOS), glyph for glyph as HarfBuzz shapes them; Arabic and Hebrew from the system's fonts (SF Arabic, SF Hebrew, Noto Naskh Arabic); Devanagari shaped as HarfBuzz shapes it (syllables, conjuncts, reph, matras), from Kohinoor or Noto Sans Devanagari; a right-to-left `text` lines up on the right, and `RichText` puts the words of its spans in the bidi order, line by line. Colour emoji from the system's emoji font (Apple Color Emoji's `sbix` pictures, PNG on macOS and `emjc` on iOS, unpacked by an LZFSE decoder in Suraes, Noto Color Emoji's `CBDT` pictures, and its `COLR` layers of paint, gradients and all, on Android 14 and later, with the flags from Android's second emoji font), each sequence as one picture when the font has it: skin tones, flags, keycaps, people joined by zero width joiners (Apple's families made by its `morx` table show their people side by side) |
| Accessibility | VoiceOver and the macOS accessibility tree; on Android a tree of invisible proxy views, built only while a screen reader runs; on the web a tree of elements with WAI-ARIA roles and states, focus shared with the keyboard, live regions (`ui.announce`, `ui.announceNow`), more contrast and forced colours (`web/README.md`: checked with the browsers' own trees, axe-core and keys; not yet with a person's screen reader) |
| UI tests from outside | `TestId(child, "SendButton")` names a node; after `ui.showTestIds()` (only in a build that tests drive) the names are `resource-id`s for UiAutomator on Android 11 and later and accessibility identifiers on iOS and macOS, so Appium finds nodes by them. On the web they are the elements' `id`s (`ui.showTestIds()`). Not on Windows or Linux yet |
| Painting | CPU rasterizer with anti-aliased shapes; damage-rect repaint; one paint per display frame |

On iOS and Android, keyboards and screen readers need an object the OS knows: the package
keeps one hidden input view (and, for TalkBack, invisible proxy views). They draw nothing.

## Performance

Measured against SwiftUI, Jetpack Compose, Compose Multiplatform, React Native and Flutter
on an iOS simulator and an Android emulator (one Mac; not phones). The whole table is one
session with an earlier and smaller build of this package, and is kept for the order of the
results; today's figures (22 December 2026) and how to repeat every measurement are in
[docs/multiplatform/benchmarks.md](../docs/multiplatform/benchmarks.md), where the todo
example's debug APK is 6.26 MB (one ABI):

| | ui | Others |
|---|---|---|
| Android APK | 2.2 MB then; 6.26 MB today | Compose 2.1, Flutter 16.2, React Native 18.3 |
| Android cold start | 234–311 ms | Compose 344, CMP 328, Flutter 496 |
| Tap on a 1,000-row list (iOS) | 1.0 ms | SwiftUI 5.3, CMP 8.0 |
| Memory, Android / iOS | 24 / 19 MB | Compose 27, Flutter 64 / SwiftUI 17, CMP 24 |
| Android scroll, slowest 1% of frames | about 40 ms | Compose 31, Flutter 35 |

Android scrolling is still behind: Suraes needs about 0.6 ms per frame, but handing a full
CPU-drawn frame to the emulator's window takes 9–10 ms. A GPU-backed buffer path is the next
step.

## Not yet

- What a release needs (store packaging, crash reports, CI, real devices) and in what order: [docs/multiplatform/PRD.md](../docs/multiplatform/PRD.md).
- What the others have and this does not is listed in [ROADMAP.md](ROADMAP.md) (W7 to W9): blur, date ranges, animated list changes, app lifecycle, connectivity, files, sound, translations.
- The system font's own italic (it is the upright font leaning; a font of the app's uses its italic file).
- Real-device testing; App Store and Play Store signing are written but untested.
- GPU rendering; SIMD in the rasterizer.
- Indic scripts past Devanagari (Bengali, Tamil and the others), web (WOFF) fonts, the variable colour fonts' `VarStore` (COLR paints are drawn at their default values), Apple's AAT (`morx`) shaping (so Apple's newer emoji families show side by side).
- SVG text, embedded images, clip paths, masks, patterns and filters; HEIC and AVIF (on a Mac `systemPicture` reads them through the system).
- Hot reload on an iPhone (iOS runs only signed code).
- Windows on real machines, and Windows' accessibility and input methods.

## Fonts

`fonts/` holds Roboto and Noto Sans Arabic (SIL Open Font License, see `fonts/OFL.txt`) for the
tests, and `tests/data/NotoColorEmoji-Subset.ttf` a few pictures of Noto Color Emoji (the same
licence). Apps use the system's fonts and do not bundle these.

`src/webptables.sur` holds libwebp's constant tables and `src/webp.sur` follows its decoder
(Copyright (c) 2010, Google Inc.; BSD licence, see `tools/webp/LICENSE-libwebp.txt`).
