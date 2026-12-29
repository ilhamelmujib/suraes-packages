# sheets

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/sheets-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Google Sheets as a table of your structs:** read the rows, add some, change those with a key, while people work in the same spreadsheet.

```sh
suraes add sheets           # or sheets@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.sheets

@derive(Json)
struct Order {
    number: Int
    customer: String
    phone: String
    total: Double
    paid: Bool = false
}

@derive(Json)
struct Paid {
    number: Int
    paid: Bool
}

fun main() fails {
    let google = sheets.connect()?
    let shop = google.open("https://docs.google.com/spreadsheets/d/…/edit")?
    let orders = shop.tab("Orders")

    orders.add([Order(number: 18, customer: "Sari", phone: "081234567890", total: 125000.0)])?
    orders.change([Paid(number: 17, paid: true)], key: "number")?

    let all: [Order] = orders.rows()?
    print(all.filter { !it.paid }.map { it.total }.sum())
}
```

## Who the program is

Make a **service account** in the Google Cloud console, switch on the Google Sheets API for its project, and download a key for it as JSON. `GOOGLE_APPLICATION_CREDENTIALS` is the
path of that file; or give its text: `sheets.connect(account: text)`. Then share the spreadsheet with the address of the account, `google.email()`, like with a person. When that was
forgotten, the error names the address.

To work for a person who allowed it, give their pass: `sheets.asPerson { pass() }`. The package [`oauth`](../oauth) gets one. It needs the scope `https://www.googleapis.com/auth/spreadsheets`.

## Rows

The first row has the names of the columns, and each field belongs to the column with its name, wherever people have moved it. `@json("Order no.")` before a field gives it another name.

| | |
|---|---|
| `rows()` | all rows as structs; empty ones are left out |
| `add(rows)` | below the last one; in an empty tab with the names above them |
| `change(rows, key:)` | those with the same key, only in the columns that the struct has; `add: true` adds the others |
| `remove(key, values)` | the rows with these keys |
| `replace(rows)` | all that is in the tab, in one step |

What often goes wrong with Sheets, and does not here:

- **`081234567890` keeps its zero, and `=IMPORTXML(…)` that a customer typed as a name stays a text.** What is text in the struct is text in the cell. Formulas are only made with `.formula`.
- **A cell that does not fit is an error that says where:** `sheets: Orders!C7: total is no number: #DIV/0!`. It is no 0, and no row is left out.
- **Columns of others stay.** `change` touches its own cells, so that formulas and notes next to them survive.
- **Each call is done whole or not at all.**
- **Nothing is added twice.** When the connection breaks before the answer, `add` is an error, as nobody knows whether the rows are there. Reading is tried again.
- **Too many requests:** Google allows 60 a minute for each account. Then it waits, up to `patience` seconds (90), and goes on.
- **Whole numbers from 2⁵³ on are refused,** because a cell would change their last digits. Make them a `String`.

Dates are named: `orders.add(rows, dates: ["due"])` takes `2026-12-28` or `2026-12-28 10:30` and makes them dates that Sheets can calculate with. `rows()` gives them as the cell shows them.

Two programs that change the same tab at the same moment: Sheets has no locks. `change` looks up the rows, changes them, and looks again: if somebody moved rows in between, the error
`.moved` names those to look at. `remove` cannot look again. For orders of many people at once, keep them in a database, and let the sheet show them.

## Cells and tabs

```suraes
let sums = shop.addTab("Sums")?
sums.set("A1", [[.text("Open"), .formula("=SUMIF(Orders!E:E, FALSE, Orders!D:D)")]])?
let shown = sums.cells("A1:B1")?

let new = google.create("Shop 2027")?
print(new.address())
```

`book.change(requests)` sends any other request of the API's `batchUpdate`, and `google.call(…)` anything else.

## What was tried

The tests run against a server of our own. It holds a table in memory, checks the signature of the account, and refuses each request that does not fit Google's own description of the API
(revision 20261216). **It was not tried with a real Google account yet.**

## Trademarks

This is an independent client for [Google Sheets](https://workspace.google.com/products/sheets/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Google. Google Sheets is a trademark of Google LLC.
