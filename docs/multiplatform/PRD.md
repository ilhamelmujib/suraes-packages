# suraes multiplatform: product requirements for a release

| | |
|---|---|
| **Status** | draft: waiting for the owner's decisions (section 9) |
| **Version** | 1.3 (history in section 13) |
| **Facts checked** | 22 December 2026, against commit `b099f74`; WP-06, 07, 08 and 10 on 23 December |
| **Owner** | the maintainer of `suraes-packages` |
| **Next review** | when a gate line is ticked, at each release, and by 22 March 2027 at the latest |
| **Template** | made from [docs/templates/prd](../templates/prd/README.md); this PRD is the template's worked example |

This document says what has to be true before the `ui` package can be called ready to ship
apps with, what is true today, and the work in between. It is written for whoever picks up a
piece of that work without having seen the project before, an AI agent included.

| File | Read it for |
|---|---|
| **PRD.md** (this one) | the goal, the rules, the state today, the release gates, the open decisions, how to work here |
| [work-packages.md](work-packages.md) | the work itself: one block per package, with scope, design and acceptance criteria |
| [benchmarks.md](benchmarks.md) | what was measured, how to repeat it, and the performance targets |
| [release-guide.md](release-guide.md) | for an app author: from no account to a test build in both stores |
| [evidence.md](evidence.md) | store rules and competitors, with a source and a date for each claim |
| [../../ui/ROADMAP.md](../../ui/ROADMAP.md) | the widget catalog, and waves W1 to W9 |

**To start on a task:** read sections 0, 2, 3 and 10 here, then the block of your package in
[work-packages.md](work-packages.md). Nothing else is required first.

## 0. At a glance

| Gate | Lines ticked | What holds it back |
|---|---|---|
| Alpha: a developer can trust the loop | 2 of 5 | no phone run yet (WP-04, decision 2); assets and back not yet seen on a simulator or an emulator |
| Beta: a developer can ship to testers | 0 of 6 | no upload to either store (decision 3), crash reports not tried on phones (WP-08), CI has no speed or size gate yet (WP-10, WP-11) |
| 1.0: a stranger can depend on it | 0 of 6 | everything above |

| Work packages | Count | Which |
|---|---|---|
| done | 1 | WP-05 |
| started | 13 | WP-01, 02, 06, 07, 08, 10, 11, 13, 14, 15, 16, 21, 22 |
| not started | 7 | WP-04, 09, 12, 17 to 20 |

**The next three steps**, in order:

1. The owner answers decisions 2 and 3: phones and store accounts unblock most of what is left.
2. WP-04: the device session, which also finishes WP-01 and WP-02.
3. WP-09: smaller libraries. This is compiler work and needs no phone.

## 1. The goal

> A developer writes one suraes project and publishes it on the App Store and on Google Play,
> without writing Swift, Kotlin or Java, and can tell when the app crashes at a user's.

Today a developer can write that app and see it run on a simulator, an emulator and a Mac. The
packager can now make an `.ipa` and a checked `.aab`. Neither has ever reached a store: section 4
lists what stops a release.

**Users, in order.**

1. A suraes developer who has a backend in suraes and needs the phone app for it.
2. An AI agent building that app: it needs a loop of edit, reload, look and tap that it can
   trust, and errors it can read.
3. A developer comparing suraes with Flutter, Compose Multiplatform and React Native.

**How we know it worked.** The 1.0 gate in section 6: a real app live in both stores for 28
days under Play's crash and ANR thresholds, and a newcomer publishing a test build from the
documentation alone.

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
   come from the environment or the Keychain, and reach tools through files only this user can
   read, never through an argument.

## 3. Where things stand

Four levels of evidence are used in all these documents:

| Level | Means |
|---|---|
| **written** | the code exists and compiles for the platform |
| **headless** | tests cover it with no window and no system (`suraes test`) |
| **simulated** | run on the iOS simulator, an Android emulator or by hand on a Mac |
| **device** | run on a real phone |

