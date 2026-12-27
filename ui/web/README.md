# ui on the web

An app made with `ui` runs in a browser tab: a `wasm32-wasi` module and a page of ours.

    app web              build/app/web: index.html, loader.js, media.js, app.wasm, files.json, fonts/, assets/
    app web run          the same, then serves it on http://localhost:8080 (--port N)

(`app` is `tools/app`; see its README.) Any static server does for the folder, and it works
from a copy on a disk behind one.

## What is in the page

`loader.js` is not Suraes, and the same for every app: it starts the module,
gives it a file system in memory (filled from `files.json`) and a few functions to draw and hear
(`env.web_*`), and passes the browser's events on. It has no logic of its own and no framework, no
build step, and nothing is fetched from another site. `index.html` has the canvas, a hidden text field and an
element for screen readers. `media.js` (sound, video, recording, the camera) is the page's second file, also
the same for every app: it is fetched the first time an app uses one of them, and never by an app that does
not. The two are about 23 and 7 KB compressed. Put both on the server, from the same build.

Everything else is `src/web.sur` and `src/webpage.sur`: the same layout, painting (into the module's
own memory, then `putImageData` of the part that changed), touch and key logic as on the phones.
`web.sur` says how it works.

## How it runs

A module cannot be called from a page after it starts, so `ui.run` does not return: its loop
waits for events with a function the page makes wait (WebAssembly's JavaScript Promise
Integration). MDN's compatibility data (checked 24 December 2026) has it on by default in Chrome and Edge 137, Firefox 153 and Safari 27. A browser without it gets a plain message in the page (`loader.js` checks first), not a blank canvas. The checks run Playwright's Chromium 161, Firefox 162 and WebKit 27.2. It waits for the next animation frame when
something moves, and for events alone when the screen is still, so an app that does not change
uses no time. The page needs no cross-origin isolation headers, no workers and no
`SharedArrayBuffer`.

## What the browser gives

| | |
|---|---|
| Pixels | a canvas the size of the page times `devicePixelRatio` (a fractional ratio too), painted by ui's own rasteriser: the same pixels as on a Mac |
| Input | pointer events (mouse, pen, touch with two fingers for a pinch), the wheel and a trackpad's pinch (Ctrl and wheel; Safari's gesture events), keys, hover and the pointer's shape |
| Typing | a hidden `textarea` holds the focused field's text: browsers do the editing, input methods compose in it, phones show their keyboard for it, copy and paste go through it |
| Typing code | in a `CodeEditor` the `textarea` holds only the lines near the caret, and keys that edit go to the app first; each message carries a number, so that a caret the page reports late does not undo one the app has moved since |
| Fonts | `fonts/` of the page, fetched before the app starts and kept where the runtime looks for a Linux machine's (`files.json`) |
| Assets | `assets/` of the project, fetched when the app first opens a file |
| Address | `#/screen/argument` of the navigator's top screen, as a history entry for each screen pushed; back and forward move the navigator; a link opens its screen |
| Screen readers | a tree of elements with structure, roles and states made from `Ui.accessTree()`, a moment after the screen settles; the page's focus and ui's are one; activating an element presses the control; `ui.announce` and `ui.announceNow` are live regions (see "Accessibility") |
| Appearance | `prefers-color-scheme`, `prefers-reduced-motion`, `prefers-contrast`, `forced-colors` and the browser's text size; the page being hidden or unfocused is the app's lifecycle |

## Storage that lasts

What an app writes under its home folder (`/home` in the page's file system: `ui.storage`,
`ui.dataFolder()`, `ui.cacheFolder()`) is kept in the browser's IndexedDB and is there after a reload
and after the tab is closed.

