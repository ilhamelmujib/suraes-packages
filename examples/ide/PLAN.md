# Plan: run on every platform, with hot reload

Written on 27 December 2026. The IDE starts the app on Android, iOS, the web and a desktop from one button, and each
save shows in the running app with its state kept.

## What there is

`suraes app` (the tool in [`ui/tools/app`](../../ui/tools/app/README.md)) does most of it on the command line. The IDE uses
none of it but the preview.

| Where | Runs | Hot reload | Missing |
|---|---|---|---|
| Preview in the IDE | yes, on a Mac | yes, state kept | Linux, Windows |
| macOS window | `app run` | `app dev` | the window outlives a killed `app dev` |
| iOS simulator | `app ios run` | `app ios dev` | only simulators named `suraes-*` |
| iPhone | `app ios --device` builds | not possible: iOS runs only signed code | install and launch |
| Android, emulator or phone | `app android run` | `app android dev` | |
| Web | `app web run` | **none** | build at a save, reload, keep the state |
| Linux | `app linux` builds; `app run` on Linux | **none** | a host that loads the code |
| Windows | `app windows` builds; `app run` on Windows | **none** | the same |

A Mac builds for all of them but cannot run the Linux and Windows apps: those run where the IDE runs, or on another machine
later.

## Stages

Each stage is of use by itself. Order: what already works on the command line comes first.

**1. A device to choose, and Run.** The tab bar gets a menu by the Run button: this computer, each simulator, each emulator
and phone, the browser. The list comes from a new `suraes app devices --json`, so that it is one list for the IDE and for
people. Run then does `app … dev` for that device. *Done when* an app opens on a simulator, an emulator, in a Mac window and
in a browser from the IDE, and Stop ends it.

**2. Reload that says how it goes.** `app … dev` prints for people. It gets the same lines as the preview (`starting`,
`building`, `ready MS`, `broken "WHY"`), and ends when its stdin does, with the window or the app it started. The IDE shows
the state by the device's name, puts what is wrong in *Problems*, and keeps what each device writes in a list of its own. It also gets "Reload" and "Start Again". *Done when* a save with
a mistake leaves the app as it was and the next good one goes on, on all three.

**3. The web.** `app web dev`: builds the module at a save and tells the page, which loads the new module. The state is carried
over as the native hosts do it: by the names of variables and the order of signals. The first step is a reload that comes back
to the same screen; the second keeps the state. *Risk:* the whole module is built each time, as wasm has no library to load
beside it. To be measured before the second step is promised.

**4. Several at once.** One build of the code goes to each device that runs, so a phone, a tablet and the browser show the same
save. *Done when* two devices take one save.

**5. An iPhone.** Install and launch with `devicectl`, and at a save build, install and start again on the screen it was on.
This is not hot reload, and the IDE says so. It needs an Apple signing identity on the machine.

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

1. **History of a file without Git.** The IDE saves by itself, so there has to be a way back that is not a commit: a copy at
   each pause, and before a rename or a revert (IntelliJ).
2. **Run beside each `@test` and `main`**, with the line that failed marked, and the types the compiler found shown in the
   text (VS Code, Zed).
3. **Stages 1 to 3 above**, and a tool to press something in the running app and come to its line (Flutter).
4. **Many places in one text to edit**: uses, search results and changes, each with a few lines around it (Zed).
5. **Staging part of a file, stashes, several terminals.**
6. **An agent of the user's choice beside the text**, over the Agent Client Protocol: its changes are taken or refused one by one, and
   it works in a worktree of its own. It is given what the IDE knows: errors, uses, tests, a picture of the preview (Zed,
   Xcode). Off until it is turned on.
7. **Selecting by structure** and a few refactorings, from the parser (Helix, IntelliJ).
8. **A debugger**: first points that write a value without stopping, then stepping.

Not planned: a main window built around agents, extensions that run inside the IDE, the extension interface of VS Code, editing
together over the network.
