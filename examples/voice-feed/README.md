# voice-feed

A social feed of voice notes for iOS, Android and the Mac, with the server it talks to. Both are
Suraes, from the database to the pixels.

- Sign in through the system's browser: the demo's people, or Google (or any OpenID provider)
  when the server has a client id. The app never sees a password or the provider's secret.
- A feed that comes in pages. The newest page is kept on the device, so it is there without a
  connection.
- Posts with a voice note, photos and videos: recorded in the app, taken with its camera, or
  chosen in a gallery of its own.
- Comments that arrive while you look, over a WebSocket.
- Crash reports, sent to the same server at the next start.

## Run it

```sh
cd examples/voice-feed/server
suraes run                      # http://127.0.0.1:8090, with four people and some posts

cd ../app                       # in another terminal
suraes run                      # the Mac
app ios run                     # the iOS simulator
app android run                 # the Android emulator
```

`app` is the ui package's [tool for phones](../../ui). A phone does not see your computer as
`127.0.0.1`: write an address it can reach in `app/assets/server.txt`.

```sh
sh smoke.sh                     # starts a server of its own and walks through the API
(cd e2e && suraes test)         # the whole app against the real server, without a window
```

Needs **Suraes 0.7** or newer. Until 0.7 is released, build the compiler from its main branch and
set `SURAES_ALLOW_NEWER=1`: `web` is not marked as checked with 0.7 yet.

## In a browser

```sh
cd server && VOICE_WEB=http://localhost:8080/ suraes run   # the page that may sign in and call the server
cd ../app && app web run                                   # http://localhost:8080 (needs a Suraes from
                                                           # main-1d8651f0c48c on, for SQLite)
```

`VOICE_WEB` lists the addresses of the app in a browser, separated by commas: the sign-in code goes to
exactly these and to the phone's app, and their origins may call the server. For a page that is not on
`localhost`, write its address in `app/assets/server.txt` too (`page = https://feed.example.com/`), beside
`server`.

Checked on 24 December 2026 in Playwright's Chromium, Firefox and WebKit: signing in as one of the demo's
people, the feed, and signing in again after a reload; and in Chrome on an Android phone: signing in, the
feed, a voice note, likes, writing a comment and one that arrives live, publishing text, recording a voice
note, and taking a photo and a clip with sound. Not tried in a browser: Google's own sign-in page, and
publishing a recording, a photo or a clip. What differs from a phone:

- A page has no safe place for a secret, so a reload asks to sign in again.
- The gallery grid is empty: a browser has no photo library to list.
- A browser can set no header on a WebSocket, so on every platform the session goes with the subprotocols the
  live line offers (`liveOffer` in `core/contract`), not into the address, which servers write to their logs.

## How it is built

Each folder is a package, so a layer can only reach what its `suraes.toml` names, and the
compiler refuses the rest.

```
app/              the composition root: graph.sur makes everything once and hands it down
feature/          the screens: a folder for each, with contract, reducer, store and view
domain/           what the app is about: its types and rules, and what the screens may ask for (protocols)
data/             the repositories that answer them: the API first, SQLite for when it does not
core/contract/    what the app and the server say to each other, written once
core/network/     where the server is, and what its errors mean to a screen (over [api](../../api))
core/platform/    one player for many clips, files fetched when first seen
core/design/      the looks the screens share
server/           the API, the sign-in, the live comments
e2e/              one person's way through all of it
```

This is the structure that Suraes recommends for an app, in full: [ui's guide to state](../../ui/STATE.md). Whatever
happens is an *intent*; `reduce(state, intent)` gives the next state and a list of *effects*; the effects run off
the UI thread and send what comes of them back as intents. `reduce` touches nothing, so
[its tests](feature/tests/feed_test.sur) are plain values in and out.

A post is on the feed and on its own page. When it changes, the repository writes that down, and both screens
follow (`store.follow`): a new post, a comment, also one that comes over the live line. A like shows before the
server has answered, on both, and [is taken back](feature/tests/likes_test.sur) when it says no.

Three things worth copying:

- **`nav.onClose`** ends what a screen started: its request, its live line, its recording.
  Closing the `Store` (`ui.store`) also lets go of its effects and ends what it follows; otherwise a screen that
  hears of changes would never be freed.
- **The contract is a package.** A field that changes on the server does not compile in the app.
- **The end-to-end test fails on a leak**, as every suraes test does. It found the one above.

## A server of your own

HTTPS is the job of a proxy in front (Caddy, nginx, a load balancer). In `app/assets/server.txt`:

```
server = https://feed.example.com
```

For a proxy on your desk with a certificate of its own, put its root in `app/assets/root.pem`;
the app trusts it besides the system's. A browser does not, so give the sign-in page another
address with `pages = http://…`.

| Variable | What it is | Default |
|---|---|---|
| `VOICE_ADDR` | where to listen | `127.0.0.1:8090` |
| `VOICE_DATA` | the folder for the database and the files | `data` |
| `VOICE_PUBLIC_URL` | the address the browser sees | `http://` + `VOICE_ADDR` |
| `VOICE_CLIENT_ID`, `VOICE_CLIENT_SECRET` | a client of Google's; without them, the demo's people | |
| `VOICE_WEB` | the addresses of the app in a browser | |
| `VOICE_ISSUER` | another OpenID provider | Google |

The redirect address to register with the provider is `VOICE_PUBLIC_URL` + `/auth/callback`.
The demo lets anyone be anyone: do not put it on the internet without a client id.

## What was checked

On 23 December 2026, by looking at the screens:

| | |
|---|---|
| Android 16 and 14 emulators | sign-in in the browser, the feed, voice, video, a live comment |
| Android 16 emulator only | recording, the gallery, a camera clip, publishing, starting without a connection |
| Android 14 emulator, iOS 26 simulator | HTTPS and `wss://` through a TLS proxy with its own root |
| iOS 26 simulator, driven by a script | the feed, voice, video, the kept session, starting without a connection |
| no window (`e2e`, in CI) | the whole way, with a recorder and a browser that pretend |

Not checked: a real phone, a real Google account, and on iOS the browser page, recording, the
gallery and the camera inside this app. On the Mac no window was opened. An open post with its
live line uses about 1.4 % of one core on the Android emulator while nothing happens, because the
app keeps looking for news; the feed uses none.
