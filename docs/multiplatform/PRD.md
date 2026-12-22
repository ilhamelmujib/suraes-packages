# suraes multiplatform: product requirements for a release

Status: draft for the owner's decisions (section 9). Facts checked on 22 December 2026 against
commit `c045060` of this repository.

This document says what has to be true before the `ui` package can be called ready to ship
apps with, what is true today, and the work in between. It is written for whoever picks up a
piece of that work without having seen the project before, an AI agent included.

| File | Read it for |
|---|---|
| **PRD.md** (this one) | the goal, the rules, the state today, the release gates, the open decisions, how to work here |
| [work-packages.md](work-packages.md) | the work itself: one block per package, with scope, design and acceptance criteria |
| [benchmarks.md](benchmarks.md) | what was measured, how to repeat it, and the performance targets |
| [evidence.md](evidence.md) | store rules and competitors, with a source and a date for each claim |
| [../../ui/ROADMAP.md](../../ui/ROADMAP.md) | the widget catalog, and waves W1 to W9 |

**To start on a task:** read sections 2, 3 and 10 here, then the block of your package in
[work-packages.md](work-packages.md). Nothing else is required first.

## 1. The goal

> A developer writes one suraes project and publishes it on the App Store and on Google Play,
> without writing Swift, Kotlin or Java, and can tell when the app crashes at a user's.

Today a developer can write that app and see it run on a simulator, an emulator and a Mac. They
cannot yet publish it: section 4 lists what stops them.

**Users, in order.**

1. A suraes developer who has a backend in suraes and needs the phone app for it.
2. An AI agent building that app: it needs a loop of edit, reload, look and tap that it can
   trust, and errors it can read.
3. A developer comparing suraes with Flutter, Compose Multiplatform and React Native.

**Not goals for 1.0.**

- Embedding platform views: a web view, a map, a video player, SwiftUI or Compose views.
- Copying Material and Cupertino. There is one design, with each platform's habits where they
  matter (back, keyboard, text selection).
- Updating code over the air. App Store guideline 2.5.2 forbids downloaded code that changes
  features, and iOS runs only signed code.
- Home screen widgets, watch and TV apps, games.

## 2. Rules that do not bend

1. **suraes only.** No Swift, Kotlin or Java source, and no platform widgets. The system is
   reached through C, the Objective-C runtime and JNI. Invisible bridge views are allowed where
   the system needs one (a hidden text view for the keyboard, proxies for TalkBack).
2. **suraes draws every pixel.** A feature that would need a platform view is out of scope.
3. **A number is measured or it is not written.** Say on what, when and how. Label a
   competitor's own figure as published by them.
4. **"Done" names where it was tried.** Use the four levels of section 3. Compiling for a phone
   is not the same as running on one.
5. **No secret in the repository, a log or a process list.** Keystore passwords and signing keys
   come from the environment or the Keychain.

## 3. Where things stand

Four levels of evidence, used in all these documents:

| Level | Means |
|---|---|
| **written** | the code exists and compiles for the platform |
| **headless** | tests cover it with no window and no system (`suraes test`) |
| **simulated** | run on the iOS simulator, an Android emulator or by hand on a Mac |
| **device** | run on a real phone |

### By platform

| Platform | Highest level | What that covers | What is missing |
|---|---|---|---|
| iOS | simulated; one device run | Simulator: the base app, themes, safe areas, secure storage, hot reload. Device: see the note below | everything since W6; every phone service (camera, notifications, biometrics, ...) on hardware |
| Android | simulated | Emulators with API 34 and 36: the base app, edge to edge, keyboard, themes, hot reload | any real phone; everything since W6; phone services |
| macOS | simulated | the base app and W1 to W5 by hand; `app macos` writes a universal `.app` and a disk image (22 December 2026, ad hoc signed) | W6 and W7 by hand; Developer ID signing, notarization, and opening it on a Mac that never had suraes |
| Linux, Windows | none | the compiler has targets for both; `ui.run` prints "no screen on this platform yet" | a window, input, text, accessibility |
| Web | none | the compiler makes `wasm32-wasi` programs | a canvas, input, accessibility |

