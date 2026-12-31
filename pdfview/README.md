# pdfview

Reads PDF files, in Suraes alone: what their pages say, pictures of them, and a view for apps made with [`ui`](../ui/README.md). To write PDF files there is
[`pdf`](../pdf/README.md).

```sh
suraes add pdfview            # writes pdfview = "0.1" in suraes.toml
```

## What a PDF says

```suraes
import pkg.pdfview.document as pdf

let book = pdf.open(fs.readBytes("book.pdf")?)?
book.count                       // pages
book.texts()                     // what each page says, with its lines and paragraphs
book.find("some words")          // [Hit(page:, from:, to:)]
book.contents()                  // [Entry(title:, depth:, page:)]
```

`pkg.pdfview.document` needs no screen: this is for a server, a search index, or a model that is to read the file. The pages are read beside each other
on all processors.

`book.said(i)` has one page: its `text`, and in `places` the box of each character, from the top left in points of 1/72 inch. `book.links(i)` are its links.

## A picture of a page

```suraes
let p = book.drawn(0, 2.0)       // 2 points for each of the page
let png = image.Image.make(p.width, p.height, 4, 8, p.points)?.toPng()?
```

## In an app

```suraes
import pkg.pdfview
import pkg.pdfview.{PdfView}

let reader = pdfview.reader(pdfview.open(bytes)?)      // once, where the screen sets itself up

Column [ PdfView(reader) ]
```

The pages stand below each other, and are drawn beside the thread of the window, sharp at every size. The mouse selects text, over pages too; two clicks take a word,
three a line, and Cmd or Ctrl with C copies. A finger moves and pinches. Cmd or Ctrl with +, - and 0 make it larger, smaller, and as wide as the window. A press on a link goes to its page.

```suraes
reader.search("some words")      // marks them and shows the first
reader.next()                    // reader.hit() + 1 of reader.hits().count
reader.go(11)                    // reader.page() is what is shown
reader.goBack()                  // to before a link was pressed
reader.fit = .page               // .width, .scale(1.5)
reader.isNight = true            // light letters on dark pages; red stays red
reader.selected()
reader.onLink = { address -> … } // else the browser opens it
```

`examples/show.sur` is a small reader with contents and a field to find words.

## What to know

- It reads PDF up to 2.0 with the old and new ciphers when no password is asked for, Type 1, CFF and TrueType fonts, clips, layers, transparency, shades, JPEG and fax pictures.
- Not there: pictures in JPEG 2000 and JBIG2 (a grey box stands there), shades made of meshes, vertical writing, forms to fill in, and changing a file.
- Japanese, Korean and Chinese are drawn, but say nothing when the file does not bring the table of its letters (`ToUnicode`). Of the 17 documents below, the Japanese and the Korean one were such.
- A scanned page is a picture: it says nothing.
- Fonts that a file names and does not bring are taken from the computer. A server without fonts reads the text all the same.
- 17 documents of macOS, 1,251 pages, were read beside PDFKit. Of the documents in one language, 9 of 13 gave its words but for 0.03 % or less, Arabic, Hindi and Simplified Chinese but for 1 %, and Japanese and Korean gave nothing, for the reason above. Two licences in many languages lacked 3 % and 10 % of PDFKit's words: in the second mostly Korean pages, and Arabic and Hebrew ones that PDFKit says backwards.
- A manual of 158 pages was read in 0.1 s, where PDFKit took 3.7 s (Apple M5). A page is drawn in 2 to 190 ms, and looks like that of PDFKit.
- On a phone text cannot be selected yet, only by mouse. A screen reader is told the page that is shown. Not tried by hand on a phone.
