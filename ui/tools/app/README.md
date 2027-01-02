# app: build and run a Suraes UI app

One command that turns a Suraes UI project (a project that depends on the `ui` package and
has a `fun main()` that calls `ui.run`) into an iOS `.app`, an Android APK, a macOS `.app` or a desktop run. It is written
in Suraes and calls the platform's command-line tools (`xcrun`, `codesign`, `aapt2`,
`zipalign`, `apksigner`, `adb`). It is meant to become a `suraes app` subcommand.

## Build the tool once

    cd tools/app
    suraes build            # -> build/app

Then run it from your app's folder (or pass `--project DIR`):

    /path/to/ui/tools/app/build/app ios --sim

Set `SURAES=/path/to/suraes` if the compiler is not `suraes` on `PATH`.

## Commands

    app ios [--sim | --device] [--release]      build <Name>.app
    app ios run [--sim-name suraes-app] [--detach]   build, boot a simulator, install, launch, stream output
    app android [--release] [--abi arm64-v8a,x86_64] [--aab]   build the APK (and an AAB)
    app android run [--emulator suraes-NAME] [--port 5590] [--serial ID] [--detach]
    app macos [run] [--release] [--dmg] [--identity NAME] [--keychain-profile PROFILE]   build <Name>.app
                             (--dmg adds <Name>.dmg; --keychain-profile notarizes and staples)
    app linux [--release] [--arch aarch64,x86_64]   build/app/linux/<Name>-<arch>/ and .tar.gz: the program, assets/, <Name>.desktop, the icon
    app web [run] [--port N]                    the browser build in build/app/web; run serves it on http://localhost:8080
    app web dev [--port N]                      the same, and the page loads again at each save, with what the app held
    app run | app build                         the normal desktop `suraes run` / `suraes build`
    app ios dev [--sim-name suraes-app]         hot reload on the simulator
    app ios dev --device [--serial UDID]        an iPhone: each save builds, installs and starts the app again
    app android dev [--emulator suraes-NAME] [--port 5590] [--serial ID]   hot reload on Android
    app ios debug [--device] | app android debug | app web debug   for a debugger, which starts them (see "Debugger")
    app dev                                     hot reload in a desktop window
    app devices [--json]                        where the app can run from here
    app doctor [--sizes] [--json]               what is missing on this computer, and what can be deleted
    app doctor --get ID [--accept LICENCE]      gets it (`android`, `emulator`: all that those need)
    app symbolicate REPORT.json                 a crash report (`ui.onCrash`) with the names of its functions
    app mcp [--size 390x844]                    an MCP server (stdio) for a coding agent
    app preview [--size 390x844] [--only WHAT]  the app with no window, for another program to show (macOS), or components of it

Output goes to `<project>/build/app/{ios-sim,ios-device,android,macos,linux,web}`.

`build/app/symbols` holds the names of each program's functions, which `app symbolicate` needs:
one file for each release build (keep them as long as people have that version; they are not in the
app), and one for the last debug build of each kind.

The project's `assets/` folder goes into every bundle: into the iOS `.app`, into the macOS
`Contents/Resources` (what `ui.asset` and `useFont` read there) and into the APK's and the
AAB's `assets/`. Hidden files and folders (a name
starting with a dot) are left out; a symbolic link, and on iOS a name the packager uses itself
at the top (`Info.plist`, the program, `Assets.car`, ...), stop the build with a message.

* **Web** (`app web`): `suraes build --target wasm32-wasi`, then the ui package's page
  (`web/index.html` and `web/loader.js`, read from the package this tool was built in, or from
  `SURAES_UI_DIR`), its fonts (`fonts/*.ttf`, put where the runtime looks for a system's fonts by
  `files.json`) and the project's `assets/` (fetched when the app first opens a file). Any static
  server serves the folder; `app web run` has one (GET only, on `localhost`). See
  [`web/README.md`](../../web/README.md).
* **iOS simulator**: `suraes build --target aarch64-ios-sim`, an `Info.plist` made from the
  config, ad-hoc `codesign`. `run` uses only simulators named `suraes-*`
  (`suraes-app` is created when missing) and streams the app's console unless `--detach`.
