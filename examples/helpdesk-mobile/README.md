# helpdesk-mobile

The agent's inbox of [helpdesk](../helpdesk) as a phone app for iOS and Android, written in
Suraes with the [ui](../../ui) package: sign in, see the conversations, read one, answer,
resolve. The same code also runs in a macOS window.

- **Screens:** sign in, the inbox (open, waiting, resolved, all), one conversation. A
  navigator moves between them; back is the arrow, the iOS edge swipe or the Android back
  button.
- **Network without freezing:** every call to the server runs with `ui.work`, on a task of its own. Its
  answer comes back to the screen's store as an intent, on the UI thread.
- **Forms:** a password field (`keyboard="password"`: dots, no suggestions, nothing to copy),
  e-mail and URL keyboards, return keys that submit, and a reply box that grows to five
  lines as you write (`maxLines=5`; return starts a new line there).
- **Kept between runs:** the server and the e-mail go in `ui.storage()`, and the session token
  in `ui.secureStorage()` (the iOS Keychain, the Android Keystore), so the next start opens the
  inbox; **Sign out** forgets the session.
- **Three languages:** English, Indonesian and Arabic, in the system's language
  (`assets/texts/<language>.txt`, read with `ui.t` and `ui.tn`, plurals included); another
  language falls back to English. In Arabic the screens are laid out from the right and the
  inbox's chevrons point left. `suraes app` refuses to package the app when a language lacks a
  text that English has.
- **The API client** is [helpdesk-api](../helpdesk-api): the same types the server answers
  with, so a change to the API that the app does not follow is a compile error. The server's
  `{"error": …}` comes back as a sentence for the person. `src/helpdesk.sur` holds the
  two-step work (answer, then read again).

## Run it

Start the helpdesk first (see its README), then:

```sh
suraes app ios run          # the iOS simulator
suraes app android run      # an Android device or emulator
suraes run                  # a macOS window
suraes app android dev      # hot reload: save a file, the app on the emulator updates
```

Sign in as `ana@shop.test` with password `secret123`. The server field starts at
`http://127.0.0.1:8080` (the Android emulator sees your computer as `10.0.2.2`, so it starts
there). Send a message from the shop page with the widget, then press **Refresh**.

Android needs the network permission, which `suraes.toml` asks for:

```toml
[app.android]
permissions = ["INTERNET"]
```

## Layout

```
src/
  main.sur           the window
  app.sur            what is made once, and the screens by their names
  helpdesk.sur       the one source of conversations; it says which of them it changed
  keeper.sur         what stays on the device
  signin.sur         signing in: one `Form` of [form](../../form) in a signal
  inbox/             contract · reducer · store · view
  conversation/      contract · reducer · store · view
  parts.sur          what the screens share
assets/texts/        the words of the screens in English, Indonesian and Arabic
tests/               the reducers with plain values, the helpdesk against a pretend server, the whole
                     app without a window, and the languages
```

It follows [ui's guide to state](../../ui/STATE.md): each screen is `Intent` → `reduce` → `State`, and a
conversation that is answered or resolved is changed by `helpdesk.sur` alone, which the inbox follows
(`store.follow`). An app of this size is one package; [voice-feed](../voice-feed) has a package for each layer.

## Limits

- The Arabic texts have not been read by a native reader yet, and no phone has shown the app
  in Indonesian or Arabic: only headless tests have.
- Plain `http://` is for a server on your own computer. For a real deployment, use the
  helpdesk's HTTPS address.
- No live updates: the inbox loads again after an answer from this app, or when you press **Refresh**. The
  helpdesk's WebSocket feed would need a websocket client running in `ui.background`.
