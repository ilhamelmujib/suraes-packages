# pdf

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/pdf-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-no%20browser-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**PDF documents:** invoices, receipts, reports, tickets. You say what is in them, and the package lays it out on as many
pages as it takes. No browser, no C library, no template language.

<img alt="An invoice of three pages and a receipt for the paper of a till" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/pdf-pages.png?v=1" width="100%">

```sh
suraes add pdf         # or pdf@0.1.0
```

Needs Suraes 0.7.

## Quick start

```suraes
import pkg.pdf
import pkg.pdf.{Heading, Table, Text}

fun main() -> Result[(), Error] {
    let rows = [["Coffee", "2", "36.00"], ["Tea", "1", "9.50"]]
    let doc = pdf.document(title: "Invoice 17", footer: { p -> Text("{p.number} of {p.count}", align: .center) }) [
        Heading("Invoice 17")
        Table(rows, header: ["Item", "Pieces", "Price"], columns: [.share(1), .fit, .fit], align: [.left, .right, .right])
        Text("Total 45.50", bold: true, align: .right)
    ]?
    doc.write("invoice.pdf")?
}
```

The parts are lists, so `for` and `if` stand between them as in a [ui](../ui) screen. From a web server:

```suraes
app.get("/invoices/:id") { req ->
    let doc = invoice(req.param("id"))?
    ok(web.Response(headers: [("Content-Type", "application/pdf")], body: web.Body.bytes(doc.bytes)))
}
```

[examples/invoice.sur](examples/invoice.sur) and [examples/receipt.sur](examples/receipt.sur) make what the picture shows.

## The parts

| | |
|---|---|
| `Text(text, size: , bold: , italic: , color: , align: , fonts: , lineHeight: , link: , underline: )` | a text; `align` is `.left`, `.center`, `.right` or `.justify` |
| `Rich [ Piece("a "), Piece("b", bold: true) ]` | a text whose pieces look different |
| `Heading(text, level: )` | larger, never alone at the end of a page, and in the outline beside the pages |
| `Row(columns: , gap: , across: ) [ … ]` | side by side: each column `.fit`, `.fixed(points)` or `.share(n)` |
| `Column(gap: , …) [ … ]` | one below the other; `size`, `bold`, `color`, `align` and `fonts` hold for all texts in it |
| `Box(padding: , background: , border: , bar: , radius: , width: , height: , at: , …) [ … ]` | a column in a frame |
| `Table(rows, header: , columns: , align: , lines: , headerColor: , stripe: )` | texts; `TableOf` takes any parts as cells |
| `Image(picture, width: , height: )` | `pdf.picture(path)?` or `pdf.pictureOf(bytes)?` |
| `Qr(text, size: , repair: )` | a QR code, drawn as shapes: sharp at every size |
| `Drawing(width, height) { d -> … }` | lines, rectangles, circles, curves and texts by hand: a chart, a signature |
| `Line()` `Space(points)` `PageBreak()` `Together [ … ]` | |

Lengths are in points, 72 to an inch; `pdf.mm(20)` turns millimetres into them. Colours are `pdf.hex("#0f766e")`.

## Pages

- A table that is longer than the page goes on on the next one, under its header again. Its rows are not cut, unless one is higher
  than a page.
- A text is not cut so that a single line stands alone. `Together` keeps parts on one page.
- `header` and `footer` get the page (`p.number`, `p.count`) and may be as high as they like.
- `paper=.a4` (also `.a3`, `.a5`, `.a6`, `.letter`, `.legal`, `.size(w, h)`), `landscape=true`, `margin=`. `.roll(pdf.mm(80))` is
  the paper of a till: one page as long as what is on it.
- With `created=` (seconds since 1970) the same document is the same file, byte for byte.

## Fonts

Without `fonts`, texts are in Helvetica, which every reader has: files stay small, but there are only the letters of
Western Europe. For others, and for your own look, read TrueType files:

```suraes
let inter = pdf.fonts("fonts/Inter-Regular.ttf", bold: "fonts/Inter-Bold.ttf", others: ["fonts/NotoSansSC-Regular.ttf"])?
let doc = pdf.document(fonts: inter) [ … ]?
```

- Read them once, when the program starts: they can be used by many tasks at the same time.
- Only the glyphs in use go into the document. A font whose licence forbids that is refused.
- A character that no font has does not stop anything: **look at `doc.problems`**, which names it.

## Limits

- **No Arabic, Hebrew, Devanagari, Thai** and other scripts whose letters are joined, stacked or run from right to left: their
  letters stand one by one. `doc.problems` says so.
- No fonts with PostScript outlines (`.otf`), no ligatures. A variable font is used as it is without its settings.
- It writes documents and does not read them: no forms, no signatures, no passwords.
- Not PDF/A or PDF/UA yet: the files do not say what is a heading or a table to programs that read them aloud.
- No cells over several columns.

## How it was checked

Files with all parts were read without a complaint by qpdf 12.4 and drawn by PDFium, the reader in Chrome. The parts of fonts were read
back with fontTools, and QR codes of all 40 sizes and four levels with ZXing. Adobe Acrobat and printers have not been
tried.

Its speed was not compared with care yet. A first look on an M-series Mac: an invoice of 30 rows in 0.3 ms, a table of 10,000 rows (313
pages) in 0.11 s.

## Tests

```sh
suraes test
```
