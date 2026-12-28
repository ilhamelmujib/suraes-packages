# xlsx

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/xlsx-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-no%20Excel-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Excel workbooks (`.xlsx`):** exports that look right when they are opened, and uploads read into your structs, with the cell named
when something does not fit. No Excel, no C library, no other package.

```sh
suraes add xlsx         # or xlsx@0.1.0
```

Needs Suraes 0.7.

## Writing

```suraes
import pkg.xlsx
import pkg.xlsx.{Column, SheetOf}

struct Sale {
    day: String
    item: String
    pieces: Int
    price: Double
}

fun main() -> Result[(), Error] {
    let sales = [Sale("2026-12-24", "Coffee", 2, 18.0), Sale("2026-12-27", "Tea", 1, 9.5)]
    let book = xlsx.workbook(title: "Sales") [
        SheetOf("Sales", sales, columns: [
            Column("Day", { xlsx.dated(it.day) }, total: .label("Total")),
            Column("Item", { it.item }),
            Column("Pieces", { it.pieces }, total: .sum),
            Column("Price", { it.price }, format: .money("€", 2)),
        ])
    ]?
    book.write("sales.xlsx")?
    ok(())
}
```

The titles are bold, stay in sight when the rows move, and are repeated on each page that is printed. The columns are as wide as what is in
them. `book.bytes` is the file, for a response with `xlsx.CONTENT_TYPE` or for a mail.

`Sheet(name, rows)` takes the rows as they are, and a row can mix what is in it: `["Coffee", 2, 36.0, true]`.

| In a cell | |
| --- | --- |
| `String`, `Int`, `Double`, `Bool` | as they are. A text is never read as a formula, whatever it starts with. An `Int` of more than 15 digits, which Excel would round, is written as text |
| `std.date.DateTime`, `day(2026, 12, 27)`, `dated("2026-12-27")` | a date that Excel can sort and count with, shown the way the reader's country writes it |
| `Cell.time(seconds)` | a time or a duration |
| `formula("C@row*D@row", result)` | a formula; `@row` is the number of its row. `result` is for programs that show a file and do not calculate |
| `link("Site", "https://…")` | a link; `#Sales!B7` leads to a cell |
| `styled(value, Style(bold: true, color: "#b3261e"))` | a look of its own |
| your own type | with `extension Status: xlsx.Value { fun cell() -> xlsx.Cell = … }` |

A `Column` (or `Col`, for `Sheet`) can have a `width`, a `format` (`.integer`, `.decimal(2)`, `.percent(1)`, `.money("€", 2)`, `.code("yyyy-mm")`, …), `align`,
a `style`, `choices` for a list that opens at the cell, and a `total` below it (`.sum`, `.average`, `.count`, `.smallest`, `.largest`, `.label("Total")`).
The totals follow the filter. `Setup` is for the sheet: `filter`, `freeze`, `freezeColumns`, `merge`, `grid`, `landscape`, `fitWidth`.

### Large ones

`create` writes the rows to the file as they come: a million of them took about 25 MB of memory.

```suraes
let out = xlsx.create("orders.xlsx")?
out.sheet("Orders", columns: [Col("Number"), Col("Paid", format: .money("€", 2))])?
for o in orders {
    out.row([o.number, o.paid])?
}
out.close()?
```

## Reading

```suraes
import pkg.xlsx

@derive(Record)
struct Person {
    fullName: String
    age: Int
    city: String?
}

fun main() -> Result[(), Error] {
    let book = xlsx.open("people.xlsx")?      // or xlsx.read(bytes) for an upload
    let sheet = book.sheet("People")?         // or book.sheet() for the first one
    let found = sheet.checked[Person]()
    for p in found.problems {
        print("row {p.row}: {p.message}")     // row 7: People!B7: "forty" is not a whole number
    }
    print("{found.records.count} people")
    ok(())
}
```

- A field finds the column with its name: `fullName` reads "Full name", "full_name" or "FULL NAME". The order of the columns does not matter.
- `checked` goes on after a row that does not fit and tells about all of them, each with its cell. `records` ends at the first one.
- Rows of totals are left out, and so are empty ones.
- `sheet.at("B7")`, `row.text(0)`, `row.int(2)`, `row.date(3)` read single cells; `Cell` tells what is in one.
- `book.rows("Orders")` gives the rows one by one, for sheets that are too large to be held as a whole.

A number in a cell with a date's format is a date, also with the calendar of old Macs. A formula reads as the result that is in the file; where a
program wrote none, it is a `Cell.formula`, and not an empty cell.

An upload can be a small file that unpacks to gigabytes: a part of it may have at most `maxSize` bytes (1 GB; give less for uploads), and `sheet` ends at
50 million cells.

## Limits

- It makes new workbooks. It does not change one that exists: what it reads and writes again has lost its looks.
- No charts, no pictures, no pivot tables, no comments, no conditional formats, no passwords.
- Looks are not read, only values. The old `.xls` and the binary `.xlsb` are not read.
- A sheet is unpacked into memory as a whole when it is read, also by `rows`.
- A formula is not calculated here: Excel does that when it opens the file.
- A date before 1900, which Excel does not have, is written as text.

## How it was checked

A workbook with every feature passes the Open XML SDK, Microsoft's own checker, without an error, and openpyxl and calamine (Rust) read the same values
from it. The other way round, all cells of more than 1,200 workbooks, the tests of calamine, excelize and rust_xlsxwriter, were compared with what calamine
reads: they are the same but for two files, where it is a matter of taste. 1,500 damaged files ended in an error or in cells, and
none in a crash. **Excel itself has not been tried yet**, and neither have LibreOffice and Google Sheets.

Its speed was not compared with care yet. A first look on an M-series Mac: 200,000 rows of ten cells are written in 1.1 s and read in 0.6 s.

## Tests

```sh
suraes test
```
