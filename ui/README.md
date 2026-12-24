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
Objective-C runtime on Apple platforms, NativeActivity and JNI on Android). Fonts (TrueType and colour
emoji), PNG, JPEG, GIF, WebP and SVG are decoded in suraes too.

```sh
suraes add ui                # or ui@0.1.0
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

This version of `ui` needs suraes 0.7 (it was checked with suraes main; ui 0.1.0 works with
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
page has one file that is not suraes, `web/loader.js`, the same for every app. It needs WebAssembly JavaScript Promise Integration (Chrome and Edge 137, Firefox 153, Safari 27; MDN's data); an older browser gets a message in the page. Tried in Playwright's Chromium, Firefox and WebKit, not yet on a phone or with a real screen reader. See
[`web/README.md`](web/README.md) for what works, what does not yet, and the check that compares the
canvas with a native render, pixel for pixel, in Chromium, Firefox and WebKit.

With `dev`, each save builds only the app's own code and the running
app loads it, on the iOS simulator, an Android device or emulator, or in a macOS window. A
reload took 1.8 s median for the todo example, 1.8 s for the helpdesk app and 5.2 s for an app of
60,000 lines on 23 December 2026 (Apple M5, measured through `app mcp`, which uses the same
compile step; see [benchmarks](../docs/multiplatform/benchmarks.md)). The
screens the app opened by name (`nav.route`, `nav.go`) are opened again by the new code, so it
stays on the screen it was on, and the signals keep their values. A signal made where the
app sets itself up, or where a named screen is built, is matched with the one the code before
made at the same place (the same screen, the same position, the same type down to its
fields). From the first one that changed, that screen's signals start again from what the
new code sets up, as with React Native's Fast Refresh and Flutter's stateful hot reload.

How an app keeps its state, and where each piece goes, is in [STATE.md](STATE.md).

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
| Lists | `list(count) { i -> … }` builds, lays out, paints and hit-tests only the rows in view; each row is as tall as its content (or all `itemHeight` tall, faster still); `scroll` and `list` refresh when pulled down (`onRefresh`, `refreshing`); `list(onEnd:)` asks for more when its last row comes near |
| Text and fields | `text(align:, maxLines:, lineHeight:, italic:, underline:, strike:)`; `field(autofocus:, onFocus:, maxLength:, filter:, enabled:)`; `fieldRef()` moves the focus, Tab and a "next" return key go to the next field |
| Drag and drop | `dragSource(child, data=id)` is held to lift it (a mouse drags at once), `dropTarget(child, accepts:, onOver:) { d -> }` takes it: outlined while it is over it, edges of scroll views scroll, what nothing takes slides back; screen readers pick up and drop |
| Selection | a long press or a double tap selects a word in a `field` or a `selectableText`, grips take more, a menu cuts, copies, pastes; the mouse and a right click on a Mac |
| Control | `scrollRef()` scrolls to a place, a row or the end, `onScroll` hears where it is; `adaptive { width -> … }` builds for the width it gets; `interceptBack` asks before a screen is left; `after` and `every` are timers |
| Widgets | `text`, `button`, `field`, `image`, `appBar`, `checkbox`, `toggle` (a switch), `spinner` |
| Over the screen | `dialog(title, message, actions)` and `sheet(content)` (dragged down to close; `stops=[0.4, 0.9]` rests at heights in between; in the tree while open, wherever; a tap outside or back closes them, screen readers see only them); `toast(message)` for a few seconds |
| Forms | `radio`, `radioGroup`, `segmented`, `stepper`, `chip`; `rating(value) { v -> }` (tap or slide along the stars) and `stars(4.5)` to show a score; `pinField(code, length:, secure:, onComplete:)`, a box for each character of a code; `tagsField(tags, draft) { ts, d -> }` (a comma or return makes a tag, a cross takes it away); `signaturePad(strokes) { s -> }` to sign with a finger; `formField(label, field, error:, help:)` puts a label over a field and an error or help under it; `section(rows, title:, footer:)` groups rows on a card with dividers, `form(sections)` scrolls them |
| Pickers and menus | `slider`, `rangeSlider`; `dropdown(options, selected)` opens a menu under it; `menuButton(options)` (three dots), `contextMenu(child, options)` on a long press, `tooltip(child, message)`, `actionSheet(options, destructive:)` from the bottom; the runtime places and closes the menus |
| Dates, times and search | `dateField(value)` opens a calendar, `timeField(value, step:)` an hour and minute picker (the runtime runs both; values are "YYYY-MM-DD" and "HH:MM"); `searchBar(query, suggestions:)` with a clear button; `autocomplete(value, options)` lists what holds the text |
| Messages and links | `snackbar(message, action:, onAction:)` at the bottom, gone by itself, taps passing by it; `link(text, url)` and `openUrl(url)` open the browser or the app for `mailto:` and `tel:` |
| States | `emptyState(icon, title, message:, action:)`, `errorState(message) { retry }`, `skeleton`, `skeletonItem` placeholders while loading, a light sweeping over them all together; `expandable(title, open:, children:)` opens to show more |
| Tabs | `tabs([(title, screen)])`: a bottom bar (or `top=true`), each tab keeps its state; `tabBar` alone; `tabNavigator(titles)`: a stack of screens for each tab (`nav.root(i, screen)`), the bar staying put as they push and pop |
| Gestures | `pressable(child, onTap:, onLongPress:, onDoubleTap:)`; `swipeable(row) { dismissed }` slides a row away; `swipeActions(row, buttons)` opens a row on buttons behind it; `draggable(child, axis:) { drag -> … }`; `hscroll(children)` scrolls sideways (trackpad too), and `hlist(count, itemWidth:) { i -> … }` builds only the items in view. The innermost view that takes the direction a finger first moves in gets the touch; `tapArea(child) { … }` takes a tap anywhere in a page |
| Input | tap, press feedback, drag-to-scroll with fling; text fields with caret, selection and IME composition (CJK), one line or many (`maxLines`: wraps, grows, return starts a new line); e-mail, URL, number, phone and password keyboards |
| Wide screens and steps | `splitView(list, detail, showDetail:)` puts the two side by side from `minWidth` (720) and one at a time under it; `navigationRail(items, selected)` for side tabs; `drawer(content)` slides a side menu in from the left, and `drawerSwipe { open }` lets a swipe in from the left edge open it; `fullScreenSheet(content, title:, actions:)` covers the screen; `popover(child, content:)` opens a bubble under a view (the runtime places and closes it), or next to it with `beside=true`; `holdPicker(child, labels, onPick:)` opens a bar of options over a control, by a tap or by holding and sliding on to one (reactions); `wizard(steps, current, content:)` numbers the steps with Back and Next |
| Every size of screen | `widthClass(width)` names a width "sm", "md", "lg", "xl" or "xxl" (from 600, 840, 1200 and 1600 points, the numbers Android and Material use for windows), `heightClass` a height; `byWidth(width, sm, md:, lg:, …)` picks a value; `forSpace { space -> … }` builds a view for its own width, the screen's size and the fold that crosses it; `twoPane(first, second)` puts two panes side by side when wide, one at a time when narrow, and one on each side of a hinge or of a screen that stands bent, wherever on the screen it is; `navigationFrame(items, selected, content)` is a bar of tabs on a phone, a short screen or a bent one, and a rail otherwise. The fold is read on Android (the system's display features and the hinge's angle, no Jetpack) and on an iPhone that folds (iOS 27.1). The same code serves a phone, a phone that unfolds, a tablet, a window and a browser |
| Pages and scrolling | `pages(count, page, onPage:)` turns full pages one swipe at a time, `pageDots(count, page)` under them; `verticalPages(count, page, onPage:)` turns them up and down (swipe, wheel or keys); `carousel(count, itemWidth:)` comes to rest on a card (after a trackpad scroll too); `stickyHeader(child)` stays at the top of a `scroll` until the next one pushes it up, and `list(headers:)` does the same in a lazy list; `largeTitleScreen(title, content, actions:, search:)` has a large title that scrolls under the bar as its small title fades in; `reorderableList(rows) { from, to -> }` moves a row dragged by its handle (scrolling at the edges; a screen reader picks a row up and puts it down with the handles) |
| Pinch, zoom, shared elements | `pinchable(child) { p -> }` gets two-finger pinches and turns (`p.scale`, `p.turn`, `p.dx`, `p.dy`; a Mac trackpad's too); `zoomable(child, maxZoom:)` zooms about the fingers, pans once zoomed, and zooms in or out on a double tap; `hero(tag, child)` on two screens flies the view from one to the other as the navigator slides |
| Drawing and charts | `drawing(height:) { p -> }` draws with a `Pen`: lines, rectangles, circles, filled polygons, arcs, wedges and text, cut to its box; `lineChart(series, labels:, names:)`, `barChart(values, labels:)` and `pieChart(values, labels:)` with round axis values and keys, read out by screen readers; with `onPick` a finger reads a line or bar chart (`picked` shows a line and the values); `gauge(value, max:, title:)`; `colorPicker(selected) { c -> }` swatches and `colorMixer(value) { c -> }` any colour (a saturation and brightness square and a hue bar; `hsvOf`, `hexOfHsv`) |
| Calendars, timelines, trees | `calendar(month, selected:, marked:, onMonth:) { day -> }` shows a month with event dots; `timeline(steps)` with done, current and coming steps; `treeView(items, expanded:, selected:, onToggle:) { id -> }` with folders that open (`toggled` keeps the open ones); `pagination(page, pages:) { p -> }`; `breadcrumbs(places) { i -> }`; `avatarGroup(names, max:)` with "+3" |
| Chat, boards, countdowns | `chatView(messages)` shows `ChatMessage` bubbles by day, opening at the newest and staying there; `chatComposer(draft) { draft, sent -> }` a growing field and a send button; `kanban(columns, drag) { move -> }` cards dragged between columns (`kanbanMoved` applies the move); `countdown(until, onDone:)` ticks down each second |
| Rich text, tables, Markdown | `richText([span("Read the "), span("terms", link=url), span(" first", bold=true)])` wraps spans of several styles and opens links; `selectableText(s)` is text to select and copy from (`copyText`, `pastedText` reach the clipboard); `table(columns, rows, sortColumn:, onSort:)` sorts by a header, numbers as numbers; `markdownView(src)` shows Markdown (headings, lists, task boxes, code, quotes, tables, links) with the markdown package |
| Share and haptics | `share(text, subject:)` and `shareButton(text)` open the system share sheet; `haptic("light" \| "medium" \| "heavy" \| "selection" \| "success" \| "warning" \| "error")` is felt in the hand (iOS feedback generators, Android haptic constants, a Mac's Force Touch trackpad) |
| Device, battery, network | `deviceInfo()` (platform, model, system version, the app's version and build), `battery()` (level, charging), `network()` (online, and over "wifi", "cellular", "ethernet"; views are built again when iOS or macOS tells of a change; Android asks each time and needs `ACCESS_NETWORK_STATE` in `[app] permissions`) |
| Screen, status bar, review | `keepScreenOn(on)` (iOS idle timer, Android `FLAG_KEEP_SCREEN_ON`, a Mac power assertion), `statusBarStyle("light" \| "dark" \| "auto")` (iOS, Android), `requestReview()` (StoreKit on iOS and macOS; the Play Store page on Android) |
| Files and passwords | `pickFile(types) { path -> }` and `saveFile(name, bytes) { at -> }` (iOS document picker, macOS open and save panels; not yet on Android); `field(autofill: "username" \| "password" \| "newPassword" \| "oneTimeCode" \| …)` for the system's saved passwords and codes |
| Languages | `locale()` (`tag`, `language`, `region`, `rtl`), `languages()`, `setLanguage(tag)`, `t(key, args)` and `tn(key, n, args)` from `assets/texts/<tag>.txt` with CLDR plurals, `useTexts(tag, content)`; a missing key stops `suraes app`; `formatNumber`, `formatMoney(amount, currency)`, `formatDate(day, style:)`, `formatTime`, `firstWeekday()`; calendars start on the region's first day; the views are mirrored for languages written from the right, and the caret in fields (one line or many) goes by the bidi order; `resetLanguages()` for tests |
| Speech, sound, motion | `speak(text, language:)`, `stopSpeaking()`, `playSound(path)`, `stopSound()`, `startRecording()` and `stopRecording()` (needs `microphone`), `motion()` (the accelerometer in g; none on a Mac), `lockOrientation("portrait" \| "landscape" \| "any")` |
| Audio player | `audioPlayer()`: a file or an `https://` URL (a long MP3, a live stream), or a queue; `play`, `pause`, `seek`, `skip`, `setRate` (0.5–2, pitch kept), `setVolume`, `next`, `previous`; `state` is a signal (loading, playing, paused, buffering, ended, failed, with position and length); `nowPlaying(title, artist:)` for the lock screen of iOS and macOS. AVPlayer on Apple, MediaPlayer on Android |
| Recorder | `audioRecorder()`: `start(path)` into a `.wav` (16-bit PCM, one channel, 22 050 Hz by default) or `.m4a`; `pause`, `resume`, `stop { recording -> }`, `cancel`; `state` is a signal with the time recorded and a level from 0 to 1 about twenty times a second, for a waveform. Needs `microphone` |
| Video | `videoPlayer()` (an audio player with a picture: `load` a file or an `https://` URL, `play`, `pause`, `seek`, `setRate`, `setLoop`, `state` with the picture's size) shown with `video(player, fit:, radius:, poster:)`. The picture plays on a layer under the canvas, so the processor copies no frame; what a `stack` puts over it stays over it. On Android call `prepareVideo()` (or make the player) before `run` |
| Camera | `camera()`: `start(front:)`, `flip`, `setFlash`, `takePhoto(path)` (JPEG), `startRecording(path, sound:)` and `stopRecording` (MP4), `stop`, `state`; shown with `cameraPreview(cam, fit:, radius:)`, on a layer under the canvas like a video. Let go while the app is in the background. Needs `camera` (and `microphone` for sound); on Android make it before `run`. The iOS side has not run on a device yet |
| Video files | `readVideo(path) { file -> }`: its upright size, length and whether it has sound, and `still(seconds, maxSize:, exact:)` for a timeline or a cover; `Image.toJpeg(quality)` makes a file of one |
| Photo library | `mediaPicker(kinds:, most:)` with `mediaGrid(picker)`: a grid of the device's photos and videos to choose several from, numbered in order; `picker.files() { files -> }` copies them into the cache. Under it: `mediaAlbums`, `mediaItems`, `mediaThumb`, `mediaFile(m, webOnly:)` (HEIC to JPEG). Needs the `media` permission, which may be `partial` (the user shares only some) |
| Signing in through the browser | `browserSession(url, callback) { r -> }` shows a page in the system's browser over the app until it goes to `callback` (`com.example.app:/signed-in`): `.done(url)`, `.cancelled` or `.failed(why)`. With the [oauth](../oauth/) package it signs in with any OAuth or OpenID provider. On Android name the scheme under `[app.links]`; Google takes such an address for iOS clients only |
| Crash reports | `onCrash { report -> }` at the start of the app gives what went wrong before: a panic (with its place in the source), a crash in native code, a stack overflow, an app that did not answer (Android 11), and the app's own `reportError(message)`. Each has the calls that led to it, the last fifty `crashNote(text)`, the id given to `crashUser(id)`, the version, the system and the device. Nothing is sent: send `report.json()` where you want and then `forgetCrash(report)`. `app symbolicate report.json` names the functions |
| Screen edges | the UI stays inside the safe area: clear of the status bar, the notch or camera cutout (also beside it in landscape), the home indicator and the navigation bar, whose strips show the app's background. On Android 11 and later the app is drawn edge to edge, as Android 15 and 16 require, with bar icons that match the theme. The soft keyboard shortens the UI, and the scroll views around the field being typed in scroll to keep it in view; on Android a tap on the field brings back a keyboard put away with the back key. With `drawUnderBars()` the app draws under the bars instead (a header colour or a photo to the top edge), and `safeArea(child)` keeps what must stay clear of them |
| Storage | `storage()`: text values by key kept on the device between runs (settings, the last screen), written so a crash never leaves half of them |
| Permissions | `permission(kind)` for camera, microphone, location, photos, media (photos and videos), contacts and notifications: `granted`, `ask`, `denied` (Android may ask again), `blocked` (only the settings change it: `openAppSettings()`); `askPermission(kind) { status -> }` shows the system's dialog and gives the answer before a frame. Name them in `suraes.toml` under `[app.permissions]` with the reason iOS shows (the app tool writes the manifest and Info.plist entries). On Android the answer is read when the app comes back from the dialog (a NativeActivity is not given the result). `permissions.useFake()` for tests. Not yet run on a phone |
| Notifications | `notify(title, body:, link:, after:, id:)` shows one outside the app; a tap opens the app at its `link` (as a deep link); `cancelNotification(id)`. iOS: now or after a delay, banners while the app is in front too. Android: now only (a later one needs a Java receiver), in a "Notifications" channel, with the app's icon. A Mac: bundled apps only. Ask for `notifications` first. Push on iOS (`push = true` in `[app.ios]`): `registerForPush { token -> }` gives the APNs token and `pushService()` says which of Apple's services it is for; a push with a `link` opens there when tapped, also when the app was closed. `onNotification { n -> }` hears what comes while the app is in front (and may keep it quiet) and what is tapped; `setBadge(n)`, `clearNotifications()`. Android push (FCM) needs Firebase's Java library, so there is none. Not yet run on a phone |
| Photos | `pickPhoto(maxSize:) { path -> }` (the iOS library, no permission needed) and `takePhoto(maxSize:) { path -> }` (the camera, iOS and Android 10+): a JPEG in the app's cache folder, upright, its longer side at most `maxSize`; "" when cancelled. On Android the camera app writes into a MediaStore entry that is read when the app comes back, then removed. On Android `pickPhoto` shows a grid of the runtime's own with the 60 newest photos (MediaStore thumbnails) and needs the `photos` permission, since the system's picker answers through an activity result a NativeActivity never gets; back or Cancel closes it with "". Not yet run on a phone |
| Device owner | `canAuthenticate()`; `authenticate(reason) { r -> }` gives "ok", "failed" or "unavailable". iOS and macOS: LocalAuthentication (Face ID or Touch ID, then the passcode; name the Face ID reason as `[app.permissions] biometrics`). Android: the system's screen-lock confirmation, its answer read from a Keystore key that works only within 3 seconds of the owner confirming (BiometricPrompt needs a Java callback class), so a confirmation in the 3 seconds before also counts. Not yet run on a phone |
| Location | `locate { l -> }` gives `latitude`, `longitude`, `accuracy` (m) and `age` (s), or nil. iOS and macOS: a fresh fix (`CLLocationManager.requestLocation`). Android: the newest fix the system already has (GPS, network, fused), since asking for a new one needs a Java listener; look at `age`. Ask for `location` first. Not yet run on a phone |
| Secure storage | `secureStorage()`: secrets by key (a sign-in token): the Keychain on iOS and macOS (this device only, after first unlock), and on Android values encrypted with an AES-GCM key that the Android Keystore makes and keeps, in the `no_backup` folder. On Android use it on the UI thread. Simulator builds carry the Keychain entitlements they need |
| Icons | `icon(name, size:, color:, label:)`: 336 icons of our own, drawn by suraes from outlines on a 24 grid (no font, no file; about 26 KB of text in the program), in any colour, grown with the system's text size, turned round in right-to-left layouts where they point somewhere; three styles (`line`, `soft`, `solid`: set `node.style`) and the old Material Symbols names still work (see [docs/icons.md](docs/icons.md); `iconNames()` lists the names). With a `label` a screen reader says it as a picture. `iconButton(name, label) { … }`: a round target 44 points across |
| Panels and people | `card(children, onTap:)`: the surface colour, rounded, with a thin border, pressable with `onTap`. `divider(vertical:, inset:)`: a hairline. `avatar(name, source:)`: a round picture, or the name's initials on a colour the name picks. `column` and `row` take `border` (a colour or role), `shadow` (a soft shadow that many points deep) and `gradient` (`gradient(from, to, across:)`); `card(shadow:)` is raised instead of bordered |
| Badges and progress | `badge(child, count:, dot:)`: a count ("99+" past 99) or a dot in a pill on the corner of an icon, icon button or avatar, read after it ("Inbox, 3"). `progress(value)`: a bar, or with `ring` a ring, from 0 to 1, read as a percentage |
| Buttons and list rows | `button(text, style:, icon:, enabled:)`: text, filled, tonal or outlined, with an icon before the text; disabled ones are dimmed and do nothing. `listItem(title, subtitle:, leading:, trailing:, onTap:)`: a list row read as one button. `row(align:)` "center", "top" or "bottom" keeps every child at its own height there, and "baseline" lines its texts up on one baseline |
| Layers | `stack(layers)`: views one over the other, the last on top; a tap goes to the top one under the finger. `positioned(child, align:, margin:, x:, y:)` pins a layer at its own size to a side or corner, or at a place of its own. `fab(icon, label, text:)`: a floating action button to pin over a screen. `fit(child)` makes a row or column as wide as what is in it; `center(child)`, `align(child, at:)`, `sized(child, width:, height:)` and `aspect(child, ratio)` place and size one view |
| Flowing and grids | `wrap(children, gap:, runGap:)`: children at their own width, onto the next line when one is full (tags, chips). `grid(children, columns:, minWidth:)`: equal columns, a fixed number or as many as fit, rows as tall as their tallest cell; `lazyGrid(count, columns:, itemHeight:) { i -> … }` builds only the rows in view |
| Fonts | `useFont("Lora", ["fonts/Lora-Regular.ttf", "fonts/Lora-Bold.ttf"])` adds the app's own (`.ttf`, `.otf`, variable; each file says its weight and slope), `defaultFont("Lora")` uses it everywhere; `text(font:, weight:, letterSpacing:)`, also in `span` and `textStyle`; "mono" and "serif" are the system's |
| Text styles and opacity | `text(s, style:)`: display, title, heading, subtitle, body, small or caption; `textStyle(name, size:, bold:, color:, font:, weight:, letterSpacing:)` changes one or adds the app's own. `opacity(child, value)` shows a view see-through; `transform(child, dx:, dy:, scale:, rotate:)` paints it moved, scaled and turned (taps follow it), for motion with `animated`; `appear(child, from:, to:)` makes a view fade, slide or grow in the first time it shows, and out when it leaves |
| Work off the UI thread | `background(work) { result -> … }`: `work` runs on a task of its own (a network call, a file), `done` gets its result on the UI thread and the screen is drawn again |
| Animation | `animated(v)`: a number that eases to a new value (`to(v, duration:, curve:)`, curves `easeOut`, `easeIn`, `easeInOut`, `linear`, `spring`), the screen drawn each frame only while it moves; `mixColor` for colours between two; switches and checkboxes slide, dialogs fade in and out, sheets slide up and down, screens slide |
| Components | about 150 ready, styled parts through one module, named like types: `import pkg.ui.components.{Button, Alert}` then `Button("Save") { … }` (written by area in `src/parts`: `actions`, `display`, `feedback`, `forms`, `navigation`, `overlays`, `layout` and the blocks `marketing`, `accounts`, `commerce`, `apps`): buttons, inputs, alerts, tabs, menus, dialogs, pricing, sign-in, carts. One model of `tone`, `style` and `size`, six computed themes in light and dark (`chooseTheme("harbor")`, `themeFromAccent("brand", "#0e7c86")`), contrast checked in every theme, 44 point targets, right-to-left and text at twice the size tested. See [COMPONENTS.md](COMPONENTS.md) |
| Theme | light and dark, following the system (also while the app runs) unless the app picks one: `ui.theme("dark")`; `ui.accentColor("#16a34a")` for its own accent. Colours may name roles that follow the theme, such as `"text"`, `"muted"`, `"surface"`, `"accent"` and `"danger"`, or give a pair for light and dark, `"#ffffff\|#1c1f26"`. Text follows the system's text size (Dynamic Type, Android's font size), up to twice normal; fields grow with it. `ui.isDark()`, `ui.textScale()` |
| Agents | `app mcp` (tools/app) runs the app with no window as an MCP server on stdio: a coding agent reads the screen (the accessibility tree), taps, types, scrolls, goes back, takes screenshots and hot-reloads the code it edited (`ui.runAgent`, module `agent`) |
| Navigation | `navigator(root)`: `push`, `pop`, `replace`; named screens (`route`, `go("note", "7")`), which come back after a hot reload and after the system stopped the app (Android's saved instance state, iOS's scene restoration; not after the user closed it); links open them: `helpdesk://note/7` or `https://help.example.com/note/7` (set in `[app.links]`) opens `note` with `7`, and `nav.onLink { url -> }` sees each link first; `nav.onClose { }` in the function that makes a screen runs once it is gone for good, to end what it started; `nav.around { screens, width -> }` puts what stays still beside or over the screens (a side bar on a wide window). On Android a link while the app runs starts it again at the linked screen (NativeActivity has no `onNewIntent`). Not yet run on a phone; slide transition; iOS edge swipe; Android back |
| Images | PNG (every type, interlaced), JPEG (baseline and progressive; a photo turned upright as its EXIF orientation says), GIF (animated: transparency, interlacing, every disposal), WebP (lossy, lossless, with alpha, animated; pixel for pixel what libwebp gives) and SVG (paths, shapes, groups, `use`, transforms, viewBox, fills, strokes with caps, joins and dashes, gradients, opacity, a `<style>` sheet of names, classes and ids; drawn at 3 pixels a point, laid out at its size in points; no text, embedded images, clip paths, masks, patterns or filters). Animated images play in the `image` view; `contain`, `cover`, `fill`; rounded corners; bundled assets via `asset(name)`; LRU cache. Pictures on the web, `imageUrl("https://…")`: fetched in the background (the image shows its placeholder until then, a failed fetch is tried again after 15 s) and kept in the app's cache folder, so they show at once the next time and offline. On Android the app needs `permissions = ["INTERNET"]`; https checks the server against Android's own roots. Not yet tried on a real iPhone |
| Text | the system font (SF, Roboto) read by suraes: kerning, variable weights, wrapping, sub-pixel positioning. What it lacks comes from the system's other fonts, mapped, not read: symbols such as ☐ and ✕ (Apple Symbols, Zapf Dingbats, Noto Sans Symbols), and Chinese, Japanese and Korean (PingFang, Hiragino Sans, Apple SD Gothic Neo, Noto Sans CJK: a variable CFF2 font on Android 16, its own bold), the font of the user's language first. Right-to-left text: the Unicode bidi algorithm (passes Unicode's conformance tests), Arabic joining, the font's OpenType substitutions (GSUB) and mark positioning (GPOS), glyph for glyph as HarfBuzz shapes them; Arabic and Hebrew from the system's fonts (SF Arabic, SF Hebrew, Noto Naskh Arabic); Devanagari shaped as HarfBuzz shapes it (syllables, conjuncts, reph, matras), from Kohinoor or Noto Sans Devanagari; a right-to-left `text` lines up on the right, and `richText` puts the words of its spans in the bidi order, line by line. Colour emoji from the system's emoji font (Apple Color Emoji's `sbix` pictures, PNG on macOS and `emjc` on iOS, unpacked by an LZFSE decoder in suraes, Noto Color Emoji's `CBDT` pictures, and its `COLR` layers of paint, gradients and all, on Android 14 and later, with the flags from Android's second emoji font), each sequence as one picture when the font has it: skin tones, flags, keycaps, people joined by zero width joiners (Apple's families made by its `morx` table show their people side by side) |
| Accessibility | VoiceOver and the macOS accessibility tree; on Android a tree of invisible proxy views, built only while a screen reader runs |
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

Android scrolling is still behind: suraes needs about 0.6 ms per frame, but handing a full
CPU-drawn frame to the emulator's window takes 9–10 ms. A GPU-backed buffer path is the next
step.

## Not yet

- What a release needs (store packaging, crash reports, CI, real devices) and in what order: [docs/multiplatform/PRD.md](../docs/multiplatform/PRD.md).
- What the others have and this does not is listed in [ROADMAP.md](ROADMAP.md) (W7 to W9): blur, date ranges, animated list changes, app lifecycle, connectivity, files, sound, translations.
- The system font's own italic (it is the upright font leaning; a font of the app's uses its italic file).
- Real-device testing; App Store and Play Store signing are written but untested.
- GPU rendering; SIMD in the rasterizer.
- Indic scripts past Devanagari (Bengali, Tamil and the others), web (WOFF) fonts, the variable colour fonts' `VarStore` (COLR paints are drawn at their default values), Apple's AAT (`morx`) shaping (so Apple's newer emoji families show side by side).
- SVG text, embedded images, clip paths, masks, patterns and filters; HEIC and AVIF.
- Hot reload on an iPhone (iOS runs only signed code).
- Windows on real machines, and Windows' accessibility and input methods.

## Fonts

`fonts/` holds Roboto and Noto Sans Arabic (SIL Open Font License, see `fonts/OFL.txt`) for the
tests, and `tests/data/NotoColorEmoji-Subset.ttf` a few pictures of Noto Color Emoji (the same
licence). Apps use the system's fonts and do not bundle these.

`src/webptables.sur` holds libwebp's constant tables and `src/webp.sur` follows its decoder
(Copyright (c) 2010, Google Inc.; BSD licence, see `tools/webp/LICENSE-libwebp.txt`).