* **An agent drives the app** (`mcp`): builds a host with no window (the ui package and the
  runtime) and the app's code as a library, then serves the Model Context Protocol on stdin and
  stdout. Tools: `screen` (each item's role, label, value and frame), `tap` (a label or a
  point), `type` (into the focused field, or the one a label or caption names; `submit`),
  `scroll`, `back`, `screenshot` (PNG), `wait`, `resize` and `reload` (builds the code again
  with `app mcp-lib` and loads it; the compiler's errors come back when it does not build).
  Everything the app or a build prints goes to stderr. Register it with your agent, for
  example `claude mcp add my-app -- /path/to/app mcp --project /path/to/project`.
* **Another program shows the app** (`preview`): the host has no window, as for an agent, but it sends each
  picture to stdout (`frame WIDTH HEIGHT TOP ROWS` and the rows that changed, as RGBA) and takes touches, keys and the size of the
  screen from stdin, a line each; `ui/src/preview.sur` has the list. The code is built again at each save. Lines of
  stderr that begin with `preview: ` tell how that goes: `starting` (the host is built, about 10 seconds; it is
  kept in `build/app/preview` until the compiler or the `ui` package changes), `building`, `ready MS` and `broken "WHY"`. It ends when stdin does.
* **One component by itself** (`preview` again): a function under `@preview` gives a component with the data that it needs.

  ```suraes
  @preview("Empty list")
  fun emptyList() -> Component = notesList([])

  @preview("Many notes", width: 300)
  fun manyNotes() -> Node = notesList(sample(200))
  ```

  It takes no parameters and gives a `Component`, a `Node`, or a list of either; `width` and `height` are the room it gets,
  in points. After each build a line of stdout, `previews JSON`, tells which there are (`title`, `key`, `place`). `show KEY` on
  stdin, or `--only KEY`, shows one; `show FILE` those of a file, `show *` all of them, and `show` the app. One that panics is passed
  over, and its place tells what it said and where; the others stay. What is built from is a copy of the code in `build/app/preview/tree` (each line at its place).
  With `run` or `dev` on a phone, a simulator, an emulator, in the browser or on a Mac, `--only KEY` puts that in place of the app: for the
  feel of one component under a real finger (`app ios dev --only src/list.sur:emptyList`). A panic ends it there, as it would the app.
  These functions are in no other build of the app.
* **Hot reload** (`dev`): builds a dev host once, the ui package with the whole runtime
  (bundle id `<id>.dev`, so it sits beside the app), and the app's own code on its own
  (`suraes build --lib`) into a library the host loads. It then watches `src/`: each save
  builds the code again (a reload took 1.8 s median for the todo example, 23 December 2026,
  measured through `app mcp`, which has the same compile step; see
  [docs/multiplatform/benchmarks.md](../../../docs/multiplatform/benchmarks.md)) and the
  running app takes it. A save that does not compile prints the errors and leaves the app as it was. The app's
  state starts again from what its code sets up (as Flutter's hot restart, without starting
  the app again). On Android the host is a debug APK (`<id>.dev`) whose library holds the
  runtime; each build of the app's code is an `.so` linked against it with the NDK's clang
  and copied into the app's files with `adb exec-in run-as` (so only a debuggable app). The
  iOS simulator, Android and the macOS desktop; not on an iPhone, which runs only signed code.
* **Linux** (`app linux [--release] [--arch aarch64,x86_64]`): for each processor a folder
  `<Name>-<arch>/` with the program (built with `--target <arch>-linux`, which needs a Linux `cc`
  to link: a Linux machine, or a container, see `ui/tools/linux`), the project's `assets/` beside it
  (`ui/src/assets.sur` looks there first), `<Name>.desktop` (Name, Exec, Icon, `StartupWMClass` =
  the id the window carries) and the icon as `<Name>.png`; and the same folder as `<Name>-<arch>.tar.gz`.
  The window is Wayland (`ui/src/linux.sur`). AppImage, Flatpak, .deb and .rpm are not made.
* **macOS** (`app macos [--release]`): a universal `.app` — `aarch64-macos` and `x86_64-macos`
  joined with `lipo` — with `Contents/Info.plist` (AppKit: `NSPrincipalClass` NSApplication,
  the same usage keys as iOS, `LSMinimumSystemVersion` 11.0), the icon packed into
  `<Name>.icns` with `iconutil`, and `assets/` in `Contents/Resources`, which is where
  `ui/src/assets.sur` reads them once the program is inside a bundle (`assets.path` becomes
  `<bundle>/Contents/Resources/...</bundle>`, not `./assets`; a bare desktop build still reads
  `./assets`). `--release` strips the executable. Signing: `--identity`, or
  `SURAES_MACOS_IDENTITY`, else the first Developer ID Application certificate in the
  keychain; with a Developer ID `--release` adds the hardened runtime (`--options runtime`) and
  a secure timestamp. With no such certificate it signs ad hoc and says so: the app runs on
  this Mac, `spctl --assess` rejects it and another Mac refuses it. `--dmg` writes
  `<Name>.dmg` (the app and a link to `/Applications`; `hdiutil create`, falling back to
  `makehybrid` + `convert` where mounting is not allowed) and checks it with `hdiutil verify`.
  `--keychain-profile PROFILE` notarizes with `notarytool` and staples (`stapler`) the app and
  the disk image; the password is in the Keychain profile, made by the author with `xcrun
  notarytool store-credentials`, never in `suraes.toml` or on the command line. **Not tested**
  with a Developer ID: the build here had none (ad hoc, `spctl` rejected as expected), and
  notarization, stapling and opening on a Mac that never had Suraes need an Apple account.
  Measured 22 December 2026: universal binary (`x86_64 arm64`), `plutil -lint` OK, the app
  launched with `/` as its folder read its assets from `Contents/Resources` (the probe file
  named the bundle path), and `hdiutil verify` accepted the 4.1 MB `UDZO` disk image.
* **iOS device** (`--device`): `aarch64-ios`, signed with an identity from
  `security find-identity -v -p codesigning` (or `app.ios.identity` / `SURAES_IOS_IDENTITY`) and
  the provisioning profile in `app.ios.profile` (or `SURAES_IOS_PROFILE`). It checks the
  profile matches the bundle id and fails with a clear message when there is no identity or
  profile. `app ios run --device` installs it with `devicectl` and starts it; `app ios dev --device` does so at each
  save, from the app's beginning, as iOS loads no unsigned code. **Not tested on a real device** (it needs an Apple account).
* **Android**: one `libsuraesui.so` per ABI (`suraes build --lib --target ...-android`),
  stripped with the NDK's `llvm-strip`; a generated manifest (NativeActivity,
  `hasCode=false`); `aapt2 link`; the libraries added uncompressed; `zipalign -P 16`;
  `apksigner`. The manifest sets `android:enableOnBackInvokedCallback="false"`: with target SDK
  36, Android 16 otherwise takes the back key before the app sees it and leaves the screen. Debug builds make `build/app/debug.keystore` themselves (password `android`) and are
  debuggable; sound and video may also come from an `http://` address in them, as from a server on
  your own computer (a release build plays only `https://`). Release builds read the keystore path and alias from the config and the
  passwords from the environment (`SURAES_KEYSTORE_PASS`, and `SURAES_KEY_PASS` when the
  key has its own; the variable names can be changed in the config). Passwords are never stored.
