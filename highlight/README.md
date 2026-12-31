# highlight

Colours code for a web page, an e-mail or a PDF, on the server or wherever your program runs. No script goes to the reader.

```sh
suraes add highlight            # writes highlight = "0.1" in suraes.toml
```

```suraes
import pkg.highlight

let shown = highlight.html("const x = 1 // one", "js")
let style = highlight.css()
```

`html` gives `<pre class="hl"><code class="language-javascript">…</code></pre>`, with everything escaped. `css` is the style sheet for it: light,
and dark for readers who have set that. If your page has a switch of its own, say what it has when it is dark: `css(darkIn: ".dark")`.

## A whole page

```suraes
let page = highlight.page(markdown.toHtml(text))
```

`page` colours every `<pre><code class="language-…">` in HTML that is already there, as `markdown` and WordPress write it. All else stays as it
is, and so do blocks in a language it does not know.

## Lines

```suraes
highlight.html(code, "sql", numbers: 1, marks: [3, 4])
```

shows the numbers from 1 on and marks the third and the fourth line. The numbers are not copied along when somebody copies the code.

## An e-mail, a PDF

```suraes
highlight.html(code, "sh", theme: Theme.light)      // the colours are in the page itself
highlight.lines(code, "sh")                         // [[Span]]: each a text and what it is
highlight.spans(code, "sh")                         // the same without lines
```

`Theme.light.color(span.ink)` is the colour of a piece. A `Theme` of your own is thirteen colours, for `css` and `html` alike.

## Languages

Suraes, JavaScript and TypeScript with and without tags (`tsx`), HTML (also `vue` and `svelte`), XML, CSS, SCSS, JSON, Python, shell (`sh`), what was typed
in a terminal (`console`), Dockerfiles, SQL, Go, Rust, Java, Kotlin, Swift, C, C++, C#, PHP, Ruby, Dart, Lua, YAML, TOML, INI and `.env`,
Markdown, and diffs. Languages in one another are read as such: a script in HTML, a command in a Dockerfile, a block in Markdown.

`highlight.languageOf("src/app.tsx")` finds the language of a file. Another language is a few words:

```suraes
let nim = Language(name: "nim", words: "proc var let if else return", comments: ["#"], quotes: [Quote(open: "\"", close: "\"")], functions: "proc")
highlight.html(code, "nim", own: [nim])
```

## What to know

- **It does not understand the code**; it reads words, strings and comments. A name that begins large is taken for a type, and one before `(` for a
  function.
- It never refuses: code that is wrong or only a part is coloured as far as it goes, and no letter is lost or changed.
- **What people send you is safe to colour.** Names of languages do not get into the page unless they are known, and the time grows with the
  length only: 80 KB made to be slow took a fifth of a second at most.
- Compared with Pygments on 980 files found on one computer, comments and strings were the same in every file of JavaScript, TypeScript, CSS, XML, Go, Java,
  Swift, C, Dart, Lua and JSON, and in more than 97 of 100 letters of each of the others. YAML was not compared: there every text without quotes counts as a string.

[`examples/note.sur`](examples/note.sur) makes a page.