### By platform

| Platform | Highest level | What that covers | What is missing |
|---|---|---|---|
| iOS | simulated; one device run | Simulator: the base app, themes, safe areas, secure storage, hot reload. Device: see the note below | everything since W6; every phone service (camera, notifications, biometrics, ...) on hardware; an upload |
| Android | simulated | Emulators with API 34 and 36: the base app, edge to edge, keyboard, themes, hot reload | any real phone; everything since W6; phone services |
| macOS | simulated | the base app and W1 to W5 by hand; `app macos` writes a universal `.app` and a disk image, ad hoc signed; a minimized window counts as in the background | W6 and W7 by hand; Developer ID signing, notarization, and opening it on a Mac that never had suraes |
| Linux | simulated | a Wayland window on headless sway in a container (`ui/tools/linux/check.sh`, 25 checks): input, typing, clipboard, scale, dark mode | any real desktop (GNOME, KDE) or machine; an input method, AT-SPI, X11, packages; sound, camera, video |
| Windows | simulated | a Win32 window under Wine in a container (`ui/tools/windows/check.sh`, 25 checks): input, typing, clipboard, DPI, dark mode | Windows itself; an input method, UI Automation, touch, installers; sound, camera, video |
| Web | simulated | a canvas page in Playwright's Chromium, Firefox and WebKit (`ui/tools/web/check.sh`), frames equal to the native ones, a tree for screen readers with roles, states and shared focus checked against each engine's own accessibility tree, axe-core and keyboard-only runs (`tools/web/a11y.mjs`); needs JSPI | a phone browser, a real screen reader (VoiceOver, NVDA, TalkBack: a script is in `ui/web/README.md`); network from apps, storage that lasts, symbol and emoji fonts; sound, camera and video on a phone's browser and with real devices (the checks use fake ones, muted) |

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
| Life cycle and resizing | headless | `ui.OnLifecycle`, state kept through resizing; iOS from the scene delegate (WP-13) |
| Phone services (phase 2 of the roadmap) | written | "to be run on the phones" in the roadmap |
| Accessibility | simulated in part | VoiceOver, TalkBack and macOS trees exist; the web has a structured tree, shared focus, live regions, contrast and forced-colours themes, checked by machine in three browsers; no full pass with a screen reader on any platform |
| Packaging for the stores | written, headless | `.ipa`, privacy manifest, icon catalog, upload command (headless); the `.aab` built, checked and run on an emulator from its own APKs; nothing sent to a store (section 4) |
| Crash reports | simulated | `ui.onCrash` and `app symbolicate`; not on a phone (WP-08) |
| CI for mobile targets | in CI in part | `.ci/mobile.sh` passes on a Mac; in `.github/workflows/mobile.yml` the Android job passed, the macOS jobs waited for a machine (23 December 2026) |
| Speed and size gates | headless | `ui/bench/gate.sh` passes on a quiet Mac (23 December 2026); not in CI |
| Public API | written | 1,555 signatures in `ui/API.txt`, checked by `ui/tools/api.sh --check`; not yet read by the owner |

## 4. What stops a release today

Found by reading and running the packager, not from the roadmap (which lists none of them). A
struck-through blocker is fixed in the code and waits for the proof named after it.