**A contradiction to settle.** The project's notes record a run on an iPhone 11 on 20 December
2026 (tap to frame 3.4 to 4.6 ms median, scrolling p95 5.1 ms). `ui/README.md` says the package
was "not yet tried on real phones", and the packager's README says signing for a device is
untested. Treat it as one run of an early build, and nothing since. WP-04 replaces it.

### By area

| Area | Level | Note |
|---|---|---|
| Widgets (the catalog, 96 rows) | headless, mostly simulated | complete against the roadmap's list |
| Text: shaping, Arabic and Hebrew, emoji, app fonts | headless | Arabic matches HarfBuzz glyph for glyph; no Indic scripts |
| Gestures, selection, drag and drop | headless | selection, sheet dragging and drag and drop never touched by a finger |
| Phone services (phase 2 of the roadmap) | written | "to be run on the phones" in the roadmap |
| Accessibility | simulated in part | VoiceOver, TalkBack and macOS trees exist; no full pass with a screen reader |
| Packaging for the stores | written in part | section 4 |
| Crash reports | none | |
| CI for mobile targets | none | the workflow runs on Ubuntu only |

## 4. What stops a release today

Found by reading and running the packager, not from the roadmap (which lists none of them).

| # | Blocker | Evidence | Package |
|---|---|---|---|
| 1 | ~~**Files in `assets/` never reach a phone.**~~ Packaged since 22 December (headless check of the `.app` and the APK); still to be seen on a simulator and an emulator | the packager copied nothing from `assets/` | WP-01 |
| 2 | **Back leaves the app on Android 16.** With target SDK 36 the system takes the back key before native code sees it. The manifest opts out since 22 December; not yet seen on an emulator | AOSP `ViewRootImpl.NativePreImeInputStage`; our only handling is key code 4 in `ui/src/android.sur` | WP-02 |
| 3 | **Hot reload takes 8 s, not under one.** Each save compiles the whole `ui` package again | measured, median 8.1 s, quiet machine | WP-03 |
| 4 | **There is no way to the App Store.** No `.ipa`, no 1024 px icon or asset catalog, no privacy manifest, no upload step | `buildIos` in `ui/tools/app/src/main.sur` | WP-06 |
| 5 | **The Play bundle has never been built.** `bundletool` was not installed where it was written | the packager's README | WP-07 |
| 6 | **A crash at a user's is invisible** | no crash handling in `ui/src` | WP-08 |
| 7 | **No recent build has run on a real phone** | section 3 | WP-04 |

Already right, so do not redo them: the scene life cycle that iOS 27 requires, a launch screen
key, 16 KB page alignment (checked statically), target SDK 36, edge to edge, and no API on
Apple's "required reason" list among the C functions the iOS build imports.

## 5. Where suraes stands against the others

Details and sources are in [evidence.md](evidence.md).

| | suraes today | Flutter 3.50 | Compose Multiplatform 1.13 | React Native 0.89, Expo 58 |
|---|---|---|---|---|
| Path to both stores | no | yes | yes | yes, and hosted builds (EAS) |
| Second language for a platform API | never | none needed for much of it: ffigen and jnigen; otherwise Swift, Kotlin | Swift for what Kotlin cannot reach | Swift, Kotlin |
| Hot reload | 8 s; iOS simulator, Android, macOS | stateful, on devices | desktop target | Fast Refresh |
| An AI agent can drive the app | yes, `app mcp` | yes | yes, experimental, desktop | yes, experimental |
| Desktop | macOS, no installer | Windows, macOS, Linux | Windows, macOS, Linux | Windows, macOS (separate projects) |
| Web | no | yes | yes | yes |
| Crash reports | no | services' SDKs | services' SDKs | Expo Observe, services |
| One typed API from server to app | yes | in progress | possible with Kotlin servers | possible with TypeScript servers |

**What to lead with:** no second language, a small app, a typed API from the database to the
screen, and an agent that can drive it. **What not to claim yet:** hot reload "well under a
second", an APK of 2.2 MB, or being faster than anyone on a phone. The first two are wrong today
([benchmarks.md](benchmarks.md)); the third was measured on a simulator and an emulator only.

## 6. The release gates

