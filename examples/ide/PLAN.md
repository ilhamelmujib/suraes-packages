# Plan: run on every platform, with hot reload

Written on 27 December 2026. Surinity, the IDE of this folder, starts the app on Android, iOS, the web and a desktop from
one button, and each save shows in the running app with its state kept.

## What there is

`suraes app` (the tool in [`ui/tools/app`](../../ui/tools/app/README.md)) does most of it on the command line. The IDE uses
it for the preview and for Run.

| Where | Runs | Hot reload | Missing |
|---|---|---|---|
| Preview in the IDE | yes, on a Mac | yes, state kept | Linux, Windows |
| macOS window | `app run` | `app dev` | |
| iOS simulator | `app ios run` | `app ios dev` | only simulators named `suraes-*` |
| iPhone | `app ios run --device` | not possible: iOS runs only signed code; `app ios dev --device` starts it again at a save | keep the state |
| Android, emulator or phone | `app android run` | `app android dev` | |
| Web | `app web run` | `app web dev`: the page loads again, state kept | |
| Linux | `app linux` builds; `app run` on Linux | **none** | a host that loads the code |
| Windows | `app windows` builds; `app run` on Windows | **none** | the same |

A Mac builds for all of them but cannot run the Linux and Windows apps: those run where the IDE runs, or on another machine
later.

## Stages

Each stage is of use by itself. Order: what already works on the command line comes first.

**1. A device to choose, and Run.** Written on 27 December 2026. Beside the Run button (or Shift-Command-R) is the list of
this computer, each simulator, each emulator and phone, and the browser; it comes from `suraes app devices --json`. Run then
does `suraes app … dev --lines` there, and Stop ends the app too. Tried from the IDE in a window on a Mac. *Left:* a first run on a
simulator, an emulator and a phone, and the time each takes to start.

**2. Reload that says how it goes.** Written on 27 December 2026. With `--lines` the tool says `starting`, `building`,
`ready MS`, `broken "WHY"` and `at URL`, and ends the app when its stdin is closed. The status bar shows this by the device's
name. A save with a mistake leaves the app as it was. The tests of the project can
run while the app does. "Start Again" ends the app where
it runs and starts it with nothing kept.

**3. The web.** The first step was written on 27 December 2026: `app web dev` builds the module at a save, and the page loads
itself again at the screen it was on (its address says which). Tried in Chromium without a window. The module is made whole, as
wasm has no library to load beside it, but the compiler keeps the code of what did not change: for an app of one line, a build
after an edit went from 5.0 to 1.7 seconds. Most of what is left is reading and checking the program. What the app
holds is carried over as the native hosts do it, by the names of variables and the order of signals: as text, so only plain values
(numbers, texts, lists, maps, structs, enums). An object of a class or a function starts anew. The screens and the tab that were open
are opened again. *Needs* a `suraes` with `unsafe.kept_text`.

**4. Several at once.** Written on 27 December 2026. A button at the end of a device's row adds it to those that Run uses, and
while the app runs, adding or taking away a device starts or ends it there. Each save goes to all of them. The *App* panel
has what each says. Every device builds for itself, as most are different targets; two of one target share the kept code, if not the
build. *Left:* a run on real devices: so far a script stood in for them in the tests.

**5. An iPhone.** Written on 27 December 2026, and not yet run on one. iPhones paired with the Mac are in the list of devices,
with what is missing when one cannot be used. At a save `app ios dev --device` builds, signs, installs and starts the app again
from its beginning. This is not hot reload, and the list says so. It needs an Apple signing identity and a profile on the machine.
*Left:* the first run on a real one, and the state, which could be carried as text like that of the web.

**6. Linux and Windows.** The dev host for both, on their own machines, and the IDE itself checked there by hand. *Needs* a
Linux and a Windows machine.

## Targets

| | Now | Goal |
|---|---|---|
| From a save to the new code in the app (todo example) | 1.8 s median (23 December 2026) | under 1 s |
| A save that does not build | the app stays | the same, everywhere |
| Start on a booted simulator or emulator, host already built | not measured | to be measured in stage 1 |

The way under a second goes through the compiler's front end (loading, type checks and lowering take most of a small rebuild),
not through the IDE.

## The editor itself, next

From a look at other editors in December 2026, by worth against work. Whose idea it is stands behind each.

1. **History of a file without Git** (IntelliJ): done on 27 December 2026. A rename is taken back in every file at once since 28 December.
2. **Run beside each `@test` and `main`** (VS Code): done on 27 December 2026. The line where
   a test failed is marked in the text; since 28 December why, and the types of the variables in it, stand beside it (Zed).
3. **Stages 1 to 3 above**, and a tool to press something in the running app and come to its line (Flutter): written for the preview on
   27 December 2026. The caret in code frames its view in the preview. Since
   28 December a press finds code in an app that runs in a window, in the browser, on a simulator or on a phone too, and the
   caret frames its view there. Left: a try on a phone and a simulator.
4. **Many places in one text to edit** (Zed): written on 27 December 2026, for what was found, uses, problems and changes; on
   28 December with more lines around a place at a press, and names offered, underlines and what is under the pointer as in a file.
5. **Staging part of a file, stashes, several terminals**: written on 27 December 2026.
6. **An agent of the user's choice beside the text**, over the Agent Client Protocol (Zed, Xcode): written on 27 December 2026. Its
   changes are taken or refused part by part, and it works in a worktree of its own. Off until it is turned on. On
   28 December: uses of a name and what was found, a picture of the preview when it is wanted, and going on with an old
   conversation, with agents that can. Left: a first run with each real agent.
7. **Selecting by structure** (Helix, IntelliJ): written on 27 December 2026, from brackets, strings and lines, so in every
   language. On 28 December: a selected value gets a name, and a name gives way to its value, and
   a selected part becomes a function of its own, with the types from the language server.
8. **A debugger**: written on 27 December 2026, over the Debug Adapter Protocol (`suraes dap`): stops, conditions, points that write, steps,
   variables of every function, panics. Apps on simulators, emulators and Android
   phones, and iPhones on a cable: written, not yet tried on one. In the browser too.

Not planned: a main window built around agents, extensions that run inside the IDE, the extension interface of VS Code, editing
together over the network.
