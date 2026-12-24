# Work packages

Part of the [multiplatform PRD](PRD.md). Each block can be handed to one person or one agent.
Read sections 0, 2, 3 and 10 of the PRD first.

**How a block reads.** *Why* is the problem. *Done when* is the contract: every line is checked by
somebody other than its author. *Design* is a starting point from reading the code; depart from it
when the code says otherwise, and say so in the commit. *Needs* names what you cannot get alone.

**Size:** S is one sitting, M a few, L many, with a review in between.

**Status** says what is in the code today. A package is *done* only when every line of its
*Done when* is ticked; *started* means some of the code is in but the checks are not finished.
Whoever changes a status updates this table and the block in the same commit.

| ID | Package | For | Size | Depends on | Needs | Status |
|---|---|---|---|---|---|---|
| [WP-01](#wp-01-assets-in-phone-builds) | Assets in phone builds | alpha | S | | | started (2e785d1) |
| [WP-02](#wp-02-back-on-android-16) | Back on Android 16 | alpha | S | | an API 36 emulator | started (2e785d1) |
| [WP-03](#wp-03-hot-reload-under-two-seconds) | Hot reload under two seconds | alpha | L | | the compiler session | done (23 December 2026) |
| [WP-04](#wp-04-the-device-session) | The device session | alpha | M | 01, 02 | **decision 2**, two phones | not started |
| [WP-05](#wp-05-documents-that-tell-the-truth) | Documents that tell the truth | alpha | S | | | done (22 December 2026) |
| [WP-06](#wp-06-the-app-store) | The App Store | beta | L | 01, 04 | **decision 3**, an Apple account | started: `archive`, `upload`, [release guide](release-guide.md) (never sent) |
| [WP-07](#wp-07-google-play) | Google Play | beta | M | 01, 04 | **decision 3**, a Play account | started: the `.aab` is built and checked, its APKs ran on an emulator (23 December 2026); never sent |
| [WP-08](#wp-08-crash-reports) | Crash reports | beta | L | 04 | phones | written, simulator and emulator (23 December 2026) |
| [WP-09](#wp-09-smaller-libraries) | Smaller libraries | 1.0 | L | | the compiler session | not started |
| [WP-10](#wp-10-ci-for-phones) | CI for phones | beta | M | 01 | a published build of suraes main | started: `mobile.yml` runs in CI with a published build of suraes main (23 December 2026); Android passed there, the macOS jobs waited for a machine |
| [WP-11](#wp-11-speed-and-size-gates-120-hz) | Speed and size gates, 120 Hz | beta | M | 04, 10 | | started |
| [WP-12](#wp-12-accessibility) | Accessibility | beta | L | 04 | two phones | not started |
| [WP-13](#wp-13-life-cycle-and-resizing) | Life cycle and resizing | beta | M | 04 | | started (22 December 2026) |
| [WP-14](#wp-14-phone-services-w8) | Phone services (W8) | 1.0, in part | L | 13 | phones | started: every "yes" row written (headless; read on a Mac); files on Android and the phones open |
| [WP-15](#wp-15-macos-distribution) | macOS distribution | 1.0 | M | 01 | **decision 1**, an Apple account | started |
| [WP-16](#wp-16-a-stable-api) | A stable API | 1.0 | M | beta | the owner's review | started: `ui/API.md`, `ui/API.txt`, `ui/tools/api.sh` (not yet read by the owner) |
| [WP-17](#wp-17-reaching-the-system-from-an-app) | Reaching the system from an app | 1.0 | M | 16 | | not started |
| [WP-18](#wp-18-android-callbacks-and-push) | Android callbacks and push | after 1.0 | L | 07 | **decision 4** | not started |
| [WP-19](#wp-19-linux-and-windows) | Linux and Windows | 1.0 | L | 16 | **decision 1** | a first step written for both. Linux: a Wayland window, input, clipboard; checked on headless sway only. Windows: a Win32 window, input, clipboard, DPI, dark mode; checked under Wine only, never on Windows itself. Neither has an input method, a screen reader or packages |
| [WP-20](#wp-20-the-web) | The web | 1.0 | L | 16 | **decision 1** | a first step written: a canvas page with a fixed loader of ours (JavaScript, about 1,150 lines, and `media.js`, fetched only by an app that uses media), input, typing, clipboard, hash addresses, a tree for screen readers (groups, ARIA roles and states, focus shared with the keyboard, live regions; contrast and forced-colours themes; test ids as element ids; checked against each browser's own accessibility tree and axe-core, no person yet); needs JSPI in the browser; checked in Playwright's Chromium, Firefox and WebKit only; storage that lasts (IndexedDB, one database for each app; `secureStorage` stays unavailable); http through the page's `fetch` (needs the compiler's std with it); WebSocket through the page's own (no `Live` yet); media: `AudioPlayer`, `playSound`, `Video`, the recorders and `Camera` through `<audio>`, `<video>` under the canvas, `MediaRecorder`, `getUserMedia` and `MediaSession` (checked with fake devices in all three browsers; no phone browser; `speak` through `speechSynthesis`); device services in a page: file pickers and saving, photo pick, share, location, permissions, notifications now (no scheduled, no push), badge, wake lock, battery (Chromium), network kind, device info, orientation lock, sign-in pop-up (`browserSession`), `?link=` deep links, an installable manifest (no service worker); `authenticate`, `secureStorage` and the media grid stay unavailable; no symbol or emoji font |
| [WP-21](#wp-21-what-is-left-of-w7) | What is left of W7 | 1.0 | L | | | started: parts A and B written (headless); by hand on a Mac, the pointer on iPad and Android open |
| [WP-22](#wp-22-languages-w9) | Languages (W9) | 1.0, in part | L | | | started: every "yes" row written (headless; read on a Mac); the checks by eye open |

---

## WP-01: Assets in phone builds

**Why.** `ui.asset("logo.png")` and `useFont("Lora", ["Lora.ttf"])` work on a Mac and in tests, and
find nothing on a phone: the packager never copies the project's `assets/` folder.

**Scope.** The `.app` for the simulator and the device, the APK, the AAB, and the three `dev`
hosts, including a file added while `dev` runs.
**Out of scope.** Different files per platform or screen density.

**Design.**
- What the app reads is in `ui/src/assets.sur`: on iOS a path under the bundle's resource folder,
  so the *contents* of `assets/` go to the root of the `.app`; on Android `assets/<name>` in the APK.
- iOS: copy in `buildIos` before signing (a file added later breaks the signature). Refuse, with a
  clear message, a name that would replace one of ours: `Info.plist`, the program,
  `embedded.mobileprovision`, `PrivacyInfo.xcprivacy`, `Assets.car`, `_CodeSignature`.
- Android: `aapt2 link -A <dir>` in `packAndroid`; the same folder as `base/assets` in `buildAab`.
- Skip files and folders that start with a dot. A symbolic link that leaves `assets/` is an error.
- `dev`: put the files in the host, and send changed ones the way the code library already goes.

**Done when.**
- [ ] A test in `ui/tools/app/tests` covers the choice of files, the refused names and the links.
- [ ] A check builds an app with a nested file, a file with a space in its name and one of 5 MB, and finds the same bytes in the `.app`, the APK and the AAB.
- [ ] `zipalign -c -P 16` still passes.
- [ ] `gallery` shows a bundled picture and a bundled font on the simulator and the emulator.

**Risk.** Low.

**Status, 22 December (2e785d1).** Done in the packager: `stageAssets` in `tools/app/src/main.sur`
(iOS app, iOS dev host, APK through `aapt2 -A`, AAB) and `assetPlan`/`iosReservedNames` in
`appcore/gen.sur`, with the test `assetsAreChosenForPackaging`. Checked: an app with a nested file,
a name with a space and a 5 MB file gave the same bytes in the `.app` and the APK, hidden files left
out, `zipalign -P 16` passes. **Still open:** the AAB was not built (no `bundletool`); not seen on a
simulator or an emulator; files changed while `dev` runs are not sent (the host has the files of
its start); symbolic links are refused rather than followed when they stay inside `assets/`.

---

## WP-02: Back on Android 16

**Why.** `gen.sur` targets SDK 36. For such an app Android 16 takes the back key in
`NativePreImeInputStage`, before the native input queue, and calls the activity's default callback,
which leaves the screen. Our handling (key code 4 in `ui/src/android.sur`) never runs: back in a
detail screen would close the app and lose what was typed. This comes from Android's source and
documentation; **first see it happen** on an API 36 emulator.

**Scope.** Back by gesture, by button and by a hardware key; API 28 to 36.
**Out of scope.** The animated preview of the previous screen.

**Design.**
- Now: `android:enableOnBackInvokedCallback="false"` on `<application>` in `androidManifest`. The
  system then sends the key as before.
- Google calls that opt-out temporary. The lasting way is an `OnBackInvokedCallback`, a Java
  interface. It cannot be made from JNI without a class of ours: `java.lang.reflect.Proxy` needs an
  `InvocationHandler`, which is an interface too. So it waits for decision 4 (WP-18).
- Add the end of the opt-out to the quarterly check of [evidence.md](evidence.md).

**Done when.**
- [ ] The manifest test covers the attribute.
- [ ] On API 34 and 36 emulators, back closes in turn: the keyboard, a menu, a dialog, a sheet, a screen, the app.
- [ ] `InterceptBack` is asked before a screen with changes is left.
- [ ] The notes of the run (what was pressed, what happened) are in the commit or its issue.

**Risk.** The opt-out may not work in this path. If so, raise decision 4 at once.

**Status, 22 December (2e785d1).** The manifest sets `android:enableOnBackInvokedCallback="false"`
(`androidManifest` in `appcore/gen.sur`, test `backStillReachesTheAppOnAndroid16`); `aapt2 dump`
shows it in the built APK. **Still open:** the emulator runs of the *Done when* list; nothing in
`ui/src/android.sur` changed.

---

## WP-03: Hot reload under two seconds

**Why.** 8.1 s per save, 7.1 of it compiling 39,000 lines of `ui` that did not change. It is the
promise an agent and a person feel most, and the README claims a tenth of it.

**This is work in the compiler** (`suraes`). Give it to that session with the measurements in
[benchmarks.md](benchmarks.md).

**Design, cheapest first.**
1. Find where the 7 s go: parsing, checking, optimizing or generating code. `suraes check` takes
   2.4 s, so the back half costs about 4.7 s. Print the time of each phase first.
2. Do not optimize a `dev` build, and generate code only for functions the app's own files reach.
3. The dev host already holds a compiled `ui`. Compile the app's files against it: read the
   package's types, generate code only for the app's functions and for generic ones used with its
   types, and leave the rest as undefined symbols for the host to provide (the library is already
   linked with `-undefined dynamic_lookup`).
4. Keep the parsed and checked form of unchanged packages between runs, or keep the compiler running.

**Done when.**
- [x] The todo example reloads in 2 s or less at the median of ten on the reference machine; `helpdesk-mobile` in 3 s. (1.8 s and 1.8 s.)
- [x] A change to a type used by `ui`'s generic functions reloads correctly (a test). (`ui/bench/reload/soak.py`, by hand.)
- [x] An app reloaded 50 times shows what a fresh build shows, and its memory does not keep growing. (9.0 to 11.0 MB.)
- [x] The three documents that promise "under a second" give the measured time.

**State (23 December 2026).** None of steps 2 to 4 was needed. The compiler (suraes `3cfddf21`) parses,
optimizes and generates code on every core, and builds the same code as before; a build of todo went
from 4.2 s to 1.6 s. On macOS and in the iOS simulator the dev host maps the new library itself, since `dlopen`
waits for the system to scan it. Not tried: Android with the new compiler, the desktop window. An app of
60,000 lines takes 5.2 s; to go lower, steps 3 and 4 are still there.

**Risk.** High for step 3: the two halves must agree on layouts, reference counts and type keys. Step
2 alone may reach alpha.

---

## WP-04: The device session

**Why.** Nothing written since 20 December has run on a phone. The later this happens, the more
code rests on guesses about fingers, keyboards and screens.

**Needs the owner:** two phones, a cable, an Apple identity that can sign for a device, and their
agreement to start (they asked for device tests to wait; see decision 2).

**Scope.** Run the script below on both phones, write down what happens, and file each problem.
**Out of scope.** Fixing what is found, except what stops the session.

### The device script

Install a release build of `gallery` and one of `helpdesk-mobile`. Film the screen. For each line
note pass, fail or not tried, with the phone, the system version and the commit.

| # | Do | Expect |
|---|---|---|
| 1 | Install, start cold five times | the first screen each time; note the time |
| 2 | Scroll 1,000 rows hard, for 30 s | no visible jump; save the frame times |
| 3 | Type in a field with autocorrect, a suggestion, dictation, an emoji and an accent | the text is what was typed; the caret is in place |
| 4 | Type past `maxLength`; type in a field with a `filter` | the field and the keyboard agree (never tried on Android) |
| 5 | Type in Indonesian, Arabic and Japanese | composition works; Arabic joins and runs right to left |
| 6 | Long-press a word, drag both grips, copy, paste elsewhere | the right words; no trace is left behind |
| 7 | Drag a sheet to each stop, then away | it follows the finger |
| 8 | Drag a card to another column of the kanban, near an edge | it lifts, the board scrolls, it lands |
| 9 | Pinch a photo; swipe a row; go back from the left edge | each wins only where it should |
| 10 | Go back everywhere (Android) | as in WP-02 |
| 11 | Rotate, split the screen, fold and unfold if it folds | the layout fits, nothing typed is lost |
| 12 | Dark mode, largest text, bold text | readable, nothing cut off |
| 13 | Ask for each permission; refuse; then allow in Settings | the app follows |
| 14 | Take a photo, pick a photo, share, copy, open a link, feel a haptic | each works |
| 15 | Notification now, later (iOS), tapped while the app is closed | opens the right screen |
| 16 | Fingerprint or face; a token kept after a restart | works |
| 17 | Load a picture over https on mobile data | shown (never verified on a real iPhone) |
| 18 | Leave the app for an hour with others open, come back | the same screen |
| 19 | Turn the network off in the middle of a request | an error that can be retried |
| 20 | Ten minutes idle in front | no frames drawn, the phone stays cool |

**Done when.**
- [ ] The results are in `docs/multiplatform/device-runs/<date>.md`, with each failure linked to an issue.
- [ ] Sections 3 and 6 of the PRD and the phone targets of [benchmarks.md](benchmarks.md#on-the-two-reference-phones-wp-04-gets-the-first-values) are updated from them.
- [ ] No name, serial number, account or token appears in the notes or the films.

---

## WP-05: Documents that tell the truth

**Why.** The first number a reader checks is wrong, and then they believe none.

**Scope.**
- `ui/README.md`: the APK size and where it was measured; hot reload; real devices.
- `ui/tools/app/README.md` and `ui/CHANGELOG.md`: "well under a second".
- `ui/ROADMAP.md`: the corrections listed at the end of [evidence.md](evidence.md#gaps-the-roadmap-does-not-list), and a link here.
- `ui/bench/suraes/suraes.toml` asks for suraes below 0.7 while `ui` needs 0.7: raise it.
- One way to state a test level, that of the PRD's section 3.

**Done when.**
- [x] Every number in those files has a date and a condition, or is gone.
- [x] `sh run.sh` in `ui/bench` works without `SURAES_ALLOW_NEWER`.

---

## WP-06: The App Store

**Why.** `buildIos` makes a `.app`. The store takes an `.ipa` with an icon catalog, a privacy
manifest and a distribution signature, and checks it on upload.

**Scope.** `app ios archive` makes an `.ipa`; `app ios upload` sends it with an App Store Connect API
key. iPhone, and iPad when `ipad = true`.
**Out of scope.** Screenshots, descriptions and prices; push certificates.

**Design.**
- **Upload a trivial app first.** The upload checks are the real specification; learn them before
  building the rest.
- Icon: make an asset catalog from the 1024 px icon, compile it with `xcrun actool`, put
  `CFBundleIconName` at the root of `Info.plist`, and refuse an icon with an alpha channel.
- `PrivacyInfo.xcprivacy`: no tracking, the data types from a new `[app.privacy]` table, and the
  "required reason" APIs. The todo app seems to need none ([evidence.md](evidence.md#apple)). A
  package that calls one must say so; have the packager list the imported symbols and warn.
- `Info.plist`: add what Xcode adds (`DTPlatformName`, `DTSDKName`, `DTXcode`, `BuildMachineOSBuild`,
  `CFBundleSupportedPlatforms`) and `ITSAppUsesNonExemptEncryption`, which the author must set,
  since the app has its own TLS. Whether the upload demands each is not known.
- Sign with the distribution identity and the profile's entitlements, without `get-task-allow`.
- Keep the unstripped program beside the `.ipa` for WP-08.
- The API key is a file path from the environment. Never print or copy it.

**Done when.**
- [ ] TestFlight accepts the build with no warning, and it installs on a phone from there.
- [ ] `codesign --verify --strict` and `xcrun altool --validate-app`, or its successor, pass before the upload.
- [ ] A missing icon, profile, identity or key gives one sentence that says what to do.
- [ ] `docs/multiplatform/release-guide.md` takes a newcomer from no account to TestFlight, including account deletion, trader status and age rating.

**Risk.** An unknown check. Hence the first step.

**Status, 22 December (3505d6b).** Written and headless, never sent to Apple:
- `app ios archive` refuses a profile that is not for distribution (read with `security cms`), signs
  with the profile's entitlements and a timestamp, and zips `Payload/` into an `.ipa`; the unstripped program is kept beside it.
- `app ios upload` runs `xcrun altool --validate-app`, then `--upload-app`, with
  `SURAES_ASC_KEY_ID` and `SURAES_ASC_ISSUER`.
- Every iOS build carries `PrivacyInfo.xcprivacy` (`gen.privacyManifest`, from `[app.privacy]`);
  `app.uses-encryption` must be set for an archive, and becomes `ITSAppUsesNonExemptEncryption`.
- `gen.iosStoreKeys` adds `DTPlatformName` and the other keys Xcode writes.
- `stageIcon` builds `Assets.car` with `actool`, and refuses an icon with alpha or one under 1024 px.
- `warnReasonApis` lists the imported symbols with `nm -u` and warns on a "required reason" API.
- Tests: `storeBuildsCarryTheAppStoreKeys`, `storeConfigDeclaresEncryptionAndPrivacyTypes`,
  `storeArchivesNeedADistributionProfile`, `archiveAndUploadAreIosActions`.

**23 December.**
- `altool` stays: Apple's [upload tools page](https://developer.apple.com/help/app-store-connect/reference/upload-tools)
  lists it, and only notarizing with it has ended. The one in Xcode 27.3 calls `--upload-app`
  deprecated, so the packager uses `--upload-package` with `--api-key` and `--api-issuer`. Those
  arguments were read by it as far as looking for the key's file.
- Fixed: `archive` took the first certificate in the Keychain, usually the development one. It now
  takes a distribution one or stops. Tried on a Mac without one: it stops and says what to do.
- `[app.privacy] linked` says which data is kept with who the person is; it always said "none".
- [release-guide.md](release-guide.md) is written; nobody has followed it yet.

**Still open:** every *Done when* line needs the account (decision 3): a signed archive has never
been made, and nothing has met App Store Connect.

---

## WP-07: Google Play

**Why.** Play takes an `.aab`. The code for it exists and has never run.

**Scope.** `app android --aab --release` that Play accepts, with symbols; then the release guide.

**Design.**
- Install `bundletool`, run the path, fix what breaks. Then `bundletool build-apks` and
  `install-apks` on an emulator.
- `buildAab` passes the keystore password to `sh` as an argument, where any local process can read
  it for a moment. `jarsigner -storepass:env NAME` reads the environment directly: give it the
  configured variable's name and drop the shell.
- When `--aab` was asked for and `bundletool` is missing, fail. Today it prints a line and succeeds,
  and a CI job would go green with no bundle.
- Libraries: arm64 is enough for phones; keep x86_64 possible for Chromebooks and emulators.
- Check with `bundletool dump manifest` that the assets, the icon and the links survived.

**Done when.**
- [ ] Play's internal testing accepts the bundle with no error, and it installs from there.
- [x] A test proves the password is in no argument list and no output. 23 December 2026, `ui/tools/aab-check.sh`.
- [ ] Play's page for the bundle shows 16 KB support and target API 36.
- [x] The release guide covers the upload key, Play App Signing, the data safety form and the 12 testers. 23 December 2026.

**Status, 22 December (3505d6b).** Written and headless:
- `signAab` gives `jarsigner` the passwords through files with mode 600 (`-storepass:file`,
  `-keypass:file`), removed after signing; the test `aabPasswordsNeverAppearInArgumentLists`
  checks `gen.jarsignerArgs`. Each file is created empty with mode 600 before the password is
  written to it (fixed 22 December after review: it was written first and narrowed after).
- `--aab` without `bundletool` now fails with a sentence that says how to install it.

**23 December.** Built with bundletool 1.18.3, and checked by `ui/tools/aab-check.sh`, which uses a
throwaway key: the bundle is valid, `dump manifest` shows the id, version, target 36 and the link;
the asset and the symbols are in it; the APK made for an arm64 phone (2.0 MB to download) has its
library uncompressed and aligned to 16 KB, now also asked for in the bundle's own config; and the
password is in no argument of `java` or `jarsigner` and nowhere in the output. The APKs made from a
bundle were installed on an Android 16 emulator and the todo example started. The Play part of
[release-guide.md](release-guide.md) is written.

**Still open:** the lines that need a Play account (decision 3).

---

## WP-10: CI for phones

**Why.** The workflow runs on Ubuntu with the last *released* suraes, and `ui` needs a newer one. A
commit that breaks iOS or Android is found by hand.

**Scope.** macOS: format, the 40 test files, the packager's tests, an iOS simulator build. Linux:
the same tests, an Android build. Artifacts: the APK and the `.app`.
**Out of scope.** Emulators in the first version; signing.

**Design.**
- Actions on the owner's account have been refused since 19 December for billing. Ask before
  building on them; a script that does the same locally is worth having anyway.
- Get the compiler from a build of `suraes` `main`, by commit, checked against a hash.
- Split the tests into independent jobs. The whole suite takes 159 s with four at a time.
- Pin actions by commit; `permissions: contents: read`; no secret in a job a pull request can start.

**Done when.**
- [ ] A commit that breaks only the Android build turns the check red (try it on a throwaway branch of a fork).
- [ ] The run takes 10 minutes or less.
- [x] `sh .ci/mobile.sh` does the same on a Mac. 23 December 2026.

**23 December.** GitHub Actions runs again. `mobile.yml` has three jobs side by side (tests and the
iOS build on macOS, Android and the app bundle on Linux), no secret, pinned actions. The compiler
comes from `.ci/compiler.txt`, which names a commit of suraes, an address and a SHA-256
(`.ci/install-suraes.sh`). The builds are
pre-releases of the public suraes repository, tagged `main-<commit>`; the owner agreed to publish them
on 23 December. To move to a newer one: build the four archives from a pushed commit, publish them,
and write the commit and the checksums in that file. Without the file `mobile.yml` is skipped with a
warning, and `ci.yml` uses the latest release and skips what needs a newer one.

The first run with it found what no Mac had shown: a panic in the runtime when a folder is read as a
file on ext4 (fixed in suraes `b84517a1`), three examples whose tests needed a `build/` folder that a
fresh checkout does not have, and a `ui` test that read a pixel outside its canvas on x86-64.

On a Mac all of it takes 2 min 2 s, Android and the bundle included. A copy with an error in
Android-only code failed `mobile.sh android` and passed `mobile.sh ios`.

**Still open:** the first run on GitHub's machines, its time, and the broken commit there.

---

## WP-11: Speed and size gates, 120 Hz

**Why.** Size went from 2.2 to 6.2 MB and reload from under a second to 8 without anyone noticing.

**Scope.**
1. Put the two missing measurements in `ui/bench`: headless frames, and hot reload.
2. A script that compares a commit with the one before it and fails at the limits of
   [benchmarks.md](benchmarks.md#targets).
3. Frame times on a phone: record the display's time for each frame, and write the counts to a file
   the author can fetch. Off unless asked for.
4. 120 Hz. iOS: `CADisableMinimumFrameDurationOnPhone` in `Info.plist` and a
   `preferredFrameRateRange` on the display link (`ui/src/ios.sur`), raised while something moves
   and lowered when it stops. Android: `ANativeWindow_setFrameRate` in the same way.
5. Only if the phones miss the targets: hand the frame to Android through a hardware buffer, not a
   copy. `ui/README.md` puts the copy at 9 to 10 ms on the emulator.

**Done when.**
- [ ] A commit that adds 5% to the library is refused, and passes with a note in the changelog.
- [ ] On a 120 Hz iPhone and a 120 Hz Android phone, scrolling runs at 120 and an idle screen draws nothing.

**State (22 December 2026).** Scope 1 and 2 are in `ui/bench`: the headless frame workloads
(`frames/`), the hot reload driver (`reload/`) and `gate.sh` + `gate.py` with `baseline.txt`
(refuses 15% slower than the baseline, 3% larger without a note in `ui/CHANGELOG.md`, and over
the Alpha limits of benchmarks.md). Not done: scopes 3 to 5, 120 Hz on a phone, the 5%-with-a-note path (the
size rule is 3%), and the gate has never run in CI (WP-10).

---

## WP-12: Accessibility

**Why.** It is the law for many who would ship with us ([evidence.md](evidence.md#accessibility-law-in-the-eu)),
and a toolkit that draws its own pixels gets none of it for free. The trees exist; nobody has used
an app through them on a phone.

**Scope.** WCAG 2.2 AA as it applies to an app: names, roles and states; order; focus; text size;
contrast; targets of at least 24 × 24; every drag with another way to do it; messages spoken.

**Design.**
- Extend what exists: `access.sur`, `androidaccess.sur`, `Ui.accessibility`, `Ui.activate`.
- Android proxies are views that cannot be clicked; TalkBack turns a double tap into a touch at
  their centre. So a half-hidden row may be missed: check. Custom actions, sliders and "heading"
  navigation need testing most.
- `announce(text)` and spoken toasts: part B of WP-21.
- Add a check that runs in tests: every tappable node has a name, is large enough, and has enough
  contrast in light and dark. Run it over the gallery.

**Script.** With the screen covered, using VoiceOver and then TalkBack: sign in to
`helpdesk-mobile`, find a conversation by its subject, reply, go back, change a setting with a
switch and a slider, choose a date, close a dialog. Then the same with the largest text size.

**Done when.**
- [ ] The script is completed on both phones without looking, and the notes are kept.
- [ ] The check passes on every page of the gallery.
- [ ] `ui/README.md` says what is supported and what is not, in the terms of WCAG.

---

## WP-13: Life cycle and resizing

**Why.** iOS 27 resizes iPhone apps. Android 16 ignores a locked orientation on screens of 600 dp or
wider. Our Android manifest handles rotation, but not every change a split or folded screen brings:
those restart the activity, and only named screens come back.

**Scope.** Window size and density changes while running; background and foreground; low memory.

**Design.**
- Android: add `screenLayout|smallestScreenSize|density|layoutDirection|locale|keyboard|navigation`
  to `configChanges` and handle each in `onConfigChanged`. Test that density reaches the text cache.
- iOS: `makeSurface` depends on the size and scale; check it is remade while dragging a window's
  edge. `mainScreen` is still read once for the traits (`ui/src/ios.sur`): use the window's.
- `ui.OnLifecycle { state -> }` with active, inactive and background (the first row of W8).
  Android's `onPause` and `onStop` are not hooked at all today. Stop drawing in the background.
- What a user typed must survive a restart by the system. Decide what is kept beyond the
  navigator's screens (`stateText`), and write it down.

**Done when.**
- [ ] Headless: a resize from 390 to 320 to 844 points wide keeps focus, the caret, the scrolled row and an open sheet.
- [ ] Android's developer option "Don't keep activities" loses no text typed in `helpdesk-mobile`.
- [ ] `gallery` has no page that breaks between 320 and 1,200 points.
- [ ] In the background no frame is drawn and no timer of ours keeps the phone awake.

**Status, 22 December 2026.** In the code: `configChanges` in `gen.sur` now names
`orientation|screenSize|smallestScreenSize|screenLayout|density|keyboard|keyboardHidden|navigation|uiMode|fontScale|layoutDirection|locale`,
so split screen, a resize, rotation and a density change come to the running activity;
`ui.OnLifecycle { state -> }` (a zero-size node, as `InterceptBack`, so the tree owns the
listener) hears `active`, `inactive` and `background` from `Ui.lifecycle`; the platforms call it
from `onStart`/`onPause`/`onStop` (Android), `applicationDidBecomeActive:`/`WillResignActive:`/
`DidEnterBackground:`/`WillEnterForeground:` (iOS) and the same on macOS; `Ui.frame`, Android's
`wantFrame`, iOS's `viewFrame` and macOS's `wakeTimer` refuse to work in the background;
`Ui.stateText` carries the navigator's screens plus what the app keeps through
`Ui.onKeepState` (separated by `--suraes-ui--`), restored by `Ui.restoreState`; iOS reads its
traits from the window, and `viewLayout` remakes the IOSurface when the bounds or scale change.
Checked headless (`$SURAES test` in `ui`, 22 December 2026): `tests/resize_test.sur` — 390 → 320
→ 844 keeps focus, field text, caret and the scrolled row with the sheet open; the scrolled
layer's pixels scale with density; a gallery-like page stays inside the width from 320 to 1,200
points; `tests/lifecycle_test.sur` — the listener hears `inactive`, `background`, `active` once
each and not an unknown state, no frame is drawn in the background and frames return on
`active`, the app's own state is kept beside the navigator's. **Still open:** not seen on a
phone, a simulator or an emulator (the SDK is here, but device runs wait for the owner, PRD
decision 2): Android's "Don't keep activities"
has not been tried, nor a split screen, a rotation by hand or the system stopping the app;
`onConfigChanged` reads density and font scale but nothing has drawn at a new density on a
device; iOS was not dragged at a window edge. iOS hears the four states through the *scene*
delegate (`sceneDidBecomeActive:` and the others; with scenes UIKit never calls the app
delegate's, which held them at first: fixed in review). macOS hears `active`, `inactive` (resign
active) and `background` (hidden with Cmd-H); a window that is only minimized stays `inactive`.
None of this was run by hand.

---

## WP-14: Phone services (W8)

**Why.** Apps need them, and each is one more reason to need a plugin elsewhere.

| Service | For 1.0 | How |
|---|---|---|
| online or not, and over what | yes | `NWPathMonitor`'s C API (`nw_path_monitor_*`); `ConnectivityManager` by JNI, polled |
| device, app version, battery | yes | `UIDevice`; `Build`, `PackageManager`, `BatteryManager` |
| keep the screen on; status bar style | yes | `idleTimerDisabled`; `FLAG_KEEP_SCREEN_ON`, `WindowInsetsController` |
| pick and save a file | yes | `UIDocumentPickerViewController`. Android answers in `onActivityResult`, which a `NativeActivity` never gets: see how `photo.sur` avoided it, else WP-18 |
| filling in and saving passwords | yes | `textContentType` on the hidden field; on Android the hidden field's autofill hints |
| ask for a review | yes | `SKStoreReviewController`; on Android open the store's page |
| play and record sound; read text aloud | after | `AVAudioPlayer`, `AVSpeechSynthesizer`; `AAudio`, `TextToSpeech` |
| motion sensors, contacts, calendar, printing | after | one at a time, when an app needs it |

**Rules for each.** One function in `foundation.sur` (`lib.sur` passes it on); a fake for tests; an answer that says "not on this
platform" and never a crash; the permission and its reason in `[app.permissions]`; a line in the
README's table; for iOS, its effect on the privacy manifest.

**Done when.** Each "yes" row has headless tests with its fake and a line in the device script that
passed on both phones.

**Status, 22 December 2026.** Written in `ui/src/services.sur`, with fakes and
`tests/services_test.sur`: device and app version, battery, network (iOS and macOS through
`NWPathMonitor`, which rebuilds the views on a change; Android asked on each call), keep the
screen on, the status bar's style, ask for a review; the gallery's System screen. On this Mac
the model, system, battery and network were read for real. Then `pickFile` and `saveFile`
(`files.sur`; iOS document picker, macOS panels; Android answers "" until WP-18) and
`Field(autofill:)` (iOS content types, Android autofill hints). **Still open:** files on
Android, the device script, and everything on the phones. Of the "after" rows, speech, playing
a sound, recording sound, the accelerometer and locking the orientation are written too
(`sound.sur`, `services.sur`); contacts, calendar and printing wait for an app that needs them
(Android printing needs a Java `PrintDocumentAdapter`).

---

## WP-15: macOS distribution

**Why.** `app build` makes a bare program: no icon, no name in the menu bar, no notifications (they
need a bundle), and a warning when a user opens it.

**Scope.** `app macos --release` makes a universal `.app`; `--dmg` a disk image; signing with a
Developer ID, the hardened runtime, `notarytool` and stapling.
**Out of scope.** The Mac App Store (it needs the sandbox), automatic updates.

**Design.** Share `buildIos`'s steps: `Info.plist`, icon, assets, signing. Assets on a Mac are read
from `./assets`, the current folder; inside a bundle they must come from `Contents/Resources`. The
password for notarization stays in a Keychain profile made by the user, never in our configuration.

**Done when.**
- [ ] `spctl --assess` accepts the app, and it opens by double click on a Mac that never had suraes.
  (Needs a Developer ID Application certificate: without one the build signs ad hoc and says so.)
- [ ] W6 and W7 were used by hand on a Mac: selection, sheets, drag and drop, fonts, and the fixes noted.
- [x] It opens with its assets from any folder. (22 December 2026: the universal `.app` launched with `/`
  as its folder read `assets/images/note.txt` from `Contents/Resources`; the probe file named that path.)

**State (22 December 2026).** `app macos [run] [--release] [--dmg] [--identity NAME]
[--keychain-profile PROFILE]` is in `main.sur`: `aarch64-macos` + `x86_64-macos` joined by `lipo`,
`Contents/Info.plist` from `gen.macosPlist`, the icon through `sips` + `iconutil` into
`<Name>.icns`, `assets/` staged into `Contents/Resources`, `assets.sur` reading them there when the
program is in a bundle. `--dmg` writes a `UDZO` disk image (and falls back to `hdiutil makehybrid` +
`convert` where mounting is not allowed); `--keychain-profile` runs `notarytool submit --wait` and
`stapler staple` on the app and the image. Verified here: universal binary, `plutil -lint`,
`hdiutil verify`, the assets probe above; `spctl --assess` rejected the ad hoc signature as
expected. Not verified (no Apple account here): Developer ID signing with the hardened runtime,
notarization, stapling, opening on a Mac that never had suraes, double click in Finder.

---

## WP-16: A stable API

**Why.** `lib.sur` has 187 public functions, written in three days. A stranger's app breaks with
each rename.

**Scope.** Review every public name and its parameters; write the policy; add a check.

**Design.**
- Read the API as a list, in the order a newcomer meets it. Look for two names for one idea,
  a parameter with a different name in two widgets, colours and sizes given as text, and flags that
  should be one choice.
- Rename now, once, with `suraes fmt --migrate` doing the rewriting if it can.
- Policy: while the version is 0.x a minor release may break, with notes. From 1.0 a name is
  deprecated for one minor version before it goes.
- A file with every public signature, compared in CI. A change to it is a decision, not an accident.
- Each public function has one runnable example; the documentation is built from them.

**Done when.**
- [ ] The owner has read and accepted the list.
- [ ] Removing a public parameter turns CI red.
- [ ] A person who never used suraes builds a three-screen app with the documentation only; where they stopped is fixed.

---

## WP-17: Reaching the system from an app

**Why.** No toolkit covers every system function. Flutter and React Native have plugins. Ours is
that any suraes code can call the system, and nobody can do it from the documentation.

**Scope.** Make the useful parts of `objc.sur` and `jni.sur` public, safe where possible, and write
the guide: a C function, an Objective-C class and a delegate, a Java method, a callback on the UI
thread, a permission. Then one package made with it, outside `ui`.

**Done when.**
- [ ] The example package uses only public API, and is built by CI for both systems.
- [ ] A wrong selector or a missing Java method gives an error with its name, not a crash.
- [ ] A package can declare the permissions, plist keys and privacy reasons it needs, and the packager merges them.

---

## WP-18: Android callbacks and push

**Why.** Push through FCM, a delayed notification, live location, activity results and the lasting
form of back all call into a Java class of the app's. We have none, by rule.

**Needs decision 4.** If yes: a dex written by the packager in suraes, with one class that passes each
call to a registered native function. No Java source, no `javac`, no `d8`; off by default, so other
apps keep `hasCode="false"`. If no: close this package and say in the README that these are not
possible on Android.

**Done when.**
- [ ] The dex passes `dexdump` and Play's checks, and its bytes are the same on each build.
- [ ] A push arrives with the app closed, and tapping it opens the right screen.
- [ ] An app without these features contains no dex.

---

## WP-19: Linux and Windows

**In 1.0**, by decision 1 (all six platforms, 24 December 2026). The drawing, layout and text do not change; what is missing is a window
and what the user does to it.

- **Linux:** Wayland first through `libwayland-client`, X11 only if asked for; keyboard layouts with
  `libxkbcommon`; input methods with `text-input-v3`; accessibility over AT-SPI (D-Bus).
- **Windows:** Win32 windows, a DIB or DXGI surface, the Text Services Framework, UI Automation. The
  compiler's Windows target links with MinGW and has not been tried with `ui`.
- `macos.sur` (1,186 lines) is the model for what a platform file must do.

**Done when.** The gallery runs with keyboard, mouse, a screen reader and an input method; packages
exist (AppImage or Flatpak; MSI or MSIX).

---

## WP-20: The web

**In 1.0**, by decision 1 (all six platforms, 24 December 2026). The compiler makes `wasm32-wasi` programs; the todo app compiles to
1.3 MB and has no screen. It needs a host page that shows the pixels in a canvas and passes events, a
hidden field for typing, a DOM tree for screen readers, links as addresses, and fonts (a browser
gives no access to the system's). "No JavaScript" cannot hold: the loader is a small fixed file of
ours. The owner should agree to that first.

**Done when.** The gallery works in the current Safari, Chrome and Firefox, by keyboard and with a
screen reader, and is under 1 MB compressed without fonts.

---

## WP-21: What is left of W7

Two commits; each can be done without the other. The rest of W7 is finished.

### Part A: what is seen

| Item | Design |
|---|---|
| Gradients: more colours, an angle, round | `paintGradient` in `paint.sur` draws two colours in strips from a text, "a,b" or "a,b,across". Keep reading that form; add stops, an angle and a centre. Make a table of 256 colours once and look each pixel up |
| `Clip(child, radius / shape)` | copy what is under the area, paint the child, put the copy back outside a mask with soft edges. Touches outside the shape do not hit |
| `Blurred(child, radius)`, `Frosted(...)` | paint into a layer, blur with three box passes. `Frosted` reads only pixels inside its own rectangle; when anything in it changes, all of it is repainted (`damage.sur`) |
| `AnimateChanges(container)` | children with keys slide from their old place, new ones fade in, removed ones fade out if the container is still there. In lazy lists only moves. Not on a resize, nor in `ReorderableList` |
| a date range | a third kind of the popup behind `DateField`; two days in one Int; earliest and latest day |
| `WheelPicker` | a lazy list that snaps. `startSnap` in `screen.sur` works sideways only: make it work both ways, with the stride `itemHeight + gap` |

### Part B: how it is used

| Item | Design |
|---|---|
| hover, pointer shapes | `NSTrackingArea` and `NSCursor` in `macos.sur`; one hovered path in `Ui`; `PlainTooltip` opens on hover too |
| `KeyShortcut("cmd+s") { }` | a node, so that it lives as long as its screen; the innermost screen wins; typing in a field comes first |
| the keyboard everywhere | Tab goes through every control and not only fields, with a ring that shows where; Space and Enter press, arrows move inside a group, Escape closes. Also with a keyboard attached to a phone or tablet |
| less motion | `reduceMotion()` as a bit of the theme, so views rebuild when it changes. `UIAccessibilityIsReduceMotionEnabled`; `accessibilityDisplayShouldReduceMotion`; `animator_duration_scale` = 0. Slides become fades; the shimmer stops |
| `announce(text)` | notification 1008 with the text on iOS; `NSAccessibilityAnnouncementRequestedNotification`; `announceForAccessibility` through JNI. Toasts and form errors use it |

**Done when.**
- [x] Every item meets the roadmap's definition of a finished widget, and has a page in the gallery (written and headless).
- [ ] Damage tests: a change repaints its own area, and fails when the fix is taken out (each compares with a full repaint; not yet checked by taking the fix out).
- [x] `Frosted` over a scrolling list, headless: 3 ms a frame or less for a bar of 390 × 90 points (2.4 ms).
- [ ] The gallery can be used from start to end without a mouse on a Mac (headless with a gallery-shaped app; not yet by hand).

**Status, 22 December 2026.** Part A, first half, written and headless: gradients (stops, an
angle, round; one table of 256 colours), `Clip` (rounded corners or an oval, smooth edge,
touches cut to the shape), `Blurred` and `Frosted` with their damage rules, the gallery's
Effects screen, and `tests/effects_test.sur`. `Frosted` over a scrolling list: 2.4 ms a frame,
median, at 3x (`frames_frosted_scroll`), under the 3 ms of the line above. Then `WheelPicker`
(snapping up and down) and `DateRangeField` with earliest and latest days, in the gallery's
Pickers screen (`tests/wheel_test.sur`, `tests/pickers_test.sur`). Then `AnimateChanges`
(`tests/motion_test.sur`), which finishes part A. Part B: `reduceMotion` read on the three
platforms, with fades in place of slides and no shimmer (`tests/reducemotion_test.sur`).
Then hover, cursors, `Hoverable`, tooltips on rest (macOS) and `announce` with spoken
snackbars and toasts, in the gallery's Pointer screen (`tests/hover_test.sur`). Then
`KeyShortcut`, Tab through every control with a ring, Space and Return, arrows in groups and on
sliders, Escape, keys on an iPad and Android keyboard, form errors said aloud
(`tests/keyboard_test.sur`, with a gallery-shaped app used by keys alone). **WP-21 is written
and headless.** **Still open:** the pointer on an iPad and on Android; none of it seen on a simulator, an emulator, a phone or by hand
on a Mac. A `Clip` of any other shape (a path) is not offered; the wheel is offered to a screen
reader as its rows, not as one adjustable control.

---

## WP-22: Languages (W9)

| Item | For 1.0 | Design |
|---|---|---|
| the system's language and region | yes | `NSLocale.preferredLanguages`; `LocaleList` through JNI; changes while running |
| texts by language, with plurals | yes | files in `assets/` (after WP-01), checked when building: a missing key is an error with its name. Plural rules generated from CLDR as `ucd.sur` is from Unicode |
| numbers, money, dates; the first day of the week | yes | tables from CLDR for the languages an app names, so others cost nothing. `DateField` starts on Monday for everyone today |
| layout from the right | yes | rows, padding, back arrows, swipes and progress mirrored by one flag in `layout.sur`, not in each widget |
| the caret in right-to-left fields | yes | places by the bidi order; arrows move as they look |
| Indic scripts | after | Devanagari first in `shape.sur`, compared with `hb-shape` glyph for glyph, as Arabic was. Devanagari done (W10, `indic.sur`) |
| bidi across the spans of `RichText` | after | done (W10): the words of each line in the bidi order (`tests/richbidi_test.sur`) |

**Status, 22 December 2026.** Written: the system's language and region (`ui/src/lang.sur`;
`NSLocale` with its change notification on iOS and macOS, `LocaleList` with the other settings
on Android; `setLanguage` to choose), and texts by language (`ui/src/texts.sur`; `t`, `tn`,
files in `assets/texts/`, a missing key refused by `suraes app` with its name). Plural rules
are written by hand from CLDR for the languages listed in the CHANGELOG, not generated.
`tests/i18n_test.sur`. Then numbers, money, dates, times and the week's first day
(`ui/src/formats.sur`, `tests/formats_test.sur`): tables copied by hand from CLDR for eleven
languages, built in rather than generated for the languages an app names, as the design
asked; `DateField` starts on the region's first day. Then layout from the right: one flag
(`node.fromRight`) and one place in `layout.sur` mirror every child, and the widgets that point
a way turn (`tests/mirror_test.sur`); `Hscroll`, menus and `Drawing` are not mirrored yet.
Then the caret in one-line fields by the bidi order (`tests/caret_test.sur`), and
`examples/helpdesk-mobile` in English, Indonesian and Arabic (`assets/texts/`, its
`tests/languages_test.sur`); the gallery's System screen switches to Arabic. Then `Hscroll`, `Hlist` and menus from the right (`node.acrossShift`). Then the caret in multi-line fields, line by line. After 1.0, begun (W10): Devanagari, glyph for glyph as `hb-shape` for 120 texts (`tests/indic_test.sur`), and bidi across the spans of `RichText`. **Still open:** the done-when boxes, which need a
phone (the language changed in the system's settings), eyes on the mirrored gallery, and a
native reader.

**Done when.**
- [ ] `helpdesk-mobile` runs in English, Indonesian and Arabic, and changes when the system's language does.
- [ ] The gallery mirrored: no text over an icon, no arrow the wrong way.
- [ ] A native reader has looked at the Arabic screens.
