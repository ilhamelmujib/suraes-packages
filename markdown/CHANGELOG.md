# Changelog

## Unreleased

Faster, with the same pages byte for byte:

- The HTML writer writes short tags as one word and keeps the output's address, and reads the
  nodes by address.
- A render makes about half as many allocations (the two maps of a document are made when the
  first reference or footnote is read, empty lists are not cleared, short texts reserve less).
  `Doc.refIndex` and `Doc.noteIndex` are now optional (`refGet`, `noteGet`).
- Nodes are written in place when the list has room; table rows are cut into cells without a
  list; lines end where the first byte below 14 is, found eight bytes at a time.
- Paragraph, blank, table and fenced lines and headings skip the search for block starts they
  cannot have, plain runs of text are scanned four bytes at a time, and neighbouring texts are
  one node (as is a line break inside plain text, when the page is written as HTML).
- The stacks of emphasis delimiters and link openers are kept in their text nodes, with no lists of
  their own; the HTML writer looks once for each node whether its tags fit; a block is made and
  linked to its parent in one step.
- Runs of plain text go straight to their node; the HTML writer takes blocks and inlines apart first.

## 0.2.0

New, each off until its option is set, so pages come out as before:

- **Heading ids** (`Options(headingIds=true)`): `## What it does` gets
  `id="what-it-does"`, as on GitHub; a text used again gets `-1`, `-2`.
  `markdown.headings(s)` gives the level, text and id of each heading, for a table of
  contents.
- **Footnotes** (`footnotes=true`): `[^label]` and `[^label]: …`, with the HTML of GitHub's
  cmark-gfm (its five footnote examples pass), and links back from each footnote.
- **Alerts** (`alerts=true`): `> [!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]` and
  `[!CAUTION]`, with GitHub's classes.
- **Typographic punctuation** (`smart=true`): curly quotes, dashes and ellipses, by cmark's
  rules (its 20 examples pass).
- **Front matter** (`frontMatter=true`): the lines between `---` at the start are not part of
  the page; `markdown.frontMatter(s)` gives them.
- `idPrefix` goes before every id, for several texts on one page.
- **`markdown.toText(s)`**: the text with no markup, for a search index or a description.
- In the tree: `FOOTNOTE`, `FOOTNOTE_REF`, the kind of an alert, and -1 as the title range of
  a link that is its own text.

Also:

- Checked with Suraes 0.6.0 and 0.7-dev (the whole suite and the examples pass): `suraes = ">=0.6, <0.8"`.
- `markdown.parse(s)` gives the document's tree (`Doc`), for showing Markdown some other way
  than as HTML (the ui package's `markdownView` does).

Faster, with the same output: a render takes 2.6 times less time on docs, 3 times less on
inline-heavy text and 2 times less on small documents (docs 130 KB: 1.5 ms to 0.57 ms;
inline 146 KB: 3.2 ms to 1.07 ms; 174 bytes: 3.9 µs to 1.9 µs), which puts it ahead of comrak
and goldmark on all three benchmarks; pulldown-cmark is still about twice as fast.

- Nodes are one list of structs (`Node`, ten words) instead of sixteen parallel lists: a node
  is one append, not sixteen. What only blocks have (`BlockData`) is a second list.
- The parsers read the document through `self.d` instead of a local copy, which saved a
  reference count taken and released in every method.
- Text runs are classified with a 128-byte table; links without brackets are looked for only
  in blocks that have `www.`, `://` or `@` in their text, and then without a work list.
- Line ends, `<` in raw HTML and URL bytes are found or written eight bytes at a time or
  through a pointer; the tag filter looks at the first letter before comparing names.
- Delimiters and link openers are two lists of structs instead of fifteen lists; nodes are
  added and linked in one call (`Doc.addChild`); the buffers are sized for the input at the
  start of a render.

## 0.1.0

First release. Needs Suraes 0.6.

- **CommonMark 0.31.2, all of it**: every one of the spec's 652 examples renders to the
  reference HTML. Block quotes, lists (tight and loose), headings, code blocks (indented and
  fenced, with the info string's first word as `class="language-…"`), HTML blocks,
  thematic breaks, link reference definitions, emphasis by the spec's delimiter rules, links
  and images (inline, full, collapsed and shortcut references), code spans, autolinks, raw
  HTML, hard and soft line breaks, backslash escapes, and all 2,125 HTML entities. Labels
  match with Unicode case folding.
- **GitHub's extensions**, on by default: tables (with column alignment, `\|` in cells),
  strikethrough, task lists, links without brackets (`www.`, `http://`, `https://`,
  `ftp://`, emails, `mailto:` and `xmpp:`) and the tag filter. The 28 examples of the GFM
  spec's extensions pass.
- **`toHtml(s, options=)`** and **`renderTo(&out, s, options=)`**, which adds to a buffer.
  `Options(gfm=false)` is plain CommonMark; `Options(safe=true)` leaves out raw HTML and
  empties links to `javascript:`, `vbscript:`, `file:` and `data:` (images keep
  `data:image/…` of PNG, GIF, JPEG and WebP).
- **No quadratic inputs**: nested brackets, unclosed links, runs of backticks, emphasis
  delimiters, nested block quotes and lists, many references and table rows all parse in
  time close to their length; the tests time them.
- **Fast**: nodes in parallel lists and text as ranges of one buffer (pulldown-cmark's
  layout), code spans and text referred to where they are, HTML escaped eight bytes at a
  time, runs of text copied whole.

Not in 0.1:

- A public tree of the document, to walk or change before rendering.
- Heading ids, footnotes, smart punctuation, front matter, math and other extensions
  beyond GitHub's.
- Output other than HTML.