A gate is passed when every line is true and each has a link to its proof (a log, a build, a
test). A line that cannot be met is changed here with the owner's agreement, not skipped.

### Alpha: a developer can trust the loop

- [ ] An app with an image and a font in `assets/` shows both on the iOS simulator and the Android emulator (WP-01).
- [ ] Back closes the keyboard, then a dialog, then a screen, then the app, on an Android 16 emulator, by gesture and by button (WP-02).
- [ ] Median hot reload of the todo example is 2 s or less on the reference machine (WP-03).
- [ ] `gallery` and `helpdesk-mobile` ran through the [device script](work-packages.md#the-device-script) on one real iPhone and one real Android phone; each failure has an issue (WP-04).
- [x] `ui/README.md` and `ui/ROADMAP.md` state only current, measured facts (WP-05).

### Beta: a developer can ship to testers

- [ ] One command each makes an `.ipa` that TestFlight accepts and an `.aab` that Play's internal testing accepts (WP-06, WP-07).
- [ ] A forced crash on each platform arrives as a report with suraes function names (WP-08).
- [ ] CI builds and tests macOS, iOS and Android on each push, and fails when a size or speed gate is broken (WP-10, WP-11).
- [ ] The accessibility script passes with VoiceOver and TalkBack on real phones (WP-12).
- [ ] The app keeps its state and layout through rotation, split screen and being resized (WP-13).
- [ ] No open bug that loses data, crashes, or blocks a screen in the device script.

### 1.0: a stranger can depend on it

- [ ] One real app built with it is live in both stores, for 28 days, under Play's thresholds: user-perceived crash rate below 1.09%, ANR rate below 0.47%.
- [ ] The performance targets of [benchmarks.md](benchmarks.md#targets) hold on the two reference phones.
- [ ] The public API is frozen under the policy of WP-16, and a deprecated name still works for one minor version.
- [ ] A person who has never used suraes publishes a test build by following the documentation alone.
- [ ] W7 is complete, and the parts of W8 and W9 marked for 1.0 in [work-packages.md](work-packages.md).
- [ ] macOS: a signed, notarized `.dmg` opens on a Mac that never saw the project (WP-15), if decision 1 keeps macOS in 1.0.

## 7. The order of work

```
WP-01 assets ─┐
WP-02 back  ──┼─► WP-04 device session ─► WP-06 App Store ─┐
WP-03 reload ─┘         │                 WP-07 Play       ├─► beta ─► WP-16 API freeze ─► 1.0
WP-05 true docs         ├─► WP-12 accessibility            │          WP-15 macOS
                        ├─► WP-13 resizing, life cycle     │
WP-10 CI ─► WP-11 gates ┘   WP-08 crashes ─────────────────┘
W7, W8, W9 (features): in parallel, never ahead of an open alpha item
```

**Why features come second.** suraes already has more widgets than a first app needs. Nobody
can publish with it. Each feature added before WP-04 is one more thing never touched by a finger.

## 8. Risks

| Risk | Likelihood | Effect | What to do |
|---|---|---|---|
| The device session finds problems in touch, keyboard or scrolling that the headless tests cannot see | high | weeks of fixes | do WP-04 before more gestures are written |
| Fast reload needs separate compilation, a large compiler change | high | the main promise stays unmet | WP-03 has a cheaper first step: compile `ui` once, the app against it |
| Android scrolling stays behind Compose because each frame is copied from the CPU | medium | the comparison is lost on one row | WP-11 measures on a phone first; only then a GPU path |
| A store rejects an app made without Xcode or Gradle for a reason nobody foresaw | medium | beta slips | upload a trivial app in the first days of WP-06 and WP-07 |
| Some Android APIs need a Java subclass (push, a delayed notification) | certain | those features stay out | decision 4 |
| One maintainer, one machine | high | everything waits | documents like these, CI, small packages |
| Store rules change | certain | a deadline is missed | re-check [evidence.md](evidence.md) at every release and each quarter |

## 9. Decisions for the owner

Work that depends on one of these stops until it is answered.

| # | Question | Recommendation | Blocks |
|---|---|---|---|
| 1 | Which platforms are in 1.0? | iOS and Android. macOS as a preview. Linux, Windows and web after 1.0 | WP-15, WP-19, WP-20 |
| 2 | When does the device session happen, and on which phones? | Now, before more touch work. One iPhone that is at least three years old and one mid-range Android phone with 120 Hz, not flagships | WP-04, and every gate |
| 3 | Which store accounts are used? | An organization account on Play if there is a legal entity: a personal account made after 13 November 2023 needs 12 testers for 14 days first | WP-06, WP-07 |
| 4 | May the packager generate a small dex for APIs that only call back into Java (push, live location)? | Yes, generated by suraes and off by default. The owner has allowed this for accessibility only so far | WP-18 |
| 5 | Where do crash reports go? | To an address the app's developer sets; no suraes service, nothing sent by default | WP-08 |
| 6 | Who does the reload speed and the library size? | The compiler sessions, with WP-03 first: both are compiler changes | WP-03, WP-09 |
| 7 | Which app is the one that goes live? | A small one with no server to run, so that a review does not depend on a backend. `helpdesk-mobile` second | 1.0 |

## 10. How to work here

**Repositories.** `suraes-packages` (this one) holds `ui` and the other packages; `suraes` holds
the compiler. `ui` needs suraes 0.7 or later, which is not released yet: build the compiler from
its `main`, and set `SURAES` to the result.

```sh
cd ui
export SURAES=/path/to/suraes
$SURAES fmt --check                       # formatting
$SURAES test tests/fonts_test.sur         # one file; there are 40, each a program of its own
ls tests/*_test.sur | xargs -P 4 -n 1 $SURAES test    # all of them, 4 at a time
(cd tools/app && $SURAES test && $SURAES build)       # the packager
```

Before a commit that touches `ui`, also build it as an app would use it. Some errors only show
when `ui` is a dependency:

```sh
tools/app/build/app ios --sim --project ../examples/helpdesk-mobile
tools/app/build/app android --project ../examples/helpdesk-mobile
```

**Where things are.**

| To change | Look in `ui/src/` |
|---|---|
| the public API | `lib.sur` |
| layout, painting, what is repainted | `layout.sur`, `paint.sur`, `damage.sur` |
| touch, focus, scrolling, modals, selection | `screen.sur` (class `Ui`) |
| text | `font.sur`, `fonts.sur`, `shape.sur`, `bidi.sur`, `raster.sur` |
| a platform | `ios.sur`, `iostext.sur`; `android*.sur`, `jni.sur`; `macos.sur`; `objc.sur` |
| the packager | `ui/tools/app/src/main.sur` (steps), `appcore/gen.sur` (manifests), `appcore/config.sur` |

**Rules of the house.**

- Work on `main`. Commit only your own paths; other sessions may have files open.
- English everywhere in the repository.
- Tests run without a window. Do not start a simulator, an emulator or a phone unless the
  package says so and the owner has agreed.
- Never touch the real login Keychain, the real `~/Library` or the system's appearance. Run a test
  app with `HOME` set to a temporary folder, and `clipboard.useOwnClipboard()` in tests.
- Every fix comes with a test that fails without it. Try it: remove the fix and watch the test fail.
- Write in `ui/CHANGELOG.md` what was **not** checked, and on which platform.
- A bug in the compiler goes to the compiler's session as a small program that shows it. Do not
  work around it silently.

**Traps that have cost time before.**

- After changing a signal in a test, call `u.update()` before `u.prepare()`, or nothing is
  rebuilt and a repaint test passes for the wrong reason.
- Anything painted outside the tree (menus, grips, a dragged card) must record its old place in
  `Ui.noteShown`, or it leaves a trace.
- `screen.sur` cannot import anything that reaches `android.sur`: it makes a cycle.
- A dialog that is closing stays in the tree for its animation. Look for live nodes in the tree
  and the modals.
- `select`, `keep`, `loop` and `par` are words of the language; `Drop` is a protocol of `std`.

## 11. Keeping this true

These documents are wrong as soon as something ships. Whoever finishes a package ticks its gate,
updates sections 3 and 4, and gives the date and the proof. If the code and this document
disagree, the code is right: fix the document in the same commit.
