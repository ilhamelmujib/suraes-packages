# Changelog

## 0.1.0

First release. Needs suraes 0.6.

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