* **`--aab`**: needs `bundletool` (on `PATH`, or `BUNDLETOOL=/path/to/bundletool.jar`). When it is not
  installed the command fails and says how to get it. The bundle carries the symbols for the Play
  Console and asks for 16 KB pages. `sh ui/tools/aab-check.sh` builds one with a throwaway key and
  checks it with bundletool (checked 23 December 2026, version 1.18.3; the APKs made from it ran on
  an Android 16 emulator). Never sent to Google Play.
* **To the stores**: [release-guide.md](../../../docs/multiplatform/release-guide.md) goes from no
  account to TestFlight and Play's testing. `app ios archive` signs with the Apple Distribution
  certificate and needs an App Store profile and `uses-encryption`; `app ios upload` sends the
  `.ipa` with an App Store Connect API key. Never sent to Apple.
* **Android `run`**: uses a plugged-in device, or an emulator whose AVD is named `suraes-*`.
  With `--emulator suraes-NAME` it starts that AVD on `--port` (default 5590, with
  `-gpu swiftshader_indirect -read-only`) when it is not running. It never uses other AVDs. On a signature mismatch
  from an older debug install it uninstalls the old copy and installs again. It then
  launches the activity and streams `logcat --pid=<app>` (`--detach` to stop after launch).

## Debugger

