# terminal

For programs that people use in a terminal: colours, questions, tables, and a sign that work goes on. All of it is quiet
where nobody looks.

```sh
suraes add terminal             # writes terminal = "0.1" in suraes.toml
```

```suraes
import pkg.terminal.*

let name = ask("Name of the project", default: "shop")?
let kind = choose("What is it?", ["app", "server", "package"])?
let parts = several("What else?", ["tests", "documentation", "CI"], chosen: ["tests"])?

if confirm("Make it here?", default: true)? {
    let work = spinner("Writing the files")
    make(name, kind, parts)
    work.done("{name.bold()} is ready")
}
```

[examples/start.sur](examples/start.sur) is this program in full.

## Colours

`"Ready".green()`, `"3 files".dim()`, `.bold()`, `.underline()`, and any other with `.styled(.hex("#9fbab4"))` or
`.styled(.inverse)`. A coloured word inside a coloured line does not end the colour of the line.

The text stays as it is when the output goes to a file or another program, when `NO_COLOR` is set, and when `TERM` is
`dumb`. `FORCE_COLOR=1` asks for colours anyway, in the log of a CI for example. `hasColor()` tells which it is.

`text.cells()` is the room that text takes: two cells for `漢` and `🎉`, none for a colour. `text.plain()` takes out colours
and all other codes. **Use it for text that others wrote**: a file name with such codes can hide what you print.

## Questions

| | |
|---|---|
| `ask("Port", check: { … })` | A line of text. `check` says what is wrong, and it is asked again. |
| `secret("Password")` | The same, with `•` for each letter. |
| `confirm("Delete 3 files?")` | Yes or no; Enter alone is `default`, which is no. |
| `choose("User", users, name: { it.email })` | One of them: with the arrow keys, or by typing a part of its name. |
| `several("Parts", parts, chosen: [])` | Some of them: the space bar takes one or leaves it. |

Each fails with `.stopped` when the person presses Ctrl-C, and the terminal is as before. A program usually ends then,
without a word: `process.exit(130)`.

When a script gives the answers, the same questions read lines, and lists are answered by number or name:
`printf 'shop\nserver\n1,3\ny\n' | start`. When there are no more lines, the answer is `default`; without one it is the error
`.ended`. Questions are written to stderr, so `start > made.txt` still asks.

## Tables

```suraes
var files = table(["File", "Size"], right: ["Size"])
files.add(["report.pdf", "1.2 MB"])
files.print()
```

Where the terminal is too narrow, the widest columns give way and their text goes on in the next line; nothing is cut off.
In a file the table has its full width. `files.text(width: 60)` gives it as text.

## Work that goes on

`spinner("Fetching")` turns beside its text until `done`, `failed` or `clear`. `say` changes the text, and `log` writes a
line above it. In a log there is only the last line. When you can count the work, `std.progress` shows how much is left.

## What it does not do

- Programs that take the whole screen.
- Single keys on Windows: there, questions are answered by the line, and **a password is seen while it is typed**.
- Give the terminal back when the program is killed from outside in the middle of a question; `reset` does it then.
- Follow a change of the width while a question is open.