| # | Blocker | Evidence | Package |
|---|---|---|---|
| 1 | ~~**Files in `assets/` never reach a phone.**~~ Packaged since 22 December (headless check of the `.app` and the APK); still to be seen on a simulator and an emulator | the packager copied nothing from `assets/` | WP-01 |
| 2 | **Back leaves the app on Android 16.** With target SDK 36 the system takes the back key before native code sees it. The manifest opts out since 22 December; not yet seen on an emulator | AOSP `ViewRootImpl.NativePreImeInputStage`; our only handling is key code 4 in `ui/src/android.sur` | WP-02 |
| 3 | ~~**Hot reload takes 8 s.**~~ 1.8 s since 23 December 2026 | measured, median of ten, quiet machine ([benchmarks.md](benchmarks.md#hot-reload)) | WP-03 |
| 4 | **Nothing has gone to the App Store.** Since 22 December `app ios archive` makes an `.ipa` (asset catalog through `actool`, privacy manifest, encryption key, store keys, distribution profile check) and `app ios upload` calls `altool`; neither has met App Store Connect | `archive` and `upload` in `ui/tools/app/src/main.sur`; no Apple account here | WP-06, decision 3 |
| 5 | **Nothing has gone to Google Play.** Since 23 December the `.aab` is built, passes bundletool and runs on an emulator | `ui/tools/aab-check.sh` | WP-07, decision 3 |
| 6 | **A crash at a user's is invisible** | solved 23 December 2026 with `ui.onCrash` (simulator and emulators); before that nothing in `ui/src` | WP-08 |
| 7 | **No recent build has run on a real phone** | section 3 | WP-04, decision 2 |

These are already right, so do not redo them:

- the scene life cycle that iOS 27 requires;
- a launch screen key;
- 16 KB page alignment, checked statically;
- target SDK 36;
- edge to edge;
- no API on Apple's "required reason" list among the C functions the iOS build imports. The packager now warns when one appears.

## 5. Where suraes stands against the others

Details and sources are in [evidence.md](evidence.md).

| | suraes today | Flutter 3.50 | Compose Multiplatform 1.13 | React Native 0.89, Expo 58 |
|---|---|---|---|---|
| Path to both stores | written, never used | yes | yes | yes, and hosted builds (EAS) |
| Second language for a platform API | never | none needed for much of it: ffigen and jnigen; otherwise Swift, Kotlin | Swift for what Kotlin cannot reach | Swift, Kotlin |
| Hot reload | 1.8 s (5.2 s at 60,000 lines); iOS simulator, Android, macOS | stateful, on devices | desktop target | Fast Refresh |
| An AI agent can drive the app | yes, `app mcp` | yes | yes, experimental, desktop | yes, experimental |
| Desktop | macOS, `.app` and `.dmg`, not notarized | Windows, macOS, Linux | Windows, macOS, Linux | Windows, macOS (separate projects) |
| Web | no | yes | yes | yes |
| Crash reports | no | services' SDKs | services' SDKs | Expo Observe, services |
| One typed API from server to app | yes | in progress | possible with Kotlin servers | possible with TypeScript servers |

**What to lead with:** no second language, a small app, a typed API from the database to the
screen, and an agent that can drive it.

**What not to claim yet:**

- hot reload "under a second": it takes 1.8 s ([benchmarks.md](benchmarks.md));
- an APK of 2.2 MB: wrong today ([benchmarks.md](benchmarks.md));
- a path to the stores: written but never used;
- being faster than anyone on a phone: measured on a simulator and an emulator only.

## 6. The release gates

A gate is passed when every line is true and each has a link to its proof (a log, a build, a
test). A line that cannot be met is changed here with the owner's agreement, not skipped. Tick a
line in the same commit as its proof, and write the date and the commit after it.

### Alpha: a developer can trust the loop

- [ ] An app with an image and a font in `assets/` shows both on the iOS simulator and the Android emulator (WP-01).
- [ ] Back closes the keyboard, then a dialog, then a screen, then the app, on an Android 16 emulator, by gesture and by button (WP-02).
- [x] Median hot reload of the todo example is 2 s or less on the reference machine (WP-03).
- [ ] `gallery` and `helpdesk-mobile` ran through the [device script](work-packages.md#the-device-script) on one real iPhone and one real Android phone; each failure has an issue (WP-04).
- [x] `ui/README.md` and `ui/ROADMAP.md` state only current, measured facts (WP-05). 22 December 2026.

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

**What can go on without the owner.** WP-09 (with the compiler session), WP-08's design and its
headless parts, WP-11 scope 4 (120 Hz, written and headless), WP-17, WP-21, WP-22. Everything else
waits for decision 2 or 3.

## 8. Risks

| Risk | Likelihood | Effect | What to do |
|---|---|---|---|
| The device session finds problems in touch, keyboard or scrolling that the headless tests cannot see | high | weeks of fixes | do WP-04 before more gestures are written |
| Reload grows with the app: 5.2 s at 60,000 lines, 16 s at 168,000, as nothing is kept between builds | high | large apps feel slow to work on | compile `ui` once and the app against it (WP-03, steps 3 and 4) |
| Android scrolling stays behind Compose because each frame is copied from the CPU | medium | the comparison is lost on one row | WP-11 measures on a phone first; only then a GPU path |
| A store rejects an app made without Xcode or Gradle for a reason nobody foresaw | medium | beta slips | upload a trivial app in the first days of WP-06 and WP-07; the archive code is written, so this is now the first step |
| Some Android APIs need a Java subclass (push, a delayed notification) | certain | those features stay out | decision 4 |
| Two AI agents change the same files at once | medium | lost or contradictory work | the rules in section 10, "Several agents" |
| One maintainer, one machine | high | everything waits | documents like these, CI, small packages |
| Store rules change | certain | a deadline is missed | re-check [evidence.md](evidence.md) at every release and each quarter |

## 9. Decisions for the owner

Work that depends on one of these stops until it is answered. When the owner answers, write the
answer and the date in the last column. Leave the question as it was, and update the packages
it blocks.

| # | Question | Recommendation | Blocks | Answer (date) |
|---|---|---|---|---|
| 1 | Which platforms are in 1.0? | iOS and Android. macOS as a preview. Linux, Windows and web after 1.0 | WP-15, WP-19, WP-20 | all six: iOS, Android, macOS, Linux, Windows and the web (the owner, 24 December 2026). The recommendation was not taken, so WP-15, WP-19 and WP-20 are 1.0 work and their gates apply to 1.0 |
| 2 | When does the device session happen, and on which phones? | Now, before more touch work. One iPhone that is at least three years old and one mid-range Android phone with 120 Hz, not flagships | WP-04, and every gate | open: device runs wait until the owner says so |
| 3 | Which store accounts are used? | An organization account on Play if there is a legal entity: a personal account made after 13 November 2023 needs 12 testers for 14 days first | WP-06, WP-07 | open |
| 4 | May the packager generate a small dex for APIs that only call back into Java (push, live location)? | Yes, generated by suraes and off by default | WP-18 | allowed for accessibility only, so far |
| 5 | Where do crash reports go? | To an address the app's developer sets; no suraes service, nothing sent by default | WP-08 | built as recommended: `ui.onCrash` gives the report to the app |
| 6 | Who does the reload speed and the library size? | The compiler sessions: WP-03 is done, WP-09 is next | WP-03, WP-09 | open |
| 7 | Which app is the one that goes live? | A small one with no server to run, so that a review does not depend on a backend. `helpdesk-mobile` second | 1.0 | open |

## 10. How to work here

**Repositories.** `suraes-packages` (this one) holds `ui` and the other packages; `suraes` holds
the compiler. `ui` needs suraes 0.7 or later, which is not released yet: build the compiler from
its `main`, and set `SURAES` to the result.

```sh
cd ui
export SURAES=/path/to/suraes
$SURAES fmt --check                       # formatting
$SURAES test tests/fonts_test.sur         # one file; there are 42, each a program of its own
ls tests/*_test.sur | xargs -P 4 -n 1 $SURAES test    # all of them, 4 at a time
(cd tools/app && $SURAES test && $SURAES build)       # the packager
tools/api.sh --check                      # the public API did not change by accident
```

Before a commit that touches `ui`, also build it as an app would use it, because some errors only
show when `ui` is a dependency. Android needs `ANDROID_HOME` if `HOME` is not your own:

```sh
tools/app/build/app ios --sim --project ../examples/helpdesk-mobile
tools/app/build/app android --project ../examples/helpdesk-mobile
```

**Where things are.**

| To change | Look in `ui/src/` |
|---|---|
| the public API | `lib.sur` (passes on the names of `foundation.sur` and `parts/`) |
| layout, painting, what is repainted | `layout.sur`, `paint.sur`, `damage.sur` |
| touch, focus, scrolling, modals, selection, life cycle | `screen.sur` (class `Ui`) |
| text | `font.sur`, `fonts.sur`, `shape.sur`, `bidi.sur`, `raster.sur` |
| files in `assets/` | `assets.sur` |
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

**Several agents.** More than one AI agent works on this project, sometimes on the same day.

1. **One package, one agent.** Before you start, set the package's status to `started (<who>,
   <date>)` in [work-packages.md](work-packages.md) and push that change on its own. If it
   already says started by someone else in the last day, pick another package.
2. **Look before you edit.** Run `git status` and `git log -5` first. Look at the change times of
   the files you will touch: a file changed in the last few minutes may be open in another session.
3. **Status travels with the code.** The commit that changes behavior also changes the package's
   status, its block, sections 0, 3 and 4 if they move, and `ui/CHANGELOG.md`.
4. **Say the level.** A status note names the evidence level of section 3 and what was **not**
   checked. "Done" without a level is read as "written".
5. **Review another agent's work as code, not as a report.** Run the checks yourself. A claim in
   a status note that you could not repeat is struck out, not kept.

**Traps that have cost time before.**

- After changing a signal in a test, call `u.update()` before `u.prepare()`, or nothing is
  rebuilt and a repaint test passes for the wrong reason.
- Anything painted outside the tree (menus, grips, a dragged card) must record its old place in
  `Ui.noteShown`, or it leaves a trace.
- `screen.sur` cannot import anything that reaches `android.sur`: it makes a cycle.
- A dialog that is closing stays in the tree for its animation. Look for live nodes in the tree
  and the modals.
- `select`, `keep`, `loop` and `par` are words of the language; `Drop` is a protocol of `std`.
- With scenes, UIKit never calls the app delegate's active and background methods: life cycle
  hooks go on the scene delegate.
- A doc comment belongs right above its declaration: a constant inserted between them takes
  the comment.

## 11. Keeping this true

These documents are wrong as soon as something ships. Whoever finishes a package ticks its gate,
updates sections 0, 3 and 4, and gives the date and the proof. If the code and this document
disagree, the code is right: fix the document in the same commit. Change "Facts checked" at the
top only after reading sections 3 and 4 against the code, not when you change one line.

## 12. Words used here

| Word | Means here |
|---|---|
| **package** (WP-nn) | one block of [work-packages.md](work-packages.md): a piece of work for one person or agent |
| **gate** | a list in section 6; passed when every line is true and has its proof |
| **level** | written, headless, simulated or device (section 3) |
| **the packager** | `ui/tools/app`, the `app` command that builds, signs and runs apps |
| **reference machine** | the Mac described in [benchmarks.md](benchmarks.md) |
| **reference phones** | the two phones of decision 2 |
| **device script** | the 20 steps in [WP-04](work-packages.md#the-device-script) |
| **the owner** | the maintainer, who answers section 9 and agrees to device runs |
| **W1 to W9** | the waves of features in `ui/ROADMAP.md` |

## 13. History of this document

| Version | Date | Commit | What changed |
|---|---|---|---|
| 1.0 | 22 December 2026 | `b3bc746` | first version |
| 1.1 | 22 December 2026 | `b8eac05`, `3505d6b` | a status for each package; WP-01, 02, 05, 10, 11, 13, 15, 16 updated |
| 1.2 | 22 December 2026 | `5f0e6db` | sections 0, 12, 13; an answer column for decisions; rules for several agents; WP-06 and WP-07 started; blockers 4 and 5 restated; made the worked example of the PRD template |
| 1.3 | 23 December 2026 | this commit | WP-06, 07, 08 and 10 brought up to date; [release-guide.md](release-guide.md) |
