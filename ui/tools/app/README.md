# app: build and run a suraes UI app

One command that turns a suraes UI project (a project that depends on the `ui` package and
exports `suraes_ui_main`) into an iOS `.app`, an Android APK, or a desktop run. It is written
in suraes and calls the platform's command-line tools (`xcrun`, `codesign`, `aapt2`,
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
    app run | app build                         the normal desktop `suraes run` / `suraes build`
    app ios dev [--sim-name suraes-app]         hot reload on the simulator
    app android dev [--emulator suraes-NAME] [--port 5590] [--serial ID]   hot reload on Android
    app dev                                     hot reload in a desktop window
    app mcp [--size 390x844]                    an MCP server (stdio) for a coding agent

Output goes to `<project>/build/app/{ios-sim,ios-device,android}`.

The project's `assets/` folder goes into every phone build: into the `.app` (what `ui.asset` and
`useFont` read there) and as the APK's and the AAB's `assets/`. Hidden files and folders (a name
starting with a dot) are left out; a symbolic link, and on iOS a name the packager uses itself
at the top (`Info.plist`, the program, `Assets.car`, ...), stop the build with a message.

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
* **Hot reload** (`dev`): builds a dev host once, the ui package with the whole runtime
  (bundle id `<id>.dev`, so it sits beside the app), and the app's own code on its own
  (`suraes build --lib`) into a library the host loads. It then watches `src/`: each save
  builds the code again (well under a second for the todo example) and the running app takes
  it. A save that does not compile prints the errors and leaves the app as it was. The app's
  state starts again from what its code sets up (as Flutter's hot restart, without starting
  the app again). On Android the host is a debug APK (`<id>.dev`) whose library holds the
  runtime; each build of the app's code is an `.so` linked against it with the NDK's clang
  and copied into the app's files with `adb exec-in run-as` (so only a debuggable app). The
  iOS simulator, Android and the macOS desktop; not on an iPhone, which runs only signed code.
* **iOS device** (`--device`): `aarch64-ios`, signed with an identity from
  `security find-identity -v -p codesigning` (or `app.ios.identity` / `SURAES_IOS_IDENTITY`) and
  the provisioning profile in `app.ios.profile` (or `SURAES_IOS_PROFILE`). It checks the
  profile matches the bundle id and fails with a clear message when there is no identity or
  profile. **Not tested on a real device** (it needs an Apple account). `app ios run --device`
  prints the `devicectl` commands instead of running them.
* **Android**: one `libsuraesui.so` per ABI (`suraes build --lib --target ...-android`),
  stripped with the NDK's `llvm-strip`; a generated manifest (NativeActivity,
  `hasCode=false`); `aapt2 link`; the libraries added uncompressed; `zipalign -P 16`;
  `apksigner`. The manifest sets `android:enableOnBackInvokedCallback="false"`: with target SDK
  36, Android 16 otherwise takes the back key before the app sees it and leaves the screen. Debug builds make `build/app/debug.keystore` themselves (password `android`) and are
  debuggable. Release builds read the keystore path and alias from the config and the
  passwords from the environment (`SURAES_KEYSTORE_PASS`, and `SURAES_KEY_PASS` when the
  key has its own; the variable names can be changed in the config). Passwords are never stored.
* **`--aab`**: needs `bundletool` (on `PATH`, or `BUNDLETOOL=/path/to/bundletool.jar`). When it is not
  installed the AAB is skipped with a message and the APK is still built. **Untested**
  (bundletool was not installed here).
* **Android `run`**: uses a plugged-in device, or an emulator whose AVD is named `suraes-*`.
  With `--emulator suraes-NAME` it starts that AVD on `--port` (default 5590, with
  `-gpu swiftshader_indirect -read-only`) when it is not running. It never uses other AVDs. On a signature mismatch
  from an older debug install it uninstalls the old copy and installs again. It then
  launches the activity and streams `logcat --pid=<app>` (`--detach` to stop after launch).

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
    icon = "icon.png"             # optional PNG, 1024x1024 recommended (uses `sips` on macOS)

    [app.ios]
    min-os = "15.0"
    ipad = false
    identity = ""                 # name or hash prefix; default: the first one in the keychain
    profile = ""                  # .mobileprovision, for --device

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

iOS: Xcode (`xcrun`, simulators). Android: the SDK (`ANDROID_HOME`, default
`~/Library/Android/sdk`) with build-tools, a platform, platform-tools, the emulator for
`--emulator`, the NDK (the compiler links with it), and a JDK (`keytool`, `apksigner`).
Missing pieces are reported with what to install.

## Layout and tests

`src/main.sur` runs the tools; `src/appcore/` holds the pure parts (TOML reader, config,
argument parser, manifest and plist generators, readers of `simctl`/`adb`/`security`
output). The package's `tests/appcore` is a link to that folder, and `tests/app_test.sur`
tests it (`suraes test` in the `ui` package).
