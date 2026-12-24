# ui on the web

An app made with `ui` runs in a browser tab: a `wasm32-wasi` module and a page of ours.

    app web              build/app/web: index.html, loader.js, app.wasm, files.json, fonts/, assets/
    app web run          the same, then serves it on http://localhost:8080 (--port N)

(`app` is `tools/app`; see its README.) Any static server does for the folder, and it works
from a copy on a disk behind one.

## What is in the page

`loader.js` is the one file that is not suraes, the same for every app: it starts the module,
gives it a file system in memory (filled from `files.json`) and a few functions to draw and hear
(`env.web_*`), and passes the browser's events on. It has no logic of its own and no framework, no
build step, and nothing is fetched from another site. `index.html` has the canvas, a hidden text field and an
element for screen readers.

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
| Fonts | `fonts/` of the page, fetched before the app starts and kept where the runtime looks for a Linux machine's (`files.json`) |
| Assets | `assets/` of the project, fetched when the app first opens a file |
| Address | `#/screen/argument` of the navigator's top screen, as a history entry for each screen pushed; back and forward move the navigator; a link opens its screen |
| Screen readers | a tree of elements made from `Ui.accessibility()`, a moment after the screen settles; activating one presses the control; `ui.announce` is a live region |
| Appearance | `prefers-color-scheme` and `prefers-reduced-motion`; the page being hidden or unfocused is the app's lifecycle |

## Storage that lasts

What an app writes under its home folder (`/home` in the page's file system: `ui.storage`,
`ui.dataFolder()`, `ui.cacheFolder()`) is kept in the browser's IndexedDB and is there after a reload
and after the tab is closed.

- **How.** One database for each app, named from its id (`"app"` in `files.json`, which `app web`
  writes from the project's id) and the folder of the page, so two apps on one origin do not see each
  other's files, and neither does another origin. Files are stored in pieces of 64 KiB, so a database
  file of megabytes is not written again whole for one page that changed. Everything is read before the
  app starts (it reads files without waiting); writes go out 300 ms after they happen, when the page is
  hidden or closed, and at once when the app calls `fsync` (`ui.storage` does, and the call waits for
  the database and says if it failed). A write never waits for the database, so frames keep coming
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
- **The sqlite package**: not tried on wasm (it links the C library of SQLite; a wasm build of it is a
  separate piece of work). A database file written through the same calls would be stored like any
  file, in pieces.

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
  are dropped. **Cookies** are not sent unless `Client(credentials=true)`, and then the server must
  allow credentials. **Redirects** are followed by the browser. **Certificates** are the browser's.
- An **https** page cannot fetch `http://` URLs (mixed content), except `http://localhost`.
- **Cancelling** a `Call` is looked at while the app waits (it stops the wait); a request cannot be
  cancelled from another task, since there is none.

Frames while a request waits: `ui.background { ... }` does not run its work inside the frame that asked
(a task runs when it is made in WebAssembly). The page's loop runs it between frames and, while the work
waits for the network, keeps painting and answering events (an animation keeps moving; checked). What the
work does not wait for is another job: one job runs at a time, the next after it. The work still
must not touch signals, as on any platform.

## What does not work yet

**WebSocket** (the `websocket` package) does not work yet: it frames RFC 6455 over `std.net` sockets, which
a browser has not. The page's own `WebSocket` can carry it with a contract of the same shape as the
network's (`ws_open(url, protocols) -> handle`, `ws_state`, `ws_send(kind, bytes)`, `ws_recv(into) -> n`
or -2 for none yet, `ws_wait`, `ws_close(code, reason)`), and `WebSocket` would hold a handle in place of
a `net.Conn` (its `conn` field is not optional today) and send and receive whole messages through it;
`Live` (reconnecting) needs a task that waits for the connection, which a browser build cannot run
beside the loop (see the frames paragraph above). That is a change to the package, not to ui.

See the table in `docs/multiplatform/work-packages.md` (WP-20): camera, audio and
video, notifications, file pickers, and fonts for emoji, Chinese, Japanese and Korean (too big to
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