`suraes dap` (the Debug Adapter Protocol) debugs an app on the iOS simulator, an iPhone, an Android emulator, an Android phone or in a browser:
its `launch` takes a command as `runner`, such as `["suraes", "app", "android", "debug", "--project", "/path/to/app"]`,
with `--sim-name`, `--device`, `--emulator`, `--port` or `--serial` as for `dev`. The app is built apart, in `build/app/debug-…`, with
places to stop at. On Android the build also has the permission `INTERNET`, and reaches the debugger over the USB or
network connection of `adb`; what was set on the phone for it is taken back at the end. An iPhone has to
be on a cable: the app waits at an address of the phone itself, and `app ios debug --device` joins that to the debugger
through macOS' `usbmuxd`, so that no value goes over the network. iOS ends an app that does not show its first screen within
about 20 seconds: do not stand still for long in what runs before that, or try that part on the simulator.

`app web debug` serves a build with places to stop at on `localhost` (`dev: at URL` says where) and joins the page that is
opened there first to the debugger. While the program stands still the page says so and goes on living: only the app
waits. To close or load the page again ends the debugging.

## Configuration: the `[app]` table of `suraes.toml`

The compiler ignores tables it does not know, so the settings live next to `[package]`.
Everything is optional; defaults come from `[package]`.

    [package]
    name = "todo"
    version = "0.1.0"

    [app]
    name = "Todo"                 # shown under the icon (default: package name in Title Case)
    file-name = "Todo"            # .app / executable / APK name (default: name without spaces)
    id = "com.example.todo"       # bundle id and Android package (default: dev.suraes.<package>)
    version = "0.1.0"             # default: [package] version
    build = 1                     # CFBundleVersion and Android versionCode
    orientation = "portrait"      # portrait, landscape or any
    icon = "icon.png"             # optional PNG, 1024x1024 recommended (uses `sips` on macOS); an icon named light.png may have
                                  # dark.png, tinted.png (iPhones), front.png, back.png, one.png (Android's layers) and mac.png beside it
    uses-encryption = false       # for `app ios archive`: does the app use encryption that is
                                  # not exempt? Becomes ITSAppUsesNonExemptEncryption

    [app.privacy]                 # what the app collects, for the iOS privacy manifest
    types = ["NSPrivacyCollectedDataTypeEmailAddress"]
    linked = ["NSPrivacyCollectedDataTypeEmailAddress"]   # those kept with who the person is

    [app.ios]
    min-os = "15.0"
    ipad = false
    identity = ""                 # name or hash prefix; default: the first one in the keychain
    profile = ""                  # .mobileprovision, for --device
    push = false                  # true: push notifications (the profile must allow them)

    [app.android]
    min-sdk = 28
    target-sdk = 36                # what Google Play asks of new apps since August 2026
    abis = ["arm64-v8a"]          # or "x86_64" for an emulator on an Intel Mac
    permissions = ["INTERNET"]    # what the app asks for: INTERNET to use the network
    keystore = "release.jks"      # release builds
    key-alias = "upload"
    store-pass-env = "SURAES_KEYSTORE_PASS"
    key-pass-env = "SURAES_KEY_PASS"

    [app.permissions]             # what ui.askPermission asks for, with the reason iOS shows
    camera = "To scan receipts"   # also microphone, location, photos, contacts, notifications,
                                  # biometrics (the Face ID reason for ui.authenticate)

    [app.links]
    schemes = ["helpdesk"]        # helpdesk://note/7 opens the app at the screen `note`
    hosts = ["help.example.com"]  # https links: Android App Links (the site serves
                                  # /.well-known/assetlinks.json) and iOS universal links
                                  # (apple-app-site-association; the profile must allow
                                  # Associated Domains)

## Requirements

macOS: nothing beyond the compiler (`lipo`, `codesign`, `sips`, `iconutil` and `hdiutil` come
with macOS). iOS: Xcode (`xcrun`, simulators). Android: the SDK (`ANDROID_HOME`, default
`~/Library/Android/sdk`) with build-tools, a platform, platform-tools, the emulator for
`--emulator`, the NDK (the compiler links with it), and a JDK (`keytool`, `apksigner`).
Missing pieces are reported with what to install.

## Layout and tests

`src/main.sur` runs the tools; `src/appcore/` holds the pure parts (TOML reader, config,
argument parser, manifest and plist generators, readers of `simctl`/`adb`/`security`
output). The package's `tests/appcore` is a link to that folder, and `tests/app_test.sur`
tests it (`suraes test` in the `ui` package).
