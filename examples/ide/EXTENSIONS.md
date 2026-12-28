# Extensions

An extension adds languages, themes, snippets and commands to Surinity, the IDE of this folder. It is a folder with one file, `extension.json`;
[`extensions/starter`](extensions/starter/extension.json) has one of each.

**To use one:** *File > Extensions…* (Shift-Command-X), *Install from a Folder…*, then turn it on in the list. It is copied to
`~/Library/Application Support/Surinity/extensions`. To write one, change it there: the list reads the folder each
time it opens.

**What it may do.** Nothing of an extension runs inside the IDE. Its commands are programs of your machine, run with your
rights, so an extension is off until you turn it on, and the list shows what it runs. When any file in its folder changes, it is off again,
and its commands do not run. Read its scripts before you turn it on. A folder may have up to 500 files and 20 MB.

## What is in the file

| Key | What it is |
|---|---|
| `name`, `about` | What it is called, and what for. `name` is needed |
| `languages` | How files are coloured: `name`, `ends` (`[".py"]`), `words` (the keywords), `lineComment`, `commentStart` and `commentEnd`, `quotes` (each character is one), `longQuote`. It comes before the IDE's own for those files |
| `themes` | `name` and `colors`: a colour, or one for light and one for dark (`"#ffffff\|#101010"`), for `background`, `bar` (behind the files, the tabs and the panels), `surface`, `text`, `muted`, `faint`, `border`, `divider`, `danger`, `success`, `warning`, `codeKeyword`, `codeType`, `codeFunction`, `codeString`, `codeNumber`, `codeComment`. What is left out stays as it is. A theme is chosen in the command palette (Shift-Command-P) |
| `snippets` | `prefix` and Tab write `body`. Tab goes through its places to fill in: `$1`, `${2:words}` and on, then `$0` (without it, the end). Places with the same number are written together, a tab is one step of indentation, and `\\$1` in the file is no place. `ends` says for which files; without it, all |
| `commands` | A program to run from the command palette, or with `keys` (`"ctrl+alt+s"`; the IDE's own keys come first) |

A command has:

| Key | What it is |
|---|---|
| `title` | Its name in the command palette |
| `run` | The program and its arguments. No shell reads them. `./x` is in the extension's folder |
| `input` | What it reads: `selection` (all of the text if nothing is selected; the usual), `file` (all of it) or `none` |
| `output` | Where what it writes goes: `replace` what it read (the usual), `insert` at the caret, or `panel` |

It runs in the project's folder with `IDE_ROOT`, `IDE_FILE`, `IDE_LINE` (from 1) and `IDE_EXTENSION` (its own folder) set, for at
most 30 seconds. If it ends with another code than 0, the text stays as it is and the first line of its errors is shown. One
undo takes back what it changed.

Not there: a language server of an extension, panels of its own, and a place to find others' extensions.
