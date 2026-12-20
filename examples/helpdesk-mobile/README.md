# helpdesk-mobile

The agent's inbox of [helpdesk](../helpdesk) as a phone app for iOS and Android, written in
suraes with the [ui](../../ui) package: sign in, see the conversations, read one, answer,
resolve. The same code also runs in a macOS window.

- **Screens:** sign in, the inbox (open, waiting, resolved, all), one conversation. A
  navigator moves between them; back is the arrow, the iOS edge swipe or the Android back
  button.
- **Network without freezing:** every call to the server runs with `ui.background`. The
  request happens on a task of its own; its answer is set into signals on the UI thread,
  and the screen is drawn again.
- **Forms:** a password field (`keyboard="password"`: dots, no suggestions, nothing to copy),
  e-mail and URL keyboards, return keys that submit, and a reply box that grows to five
  lines as you write (`maxLines=5`; return starts a new line there).
- **Kept between runs:** the server, the e-mail and the session go in `ui.storage()`, so the
  next start opens the inbox; **Sign out** forgets the session.
- **The API client** (`src/api.sur`) is plain `std.http` and `std.json`, with the server's
  `{"error": …}` turned into a sentence for the person.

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
src/main.sur       the app: the first screen in a navigator
src/screens.sur    sign in, inbox, conversation
src/api.sur        the helpdesk's HTTP API
tests/api_test.sur reading the server's answers
```

## Limits

- Plain `http://` is for a server on your own computer. For a real deployment, use the
  helpdesk's HTTPS address.
- The session token is kept in the app's storage as plain text. The app's data folder is
  private to the app, but it is not the iOS Keychain or the Android Keystore.
- No live updates: the inbox refreshes when you return to it or press **Refresh**. The
  helpdesk's WebSocket feed would need a websocket client running in `ui.background`.
