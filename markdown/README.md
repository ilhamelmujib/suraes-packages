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
kept in one list of structs, and their text is ranges of one buffer.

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
| `markdown.parse(s, options=)` | the document's tree (`Doc`), to show it some other way than as HTML: the ui package's `markdownView` walks it |
| `markdown.toText(s, options=)` | the text with no markup, for a search index, a description or a preview |
| `markdown.headings(s, options=)` | each heading's `level`, `text` and `id`, for a table of contents |
| `markdown.frontMatter(s)` | the text between the `---` lines at the start, or `nil` |
| `markdown.Options(gfm=true, safe=false)` | `gfm=false` for plain CommonMark; `safe=true` for text you do not trust; [more](#more-than-github-flavored-markdown) below |

### GitHub's extensions

On by default (`Options(gfm=false)` turns them off):

| Markdown | HTML |
|---|---|
| a table: a header row, a row of `---` (`:--` `:-:` `--:` align the column), rows | `<table>` with `<thead>` and `<tbody>`, `align="…"` on the cells |
| `~~deleted~~` | `<del>deleted</del>` |
| `- [ ] to do`, `- [x] done` | a disabled checkbox at the start of the item |
| `www.example.com`, `https://example.com/a?b`, `ada@example.com` | links, without `<…>` |
| `<script>`, `<style>`, `<iframe>`, `<textarea>`, `<title>`, `<xmp>`, `<noembed>`, `<noframes>`, `<plaintext>` in raw HTML | the `<` written as `&lt;` (the tag filter) |

### More than GitHub Flavored Markdown

Off by default, each with an option of its own:

| Option | What it does |
|---|---|
| `headingIds=true` | `## What it does` becomes `<h2 id="what-it-does">`, as on GitHub: lower case, spaces as `-`, no punctuation, and `-1`, `-2` when the text comes again |
| `footnotes=true` | `text[^1]` and `[^1]: the note` (more lines indented by four spaces): the notes that are referred to come at the end, with links back; GitHub's HTML |
| `alerts=true` | a block quote whose first line is `[!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]` or `[!CAUTION]` becomes `<div class="markdown-alert markdown-alert-note">` with a title |
| `smart=true` | `"quotes"` and `'quotes'` become curly, `--` and `---` dashes, `...` an ellipsis; not in code, addresses or raw HTML |
| `frontMatter=true` | metadata between two lines of `---` at the start is not part of the page |
| `idPrefix="c7-"` | goes before every id, so that several texts can be on one page |

```suraes
let o = markdown.Options(headingIds=true, footnotes=true, alerts=true)
for h in markdown.headings(s, options=o) {
    print("{h.level} <a href=\"#{h.id}\">{h.text}</a>")
}
let page = markdown.toHtml(s, options=o)
```

`h.text` is plain text: escape it (`&`, `<`) before it goes into a page. With text written by
users, set an `idPrefix`, so that a heading cannot take the id of something else on the page.
The alerts and footnotes come without styles; their classes are the ones GitHub's stylesheets
use.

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
[bench/](bench/) has the programs and how to run them;
[bench/RESULTS.md](bench/RESULTS.md) has every table.

| Time per render (lower is better) | suraes | goldmark (Go) | pulldown-cmark (Rust) | comrak (Rust) |
|---|---:|---:|---:|---:|
| docs: twelve READMEs, 130 KB | 575 µs | 1,548 µs | **247 µs** | 752 µs |
| inline: emphasis, links, code, 146 KB | 1,066 µs | 2,755 µs | **567 µs** | 1,332 µs |
| small: release notes, 174 B | 1.9 µs | 4.8 µs | **0.86 µs** | 2.9 µs |
| CPU per render, inline | 1,060 µs | 4,150 µs | **565 µs** | 1,325 µs |
| peak memory (MB) | 6.7 | 38.7 | **5.3** | 15.3 |
| binary size (MB) | **0.6** | 3.9 | 1.2 | 1.2 |

Where it is behind: pulldown-cmark, which is 1.9 to 2.3 times as fast on every workload.
suraes is ahead of comrak (by 1.3 times on the docs and inline text, 1.5 times on small
documents) and goldmark (2.7 times on the docs, 2.6 on inline text, 2.5 on small documents),
with less memory than either and the smallest binary. Like pulldown-cmark, the package keeps
the nodes in one list of small structs (the block-only data apart, in a second list), copies
runs of text whole, finds line ends and tag characters eight bytes at a time, classifies text
bytes with a table, and does the link-without-brackets pass only for text that has a `www.`,
`://` or `@`. The rest of the gap is per-byte cost in the generated code (bounds and overflow
checks in the scanning loops, reference counts on the objects the parsers hold) and the copies
at the ends of a render (the input into bytes, the page into a string).

## What it does not do

- Render a tree that was changed: `markdown.parse` is for reading.
- Math, definition lists, attributes (`{#id .class}`) and other extensions beyond those above.
- Other output than HTML and plain text (Markdown back, a terminal).

## Examples

- [examples/render.sur](examples/render.sur): a Markdown file to HTML on standard output.
- [examples/comments.sur](examples/comments.sur): comments written by users, in safe mode,
  into one page's buffer.
- [examples/site.sur](examples/site.sur): every `.md` file of a folder to an `.html` page, with
  its title from the front matter, a table of contents, footnotes and alerts.

## Tests

`suraes test` runs the tests; they need nothing else. They render every example of the
CommonMark spec 0.31.2 ([tests/spec.txt](tests/spec.txt)) and of GitHub's extensions
([tests/gfm.txt](tests/gfm.txt)), and cmark's of smart punctuation
([tests/smart.txt](tests/smart.txt)) and footnotes
([tests/footnotes.txt](tests/footnotes.txt)), and compare the HTML, test the options, and time inputs
that make naive parsers quadratic.
