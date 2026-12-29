# docx

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/docx-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-no%20Word-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A colleague writes the letter in Word, your program fills it in:** Word documents (`.docx`) out of templates, new ones out of code, and the text of any. A template that asks for something you did not give is an error that names every place, not a letter with a hole. No Word, no C library, no other package.

```sh
suraes add docx         # or docx@0.1.0
```

Needs Suraes 0.7.

## Templates

Somebody writes this in Word, with any looks, pictures, headers and footers:

> Dear **{{customer.name}}**, you owe {{total}}.
>
> | Item | Price |
> |---|---|
> | {{items.name}} | {{items.price}} |

```suraes
import pkg.docx

@derive(Json)
struct Customer {
    name: String
}

@derive(Json)
struct Item {
    name: String
    price: String
}

@derive(Json)
struct Invoice {
    customer: Customer
    total: String
    items: [Item]
}

fun main() fails {
    let template = docx.open("invoice.docx")?
    let invoice = Invoice(customer: Customer(name: "Ann"), total: "27.50", items: [Item(name: "Coffee", price: "18.00"), Item(name: "Tea", price: "9.50")])
    let letter = template.fill(invoice)?
    letter.write("ann.docx")?
}
```

| In the template | |
|---|---|
| `{{name}}`, `{{customer.city}}` | the value, with the look that the `{{` has. An optional that is nil is left empty |
| `{{items.name}}` in a row of a table | when `items` is a list, the row is there once for each item |
| `{{#items}}` … `{{/items}}` | what is between them, once for each item; in it, `{{name}}` is that of the item and `{{.}}` the item itself |
| `{{#paid}}` … `{{/paid}}` | only when `paid` is true, or when there is something in it |
| `{{^paid}}` … `{{/paid}}` | only when it is not |

The two ends of a block stand in one paragraph, or each in a paragraph of its own, which then disappears. **It does not matter how Word has cut the text:** it often stores `{{name}}` in several pieces, and simple replacing does not find it.

`names()` tells what a template asks for, so a program can check it when it is uploaded. Values are only text: nothing in them becomes a field or a command.

`letter.bytes()` is the file for a response, with `docx.CONTENT_TYPE`, or for a mail.

## New documents

```suraes
import pkg.docx
import pkg.docx.{Bullets, Heading, Piece, Rich, Table, Text}

fun main() fails {
    let report = docx.document(title: "Report", footer: "Page #") [
        Heading("Report")
        Rich([Piece("Sales grew by "), Piece("12%", bold: true), Piece(".")])
        Bullets(["Coffee", "Tea"])
        Table([["Coffee", "36.00"], ["Tea", "9.50"]], header: ["Item", "Sum"], align: [.left, .right])
    ]?
    report.write("report.docx")?
}
```

`Heading`, `Text`, `Rich` with `Piece`s, `Bullets`, `Numbers`, `Table`, `Image` (PNG and JPEG) and `PageBreak`. `#` in the footer is the number of the page. Texts with `{{name}}` in them make a template: see [`examples/letters.sur`](examples/letters.sur).

## Reading

`docx.open(path)` or `docx.read(bytes)`, then `text()` for all text and `tables()` for the tables as rows of texts. Text that somebody deleted while changes were tracked is left out. An upload can be a small file that unpacks to gigabytes: all of it may have at most `maxSize` bytes (200 MB; give less for uploads).

## Not there

- Pictures, links and looks as values of a template.
- Lists in lists, columns, footnotes, comments and a table of contents in new documents.
- Changing a document by code in other ways than `fill`. The old `.doc`, and documents with a password.
- Turning it into a PDF: make that with [pdf](../pdf/).

## How it was checked

- **56 documents** out of the tests of python-docx, docxtpl and mammoth: the text is the same as python-docx reads, also after writing them again. One more, in the strict format, python-docx could not open; it was read, but not compared.
- **The Open XML SDK**, Microsoft's own checker, finds no error in new documents with everything above and in a template that was filled in, and none in those 57 documents after they were written again that was not there before.
- **500 ways to cut** a paragraph with six places into pieces give the same text. 400 damaged files ended in an error or a text, and none in a crash.
- The tests passed on ARM and Intel processors.
- **Not tried: Word itself**, LibreOffice and Google Docs. The preview of macOS shows the documents right. Speed was not compared.
