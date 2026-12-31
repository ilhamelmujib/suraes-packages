# editor

A field for notes, posts, comments and messages, where the text looks as it will be read. For apps made with [`ui`](../ui/README.md).

```sh
suraes add editor            # writes editor = "0.1" in suraes.toml
```

```suraes
import pkg.editor
import pkg.editor.{EditorTools, EditorView}

let note = editor.open(editor.fromMarkdown(saved))        // once, where the screen sets itself up

Column [
    EditorTools(note),
    Scroll(flex: 1) [ EditorView(note, placeholder: "Write something") ],
]

editor.toMarkdown(note.doc())                             // to keep it
```

`note.onChange = { doc -> … }` hears of every change.

## While typing

| Typed at the start of a line | becomes |
| --- | --- |
| `# `, `## ` … | a heading |
| `- ` or `* ` | a list |
| `1. ` | a numbered list, which counts by itself |
| `[] ` or `[x] ` | a task with a box to tick |
| `> ` | a quote |
| three backticks and Enter | code, in the language named after them |
| `---` and Enter | a line across |

`**bold**`, `*leaning*`, `~~struck~~`, `` `code` `` and `[text](https://…)` take their looks when the last sign is typed, and an address becomes a link.
Undo gives the signs back. A paragraph, code or a picture can stand in an item of a list. Enter in an empty item ends a list; Tab and Shift-Tab move an item in and out.

Cmd or Ctrl with B, I, E, Shift-X and K are bold, leaning, code, struck and a link; Z and Shift-Z go back and forth.

## Tools of your own

`EditorTools` is a row of buttons. Each does what your own can do:

```suraes
note.toggle(.bold)          note.has(.bold)
note.make(.heading, level: 2)          note.block().kind
note.picture("https://example.com/cat.png", alt: "a cat")
note.undo()                 note.canUndo()
```

For links, show a field for the address when you are asked, and give it back:

```suraes
note.onLink = { now -> asking.value = now }
note.link(address)          // for what is selected; "" takes it away
```

## Names

```suraes
note.people = { typed -> team.filter { p -> p.name.startsWith(typed) }.toList() }      // [Person(id:, name:)]
note.doc().mentions()       // the ids of who is named
```

The list opens after `@`. In Markdown a name is a link to `mention:` and the id.

## Pictures

A `source` is an address on the web or a file. For anything else say what it is: `EditorView(note, pictures: { source -> .file(folder + source) })`.

## On a server

`pkg.editor.doc` and its neighbours know nothing of a screen:

```suraes
import pkg.editor.html.{toHtml}
import pkg.editor.marked.{fromMarkdown}

let page = toHtml(fromMarkdown(sent))
```

`toHtml` escapes all text, and leaves out links and pictures with an address that is not on the web, a mail address or a path. HTML in the text is left out, too; its words stay.

A `Doc` is a list of `Block` (a kind, a level, runs of text), and a `Run` has its style. Take one apart, or make one, as you like.

## What to know

- There is no editing of tables cell by cell. A table, HTML and what stands before the text between two `---` are shown as Markdown and kept as they are.
- 153 README files and documents read and written again gave the same page in all but 6: there, bold round a link is written another way, pictures
  in one line get a line each, code right below code is called `text`, or a table in a quote comes to stand below it. Lists always count from 1, the title of a link is lost, and so is an
  empty line between items.
- Copied into another program it is Markdown, not styled text. HTML that was copied elsewhere comes in as plain text.
- Two people cannot write in one text at once with this package.
- A letter takes under 0.1 ms in 100 paragraphs, 0.8 ms in 1,000 and 4.6 ms in 5,000 (Apple M-series, without the painting).
- Tried with the tests, which type, choose and draw without a window. Not tried by hand yet: phones, input methods for Chinese, Japanese and Korean, screen readers.
