# markdown

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/markdown-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-nothing-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Markdown to HTML: all of CommonMark, and GitHub's extensions.** Every one of the 652
examples of the [CommonMark spec](https://spec.commonmark.org/0.31.2/) 0.31.2 passes, and so
do the 28 examples of [GitHub Flavored Markdown](https://github.github.com/gfm/)'s
extensions: tables, strikethrough, task lists, links without brackets and the tag filter.
The output is the reference renderer's, byte for byte. A safe mode leaves out raw HTML and
links that run code, for text written by users. Inputs that make naive parsers take
quadratic time (thousands of nested brackets, unclosed links, backticks or emphasis
delimiters, deeply nested lists) stay fast: a few megabytes of them take a fraction of a
second. The algorithm is that of the reference implementations
([commonmark.js](https://github.com/commonmark/commonmark.js) and cmark); the data layout is
that of [pulldown-cmark](https://github.com/pulldown-cmark/pulldown-cmark): the nodes are
kept in parallel lists, and their text is ranges of one buffer.

```sh
suraes add markdown                 # or markdown@0.1.0
```

## Quick start

```suraes
import pkg.markdown

fun main() {
    print(markdown.toHtml("# Hello\n\nSome *emphasis*, `code` and a [link](https://example.com)."))
}
```

```html
<h1>Hello</h1>
<p>Some <em>emphasis</em>, <code>code</code> and a <a href="https://example.com">link</a>.</p>
```

## What it does

| | |
|---|---|
| `markdown.toHtml(s, options=)` | the HTML of the Markdown text `s` |
| `markdown.renderTo(&out, s, options=)` | the same, added to a `[UInt8]` buffer: a page made of several pieces, or a buffer used again |
| `markdown.Options(gfm=true, safe=false)` | `gfm=false` for plain CommonMark; `safe=true` for text you do not trust |

### GitHub's extensions

On by default (`Options(gfm=false)` turns them off):

| Markdown | HTML |
|---|---|
| a table: a header row, a row of `---` (`:--` `:-:` `--:` align the column), rows | `<table>` with `<thead>` and `<tbody>`, `align="…"` on the cells |
| `~~deleted~~` | `<del>deleted</del>` |
| `- [ ] to do`, `- [x] done` | a disabled checkbox at the start of the item |
| `www.example.com`, `https://example.com/a?b`, `ada@example.com` | links, without `<…>` |
| `<script>`, `<style>`, `<iframe>`, `<textarea>`, `<title>`, `<xmp>`, `<noembed>`, `<noframes>`, `<plaintext>` in raw HTML | the `<` written as `&lt;` (the tag filter) |

### Safe mode

Markdown may hold raw HTML, which is written as it is: right for your own documents, wrong
for comments or messages written by others. With `Options(safe=true)`:

- raw HTML, blocks and inline tags, becomes `<!-- raw HTML omitted -->`;
- a link or image whose URL starts with `javascript:`, `vbscript:`, `file:` or `data:` gets
  an empty URL (images keep `data:image/png`, `gif`, `jpeg` and `webp`).

Text is always escaped (`&`, `<`, `>`, `"`), in both modes.

```suraes
let html = markdown.toHtml(comment, options=markdown.Options(safe=true))
```

### With the web package

```suraes
import std.fs
import pkg.web
import pkg.markdown

fun main() -> Result[(), Error] {
    let about = markdown.toHtml(fs.readText("about.md").unwrap())
    var app = web.App()
    app.get("/about") { _ -> ok(web.html(about)) }
    app.listen("127.0.0.1:8080")
}
```

With the [templates](../templates/) package, write the HTML into a page with
`{{ html | safe }}`, or render it into the page's buffer with
`markdown.renderTo(&out, s)`.

## Benchmarks

The same Markdown with [goldmark](https://github.com/yuin/goldmark) v1.8.8 (Go),
[pulldown-cmark](https://github.com/pulldown-cmark/pulldown-cmark) 0.13.6 and
[comrak](https://github.com/kivikakk/comrak) 1.4.0 (Rust), GitHub's extensions on, on one
machine (Apple M5, macOS, best of 5 runs, each in a process of its own, one thread). A
render takes the text and returns the HTML as a string. suraes and comrak made the same
bytes; the other two differ a little (how they align table cells, whether `"` is escaped).
[bench/](bench/) has the programs and how to run them.

Not measured yet: the official run (best of 5 on a quiet machine) is still to come, and its
tables will be here. Early runs on a busy machine put it level with goldmark on the docs
and ahead of it on inline-heavy text and small documents. pulldown-cmark was 3 to 6 times
as fast, and comrak 1.5 to 2 times.

## Not in 0.1

- A tree to walk or change: the parsed document is not public yet, only its HTML.
- Heading ids and anchors, footnotes, smart punctuation (curly quotes, dashes), front
  matter, math, and other extensions beyond GitHub's.
- Other output than HTML (Markdown back, plain text, a terminal).

## Examples

- [examples/render.sur](examples/render.sur): a Markdown file to HTML on standard output.
- [examples/comments.sur](examples/comments.sur): comments written by users, in safe mode,
  into one page's buffer.
- [examples/site.sur](examples/site.sur): every `.md` file of a folder to an `.html` page.

## Tests

`suraes test` runs the tests; they need nothing else. They render every example of the
CommonMark spec 0.31.2 ([tests/spec.txt](tests/spec.txt)) and of GitHub's extensions
([tests/gfm.txt](tests/gfm.txt)) and compare the HTML, test the options, and time inputs
that make naive parsers quadratic.
