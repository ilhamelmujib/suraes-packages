# ide

An editor for suraes projects, written in suraes with [ui](../../ui). It is a Mac app; it also compiles for
Linux and Windows, where it has not been tried yet.

```sh
cd examples/ide
suraes run -- ~/my-project      # without a folder: the last one
suraes app macos                # an app to keep, in build/
suraes test
```

It needs `suraes` on the machine: `$SURAES`, or the one in `~/.suraes/bin`, Homebrew or `/usr/local/bin`.
Completion, uses and rename need a suraes of 2026-12-26 or later (its `suraes lsp` answers them); with an older one
the rest works.

## What it does

- **Files save themselves**, about a second after the last key, and at once when you go to another app, close a
  file, run the project or quit. You are asked only when a file cannot be saved, or when another program
  changed it too: nothing of either is written over without your word. Command-S also tidies the file up
  (`suraes fmt`).
- **Knows the language**, through `suraes lsp`: errors while you type, completion, what a name is (rest the pointer on
  it), its definition (F12 or Command-click), its uses (Shift-F12), and a new name everywhere (F2).
- **Runs the project**: Command-R runs, Command-U tests, Shift-Command-B builds. A place named in the output is a link.
- **Finds**: a file (Command-P), a command (Shift-Command-P), words in the file (Command-F) or in all of them
  (Shift-Command-F).
- Makes, renames, moves and trashes files (right click in the tree), and opens each project as you left it.

Not there: Git, a terminal, a debugger, a live preview, word wrap, folding, two files side by side.

## How it is made

| Folder | What is in it |
|---|---|
| `src/domain/` | What only computes: matching names, places in a text, paths |
| `src/data/` | The disk, the language server and the tools as child processes, what is remembered |
| `src/workbench/` | The one screen: `contract` (state, intents, effects), `reducer` (pure), `store` (does the effects), `view` and `components/` |

The texts are not in the state: an editor's buffer is changed in place, and `workbench/documents.sur` keeps those.
The tests drive the whole workbench without a window, with a real language server, on a project in a temporary
folder.
