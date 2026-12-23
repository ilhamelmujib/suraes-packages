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

## What does not work yet

See the table in `docs/multiplatform/work-packages.md` (WP-20): network calls (`std.net` has no
sockets in a browser; a `fetch` bridge is not written), camera, audio and video, notifications,
file pickers, secure storage beyond the page's memory, a persistent `ui.storage`
(it lives in the page's memory), and fonts for emoji, Chinese, Japanese and Korean (too big to
fetch for everyone: `files.json` may name them).

Roboto lacks these characters that ui's own code and examples draw as text: `⌘` (U+2318, the key cap in
`src/components/showcase.sur`) and `☐ ☑ ✕` (U+2610, U+2611, U+2715, `examples/todo.sur`); the rest of the
widgets draw their own icons. The month and day names of `formats.sur` need Arabic, Chinese, Japanese
and Korean letters, the sample in `lib.sur` Japanese ones.

## The check

`sh tools/web/check.sh` builds `examples/web-check.sur`, drives it in Chromium, Firefox and WebKit
with Playwright (a test tool, installed in `tools/web/.rig`; never part of an app) and compares
the canvas with the same tree painted natively (`suraes run examples/web-check.sur -- reference ...`):
the pixels are the same.