- **How.** One database for each app, named from its id (`"app"` in `files.json`, which `app web`
  writes from the project's id) and the folder of the page, so two apps on one origin do not see each
  other's files, and neither does another origin. Files are stored in pieces of 64 KiB, so a database
  file of megabytes is not written again whole for one page that changed. Everything is read before the
  app starts (it reads files without waiting); writes go out as soon as the program gives way (the
  next frame's wait), when the page is hidden or closed, and the app can wait for them with `fsync`
  (`ui.storage` does, and the call waits for the database and says if it failed). A page reloaded 50 ms
  after a 5 MB write kept it in all three browsers; a write that is still on its way to the database
  when the tab dies is lost, so call `fsync` (or use `ui.storage`) for what must not be. A write never waits for the database, so frames keep coming
  (a 5 MB write: no gap over 70 ms in the frames around its flush, in Chromium).
- **Why IndexedDB.** It is asynchronous (the app's own file calls are synchronous, so the page keeps the
  files in memory and writes behind), it holds binary data without encoding (localStorage holds text,
  about 5 MB), and it works in every browser. OPFS has synchronous handles only in workers, which this
  page does not use. The first write asks `navigator.storage.persist()` once, so that a browser that
  can will not empty it when the disk runs short (Firefox may ask the user). Safari empties the
  storage of a site that was not visited for 7 days unless the app is added to the Home Screen.
- **The cache folder** (`/home/.cache`) may be emptied and is kept to 64 MB: past that the oldest
  files go.
- **Refused or full.** In a private window, or with storage blocked or full, the app keeps running and
  keeps its files in memory for the session; `fsync` then fails, so `ui.storage().set` returns an error
  ("Operation not supported": the file is not kept) while the value stays readable until the tab closes.
- **`ui.secureStorage` stays not available** in a browser: there is no keychain, a script of the page can
  read anything the page can store, and calling site storage "secure" would be a lie. Keep a sign-in
  token in an `HttpOnly` cookie the server sets, or in `ui.storage` knowing it is ordinary site storage.
- **The sqlite package** works: SQLite is linked into the program (the package's `wasm/sqlite3.o`; see its
  README, "In a browser") and a database file under the data folder is stored like any file, in pieces
  of 64 KiB. The program's `fsync` (SQLite calls it at each commit, journal first) waits until the
  pieces are in IndexedDB, so a commit is there after a reload, and a tab closed in the middle of a
  transaction leaves a journal that the next start rolls back (checked in all three browsers).
  A write that is not synced goes out at the next turn of the page (`setTimeout` 0), not after a delay.
- **Two tabs of one app** would each keep the files in their own memory and write whole pieces
  back, undoing one another. The loader offers a lock for the sqlite package, which opens a database
  file in one tab only: `web_lock_try(path) -> 1/0` takes the browser's Web Lock `suraes:<app id>@<folder>:<path>`
  without waiting (0: another tab holds it) and `web_lock_release(path)` gives it back (counted: as
  many releases as tries; the tab's end frees all). A browser without Web Locks (an insecure page) says
  1 and protects nothing. Other files of the data folder are not protected: an app that writes the
  same file from two tabs keeps the last writer's pieces.

## The network from an app

`http.get`, `http.post`, `http.request` and `std.httpclient`'s `Client` (every method, headers, JSON, form
and multipart bodies, `onUpload`, `onDownload`, `toFile`, `Call`) work in a browser: the program asks the
page, which makes the request with `fetch` (the contract is in `docs/web-host.md` of the compiler's
repository). This needs a compiler with that standard library (a program compiled by an older one
fails on its first request with a message that says so). A new argument, `onData`, gives a client's
answer piece by piece as it arrives, which is how an event stream (`text/event-stream`) is read.

What a browser decides and a program cannot:

- **CORS.** A page can only read an answer if the server allows it (`Access-Control-Allow-Origin`),
  and a request with its own headers (anything but a few) is first asked about by a "preflight". A
  server that does not allow it looks to the app like a server that cannot be reached: one error,
  `network error (the server cannot be reached, the name is unknown, or the browser did not let this
  page read the answer: CORS, mixed content)`. The browser's console says which.
- **Headers** the browser owns (`Host`, `Cookie`, `Content-Length`, `Connection`, `Accept-Encoding`...)
  are dropped. **Cookies** are not sent unless `Client(credentials: true)`, and then the server must
  allow credentials. **Redirects** are followed by the browser. **Certificates** are the browser's.
- An **https** page cannot fetch `http://` URLs (mixed content), except `http://localhost`.
- **Cancelling** a `Call` is looked at while the request waits (it stops the wait), from the task that
  waits or from another.

Tasks: a program in a page has real tasks (`spawn`, `scope`, channels, `select`, `sleep`, generators),
each on a stack of its own that the browser keeps while it waits (JavaScript Promise Integration;
`task_start`, `task_wait` and `task_wake` in the loader). `ui.Background { ... }` runs its work in one, as
on every platform, so the screen keeps painting and answering while the work waits for the network, and
several pieces of work wait at the same time. Tasks take turns: one gives way when it waits (the network,
a sleep, a channel, a socket). Work that only computes for a long time holds the page still, as it would
hold one thread; let it wait now and then (a short `time.sleep`), or do it in steps. The work must not touch signals, as on
any platform. It needs a compiler with tasks in WebAssembly (Suraes main from 9d9f2588); a program built
with an older one runs its tasks one after the other, inside the frame that asked.

**WebSocket** (the `websocket` package) works through the page's own `WebSocket`; see its README ("In a
browser"). A task that receives waits on the socket and gives way meanwhile; the reconnecting `Live` runs
in a task of its own, as elsewhere.

## Accessibility

A canvas says nothing to assistive technology, so the page keeps a second layer: a tree of real elements
(`<main id="tree">`) at the places of the things they stand for, invisible, with the roles and states
WAI-ARIA names. A screen reader, a switch or voice control, and the browser's own find and tab keys work
on that tree; the canvas is `aria-hidden`. The tree is made from `Ui.accessTree()` (`src/access.sur`), the
same walk that gives VoiceOver, TalkBack and the Mac their flat list (`Ui.accessibility()`, unchanged),
with the groups the things are in, and is sent as lines of text to `renderTree` in `loader.js`, which
makes each element once and then changes it in place.

**What a person gets**

- *Structure.* Headings with levels (`Heading(level:)`, an `AppBar` or `Navbar` title is level 1), lists
  and their rows (`ListView`, with the place of each row, `aria-posinset` of `aria-setsize`, though only the
  rows built are in the tree), tab lists and tabs, radio groups, tables (`table`, `row`, `columnheader`,
  `cell`, `aria-sort`), menus, navigation landmarks (`BottomNav`, `Sidebar`, `Breadcrumb`), a toolbar, an
  alert, dialogs and sheets (`role=dialog`, `aria-modal`, named by their title). The page is one `main`.
- *Every widget by its role.* See the table below.
- *Names.* A pressable has the name the app gave (`label`) or the text in it; a field has its label (the
  hidden `textarea` takes it over while the field is edited); a picture has its `label` or is left out; a
  tappable picture with no label is left out too, so **give it a `label`**. `Unspoken` parts are left out.
- *Values that change.* Sliders and progress bars carry `aria-valuenow` and `aria-valuetext`, switches and
  checkboxes `aria-checked`, tabs `aria-selected`, collapsed sections `aria-expanded`, the current place
  `aria-current`; a field's text, caret and selection are in the hidden `textarea` while it is edited (as
  before, so browsers edit, input methods compose and phones show their keyboard).
- *Real places.* Each element is at its box, with the scroll applied, so touch exploration (VoiceOver on
  an iPhone, TalkBack) and switch access land on the right thing. Things scrolled out of view are in the tree
  at their places, so a reader moves over the whole page; a lazy list has only the rows it built.
- *Form errors.* A field with an error is `aria-invalid` and `aria-describedby` its error text (the error is
  not also read as the end of the name).

| Kind | Role and state | Keys (the app's own, the page passes them on) |
|---|---|---|
| Button, pressable | `button` | Space or Return |
| Checkbox, `Checkbox` | `checkbox`, `aria-checked` | Space |
| Switch, `Toggle`, `SwitchRow` | `switch`, `aria-checked` | Space |
| `RadioGroup`, `Segmented` | `radiogroup` with `radio`, `aria-checked` | arrows move within the group, Space chooses |
| `Slider`, `RangeField` | `slider`, `aria-valuenow` 0 to 100 (the place on the track) and `aria-valuetext` (the value as the app says it) | arrows by a step |
| `Tabs` | `tablist` with `tab`, `aria-selected` (the panel is the app's own content) | arrows move between tabs, Space selects |
| `ListView` | `list` with `listitem`, `aria-posinset`, `aria-setsize` | arrows scroll |
| `Table` | `table`, `row`, `columnheader` (`aria-sort`), `cell` | Tab on a sortable header |
| `Dialog`, `Modal`, `Confirm`, `Sheet`, `Drawer` | `dialog`, `aria-modal`, named | Tab wraps inside, Escape closes |
| `MenuButton`, `Menu`, runtime menus | `menu` with `menuitem`, the button `aria-haspopup` | Return opens, Tab or arrows move, Return picks, Escape closes |
| `Collapse`, `Accordion` | button with `aria-expanded` | Space or Return |
| `ProgressBar`, `ProgressRing`, `Progress` | `progressbar`, `aria-valuenow` | |
| `Spinner` | `progressbar` with no value | |
| `Heading`, bold text of 20 points or more | `heading`, `aria-level` | |
| `Alert` of tone danger or warning | `alert` | |
| `Field`, `Input`, `Textarea` | `textbox` (`aria-multiline`, `aria-readonly`, `aria-required`, `aria-invalid`) | typing |
| `BottomNav`, `Sidebar` | `navigation`, the chosen place `aria-current` | |

Not there yet: a combobox role for `Dropdown` and `Autocomplete` (they are buttons that open menus and
fields), tree and grid roles, a real `link` role for links inside rich text, `aria-controls`, Home and End on
sliders, and the selected tab's panel (`tabpanel`) because the panel is whatever the app draws.

**Focus is one thing.** The keyboard focus of ui (its ring) and the page's focus are the same:

- An element that takes the page's focus (Tab, a screen reader's cursor, a click on it) tells the app
  (event 20), which puts its ring on that control, scrolls to it and, for a field, opens it for typing.
- Where the app's focus goes (an arrow in a row of tabs, a dialog opening) the page's follows, a moment
  after the screen settles.
- Tab and Shift+Tab move through the controls in ui's order (`Ui.focusables`: the same list the native
  platforms' Tab walks), and leave the page at either end, so the keyboard is never trapped; in a dialog
  they wrap. A dialog takes the focus when it opens and gives it back to what had it when it closes. A new
  screen (a new address) puts the focus on its first heading.
- Space and Return press the control with the focus; the browser's own Tab, Ctrl and Cmd shortcuts are left
  alone except the shortcuts the app registered (`KeyShortcut`).
- A field being edited is the hidden `textarea`, over the field's box (not the caret), with the field's name;
  its element in the tree is hidden meanwhile, so a reader meets it once.

**Announcements.** `ui.announce(text)` goes to a polite live region (`role=status`), `ui.announceNow(text)`
to an assertive one (`role=alert`); a toast is said once, politely; form errors are said when they appear
(as on the phones) and are the field's description.

**Zoom and preferences**

- *Browser zoom* changes the page's size in CSS pixels and `devicePixelRatio`; the canvas is made again with
  one canvas pixel to each device pixel and everything is painted again at that size, with no blur (the check
  runs three zoom levels). Zoom that is a pinch of the visual viewport is the browser's own.
- *Text size.* ui's text scale is the browser's default font size over 16 (`font-size` of the root as
  computed): a person who sets "Large" in Chrome or Firefox gets text 1.25 times as large in the canvas, as
  an iOS or Android user does. Page zoom does not enter into it (it is the canvas getting more or fewer
  pixels). It is read at load and when the window changes size; a change made in the browser's settings
  needs a reload, as for any page.
- *Reduced motion* (`prefers-reduced-motion`) as before.
- *More contrast* (`prefers-contrast: more`): the built-in colours go to the ends of their range and the
  components' palette uses its text colour for secondary text and edges (`ui.theme.contrast()`, `setContrast`).
- *Forced colours* (`forced-colors: active`, Windows high contrast): a canvas cannot take the system's colours
  by itself, so the page reads `Canvas`, `CanvasText` and `Highlight` and ui paints its background, text, edges
  and focus ring with them (`theme.setForcedColors`). This is a theme switch, not the browser's own
  treatment: an image stays as it is, and an app that set a colour on purpose keeps it.
- *Focus always visible*: ui's ring follows the focus (it is painted whenever the ring is on a control, and
  taken away by a pointer press); the browser's own outline is off on the invisible elements.

**Cost.** The tree is made from the screen a moment after it settles (30 ms after the keyboard moved, 150 ms
otherwise), only when its text changed, and elements are changed in place, only the attributes that differ.
Measured in Chromium (`tools/web/a11y.mjs`, a list of a thousand rows scrolled with the wheel): a tree update takes 0.4 ms in the page (worst 0.8) in Chromium and 1 to 2 ms in Firefox and WebKit, the tree for the list screen is 2.8 KB, and frames keep their pace (taken on a busy machine, load above 40, so read them as an upper bound). The app's own part, `Ui.accessTree()` over the same screen, is about 0.01 ms (46 items) and 0.08 ms for 200 buttons all in the tree (`tests/access_cost_test.sur`).

**What a person still has to judge.** The checks above are what a machine can say: the browser's own
accessibility tree, axe-core, and keys. Only a person with a screen reader can say whether it is pleasant
and complete: whether the order reads right, whether names are good, whether a dialog is announced as one,
whether touch exploration on a phone lands where it should. The script below is for that.

**A script by hand (a few minutes).** Open the `a11y` scene (`suraes app web run examples/web-a11y-check.sur`,
or any app). Safari with VoiceOver on a Mac, then NVDA with Firefox or Chrome on Windows:

1. *VoiceOver (macOS)*: Cmd+F5 to turn it on, open the page in Safari. Press VO+Right until it reads
   "Account, heading level 1". You should hear the heading, then "tab group" and "Profile, tab, selected".
2. VO+Right to "Name, edit text, required". VO+Shift+Down (interact), type "Ana", VO+Shift+Up. Then VO+Right
   to Email, type "ana", VO+Shift+Up: it should say the field is invalid and read "Enter an address like
   name@example.com".
3. Move to "Subscribe to news, checkbox, unticked" and press VO+Space: "ticked". The same on "Alerts,
   switch".
4. Move to "Volume, slider, 50%"; VO+Shift+Up/Down (or arrow keys in interact mode) changes it and it says
   "60%".
5. Move to "Delete…, button" and press VO+Space: it should say a dialog opened ("Delete the account?,
   dialog") and the focus should be on its first button. Tab around: it stays in the dialog. Escape: back
   on "Delete…".
6. Press "Toast": it should say "Reply sent" without the focus moving. Press "Urgent": "Connection lost"
   cutting in.
7. Press "Inbox": the focus goes to "Inbox, heading level 1"; the web rotor (VO+U) should list a list of
   rows with "1 of 1000" read for a row.
8. On an iPhone: the same page, turn VoiceOver on, drag a finger over the screen: each thing under the
   finger is read at the place it is drawn.
9. *NVDA (Windows)*: open the page in Firefox. Arrow Down in browse mode reads the headings, tabs and the
   fields; Tab goes through the controls in the same order as in Safari; Enter on a field turns on focus
   mode (you hear the sound) and typing works; NVDA+F7 lists headings and links, and a list of controls.
   Turn on High Contrast (Alt+Left Shift+PrtSc): the page should repaint in the system colours.
10. Report anything that was read in a surprising order, twice, not at all, or that you could not reach.
## Device services

The calls that need the device or the user (`ui.pickFile`, `saveFile`, `pickPhoto`, `locate`, `notify`, `keepScreenOn`, ...) have the
same API as on the phones; what a browser can do for each, and what it cannot, is below. The page's part
is the section `services` of `loader.js`, the app's part is each module's `wasi` variant. Every call that
takes time is a job of the page that the app reads a frame at a time, as it reads a picked photo on iOS.

**The tap.** A browser opens a file chooser, a Save dialog, a permission prompt, a share sheet or a pop-up
only from a tap (user activation, which lasts about 5 seconds in Chrome and Firefox). The loader writes a
tap into the app's buffer and wakes the app's loop in the same turn of the browser, so the app's handler
runs a moment later (a few milliseconds) and calls the page from there: that is inside the activation
(Flutter's web file picker and egui work the same way). The loader checks `navigator.userActivation` first:
a call made with no tap (a timer, say) fails at once, `pickFile` answers `""`, and no dialog that never
opens is left waiting. Checked in Chromium (where an activation is real: a call with no tap is refused);
Playwright's Firefox and WebKit report a page as activated without a tap, so the refusal could not be
tried there, and Safari on a real device has not been tried.

| API | In a browser | Limits |
|---|---|---|
| `pickFile(types)` | `<input type=file>` opened from the tap; the file is copied to `/tmp/picked/N-0/name` of the page's file system (kept for the life of the tab: copy it to `ui.dataFolder()` to keep it), `done` gets that path; `types` are extensions (`csv` becomes `.csv`) or MIME types | one file for each call (the loader also takes `multiple`, which no API asks for yet); cancel is the input's `cancel` event (all three current engines) |
| `saveFile(name, bytes)` | Save dialog (`showSaveFilePicker`: Chromium on desktop) and the file is written where the user chose; elsewhere a download (`<a download>`) to the browser's download folder; `done` gets the file's name (a browser tells no folder) | a download cannot be cancelled by the user, so it always answers the name |
| `pickPhoto(maxSize)` | the same chooser for images; the picture is drawn upright at the size and written as a JPEG | `takePhoto` is the camera's, not here; a picture the browser cannot decode (HEIC outside Safari) answers `""` |
| `share(text, subject)` | `navigator.share` (Safari, Chrome on Android and Windows and macOS, Edge); false where there is none (Firefox desktop) | text only: files need a `shareFile` in the API, which the other platforms have not got |
| `locate` | Geolocation, one fix, with its accuracy and age | needs a secure context (https or localhost); ask first with `askPermission("location")`, as on the phones |
| `permission`, `askPermission` | `location`, `camera`, `microphone` from the Permissions API and the browser's prompt (camera and microphone are asked with `getUserMedia`, the stream stopped at once); `notifications` from `Notification.permission`; `photos`, `media`, `contacts` are `granted` (the picker is the permission) | a refusal is `blocked` (a browser does not ask twice; only the site's settings undo it) and `openSettings` is false; where there is no `Notification` (iOS Safari outside an installed web app) `notifications` is `blocked` |
| `notify`, `cancelNotification`, `clearNotifications` | the Notification API, now; a tap on one focuses the page and opens its `link` | no scheduled ones (`after > 0` is not shown: a browser fires those only from a service worker); Chrome on Android makes `new Notification` fail (it needs a service worker), so it shows none; iOS Safari has none outside an installed web app; while the page is closed nothing arrives (no push: `registerForPush` answers `""`) |
| `setBadge` | the Badging API on an installed app (Chromium; Safari for web apps) | nothing elsewhere |
| `keepScreenOn` | Screen Wake Lock; taken again when the page is shown after the browser let it go | all three current engines have it; false where the API is missing; a browser may refuse it (low battery, a hidden page) |
| `battery` | the Battery Status API: Chromium only | Firefox and Safari left it out for fingerprinting: `-1` |
| `network` | online or not; the kind (`wifi`, `cellular`, `ethernet`) where the Network Information API says (Chrome on Android), else `other` | |
| `deviceInfo` | `platform` "web"; `model` the browser and its major version ("Firefox 162"), `system` the OS by name ("macOS", "Android"); `appVersion` and `appBuild` from the project's `[app]` (`app web` writes them to `files.json`) | coarse on purpose: browsers cut the user agent |
| `lockOrientation` | `screen.orientation.lock`, waited for a second | Chrome on Android and an installed app only; false on a desktop |
| `browserSession(url, callback)` | the provider's page in a pop-up (from the tap); it comes back to `callback`, an address **of this site** (`https://app.example/auth/callback`, or `http://localhost` when developing); the page there tells the app's window over a `BroadcastChannel`, closes, and the app gets the whole address with its query: the `oauth` package's `finishLoginAt` takes it as it is | the callback page must be this app's page (any path that serves `index.html`); a custom scheme (`com.example.app:/signed-in`) cannot come back to a browser; `fresh` cannot be had (the pop-up has the browser's cookies); no redirect flow (the app would be gone); a blocked pop-up is `failed` |
| deep links | `?link=helpdesk%3A%2F%2Fnote%2F7` in the address goes to `Navigator.openLink` as the phones' links do, after the `#/screen/arg` address | |
| `haptic`, `openUrl`, `copyText`, `announce` | as before (`navigator.vibrate`, a new tab, the clipboard, a live region) | `vibrate` is Chrome and Firefox on Android |

**Not available, and why.** `canAuthenticate` is false and `authenticate` answers `unavailable`: the question
is "is the person at the device the owner, now", which WebAuthn can only answer by making a passkey for the
site (a prompt the user did not expect, a credential in their password manager, and a secure context), and
nothing proves the answer to anyone but the page itself. `secureStorage` has no keychain (see above).
`registerForPush` and scheduled notifications need a service worker. Motion sensors (`motion`) need a
permission prompt of their own on iOS and are not done. The media picker's grid (`mediaPicker`) lists a
photo library; a browser has none to list, so it stays empty: use `pickPhoto` or `pickFile`. Contacts,
calendar and printing are not here either. `statusBarStyle` and `requestReview` mean nothing in a tab (false).

**Installable.** `app web` writes `manifest.webmanifest` (name, `display: standalone`, orientation, the
colours white) and, from `[app] icon`, `icon-192.png` and `icon-512.png` (made with `sips`, so on macOS; no
icon file elsewhere, and then browsers offer "add to home screen" without a picture). It has no service
worker. A service worker would add: starting offline (it caches `app.wasm`, `loader.js`, the fonts; about 1.3 MB
of cache for a small app and a version number to bump each release, or an app stuck on the old one),
scheduled and push notifications (a push service, keys on the server, the user's consent; iOS only for an
installed app), and Chrome on Android notifications. It costs a second JavaScript file of ours (about 60
lines for caching), a registration, and a way to update it; not done.

## Media

Sound, video, recording and the camera have the same API as on the phones; an app does not change. The page's side
is `media.js`, reached through `web_call` 40, one text verb at a time; the first call waits until the page has
fetched it (8 seconds at most; when it cannot be had the call fails, and the next one tries again), and the app's side
is the `!macos`/`!android` branch of `audio.sur`, `sound.sur`, `recorder.sur`, `livecamera.sur` and `permissions.sur`.
Each player, recorder and camera is a handle; the app reads what it does a few times a second, as on the phones.
(A program that calls media before `ui.run` has started gets "not available": the page is not there yet.)

| | In a browser |
|---|---|
| `audioPlayer` | one `<audio>` element each: a URL (the server must allow CORS only if the app reads the data; playing needs none), an asset, or a file of the app's folders (a Blob URL made from the page's copy of it). Play, pause, seek, rate (pitch kept), volume, loop, queue (the next track when one ends), position, length, buffering, an error with a reason. One audio element is kept and used again for the next track: iOS lets an element that a tap started go on without another tap |
| `playSound`, `stopSound` | an audio element too; one at a time, as elsewhere |
| `nowPlaying` | `MediaSession`: title, artist, position; the lock screen's and the headset's play, pause, previous, next and seek come back as the commands of `nowPlaying` on the other platforms |
| `speak`, `stopSpeaking` | `speechSynthesis` (a language tag sets the voice's language; false where the browser has none) |
| `videoPlayer`, `Video` | a `<video>` that the page puts under the canvas. Where a video shows, ui punches a hole in the canvas (`node.videoBoxes`, as on the phones), so what ui paints over the picture (captions, buttons, rounded corners, the bar it scrolls under) stays over it; the page moves the element to the box at each frame that changes it (scroll, resize, an animation), with `fit` (`object-fit`) and `place` (position, size, turn, mirror), and hides it when its node is gone. `poster` and the controls are ui's. The canvas is not opaque for that reason (`alpha: true`) |
| `audioRecorder`, `startRecording` | a `.wav` is made from the microphone's samples (an `AudioWorklet`, mono 16-bit, at the rate asked for), the same file as on the phones. An `.m4a` is recorded by `MediaRecorder`: **mp4/AAC** where the browser has it (Safari; Chromium 126 or later), else **webm/Opus** (Firefox, older Chromium) or ogg; the file keeps the name the app gave, `Recording.mime` says what is in it (`audio/mp4`, `audio/webm`, `audio/ogg`, `audio/wav`), so an upload should send that and not trust the extension. The file is written into the app's file system (kept in IndexedDB when under the home folder) when the recorder stops. `level` comes from an `AnalyserNode`; pause and resume work; `cancel` leaves no file |
| `camera`, `CameraPreview` | `getUserMedia` into a `<video>` under the canvas (same hole), front (mirrored in the preview, not in the photo) or back (`facingMode: ideal`); the preview's size is what the stream gives (1280x720 asked) |
| `takePhoto` of a camera | a frame of the stream drawn on a canvas and stored as a JPEG (quality 0.92, at the stream's size, upright: browsers give upright frames; no EXIF) in the path asked for |
| a clip (`startRecording`, `stopRecording` of a camera) | `MediaRecorder` of the stream, with the microphone's sound when asked and allowed: mp4 where the browser can, else webm; `Recording.mime` says |
| flash | the torch where the track has one (Android Chrome); `hasFlash` says |
| `permission`, `askPermission` | `camera` and `microphone`: `ask` before, then `getUserMedia` asks and the stream is let go at once; `granted`; **`denied`** when the user refused just now (it may be asked again; the browser may or may not show its dialog again); **`blocked`** when the browser already remembers a "no" (`navigator.permissions`), where only the browser's own site settings help (`openSettings` is false). Without a permission `start` fails with "no permission to use the camera" and the state `failed` |

**Not available** (they answer as elsewhere on a system without them): `readVideo`/`still` (reading frames from a video file), the
photo library (`gallery`, `mediaPicker`, `pickPhoto`, `ui.takePhoto` of the system's camera app: the file-picker part), HLS in browsers that
do not play it (Chromium, Firefox), the hardware's flash for photos, playing on while the tab is in the background on a phone (the browser's rule),
`nowPlaying` where the browser has no `MediaSession`, and the microphone and camera on a page that is not `https` or `localhost` (`navigator.mediaDevices` does not exist: the call fails with
a message that says so).

**What a browser decides.**
- **A sound needs a tap.** Chromium, Firefox and Safari do not play sound before the user has touched the page. ui asks to play, the browser may refuse, and the next tap, key or click
  starts what was asked for (the page keeps what the app wants playing and tries again then); the `AudioContext` is resumed there too. An app should start its first sound from a tap. Safari on iOS needs the `play()` of
  an element to come from a tap, once for the element: the kept audio element makes that once for all tracks of a queue.
- **One element for each video**; on iOS a video plays inline (`playsinline`), not full screen.
- **Codecs.** A browser plays what it plays: MP3, AAC, WAV and Opus in all three; mp4/H.264 in Safari, Chrome and (by the system's codecs) Firefox, but not in Playwright's Chromium and Firefox; WebM (VP8/VP9) in Chromium and Firefox and in current Safari. Give a `video` the format the browsers of your users share.
- **Recording codecs:** see the table (mp4 or webm). The `.wav` path does not depend on the browser.
- **The microphone and camera are asked for by the browser**, always with its own dialog, and on iOS Safari again at each page load unless the user says "always".

**What was checked** (`tools/web/media-check.mjs`, on `examples/web-media-check.sur`; every browser of the check is started silent: Chromium with `--mute-audio`, Firefox with `media.volume_scale` 0, and
in all three the elements are muted by the check page before they play, and `speechSynthesis` is a stub; the clip and the tone are the files of `tools/web/media`, a 3 s VP8/Opus clip and a 3 s WAV, made with ffmpeg):

| | Chromium | Firefox | WebKit (Playwright's) |
|---|---|---|---|
| sound: load, play after a tap, pause, seek, rate, volume, end, queue, a missing track, `playSound`, now playing, lock-screen commands | yes | yes | yes |
| speech: the utterance reaches `speechSynthesis` | yes (stub) | yes (stub) | yes (stub) |
| video under the canvas: the hole at the element's box, pixels inside it, scroll, resize, pause, close | yes | yes | yes |
| microphone and camera with a fake device, a granted permission | yes | yes | no: Playwright's WebKit has no fake device; asking is answered "denied" by the browser itself, and that is what is checked |
| recording `.wav` and `.m4a`, levels, pause, cancel | yes | yes | not run |
| camera preview with moving pixels, a JPEG photo that decodes, a clip, front camera, stop | yes | yes | not run |
| a refused permission is `denied` | stubbed `NotAllowedError` (headless Chromium answers `NotSupportedError` when there is no dialog) | not run (it would open a dialog) | the browser's own refusal |

Not tried: a phone's browser, a real microphone and camera, real speakers (the checks are silent on purpose), Safari itself (WebKit in Playwright is not Safari: the autoplay rules and the audio session of iOS are untried), MediaSession's buttons on a real lock screen (the handlers are called by the check).

## What does not work yet

See the table in `docs/multiplatform/work-packages.md` (WP-20): scheduled notifications and push, the photo library, and fonts for emoji, Chinese, Japanese and Korean (too big to
fetch for everyone: `files.json` may name them).

Roboto lacks these characters that ui's own code and examples draw as text: `⌘` (U+2318, the key cap in
`src/components/showcase.sur`) and `☐ ☑ ✕` (U+2610, U+2611, U+2715, `examples/todo.sur`); the rest of the
widgets draw their own icons. The month and day names of `formats.sur` need Arabic, Chinese, Japanese
and Korean letters, the sample in `lib.sur` Japanese ones.

## Other packages' HTTP

The `anthropic` and `openai` clients write HTTP/1.1 text to a socket of their own. In a browser their
`Wire` has a third kind, `browser` (`src/browser.sur`), which reads the request text, makes it with the
page's `fetch` and hands the answer back as HTTP/1.1 text, chunked, as it arrives: a streamed chat answer
comes piece by piece (checked: `openai`'s `chatStream` against a fake endpoint, with the screen moving
meanwhile). A client in another package that has its own wire can do the same.

## The check

`sh tools/web/check.sh` builds `examples/web-check.sur` (and the storage and network scenes), drives them in Chromium, Firefox and WebKit
with Playwright (a test tool, installed in `tools/web/.rig`; never part of an app) and compares
the canvas with the same tree painted natively (`suraes run examples/web-check.sur -- reference ...`):
the pixels are the same.
