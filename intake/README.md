# intake

Takes in the list a person brings. They have it as CSV or Excel, with their own names for the columns and their own way to write numbers and dates; you get
a list of your struct, and they get told which cells are wrong, before anything is saved.

```sh
suraes add intake            # writes intake = "0.1" in suraes.toml
```

```suraes
import pkg.intake
import pkg.intake.{Column}

@derive(Record)
struct Expense {
    day: String
    shop: String
    amount: Double
    note: String?
}

let columns = [
    Column("day", "Date", .day),
    Column("shop", "Shop", also: ["merchant", "store"]),
    Column("amount", "Amount", .number),
    Column("note", "Note", isNeeded: false),
]

let file = intake.open(bytes, columns)?
let match = intake.matched(file, columns)
let taken = intake.taken[Expense](file, match, columns)?

for f in taken.faults { print("{f.cell}: \"{f.text}\" {f.message}") }   // B3: "twelve" is not a number
save(taken.values)
```

Nothing is taken until you do something with `taken.values`: show the rows, the faults and the doubts first, and save after a yes.

## Three steps

**`open`** reads CSV with commas, semicolons, tabs or bars between the cells, in UTF-8, UTF-16 or the older Windows letters, and `.xlsx`. It finds out which.
The titles may stand below a few other lines. `file.sheets` are the sheets of a workbook; `sheet: "March"` opens another one than the first.

**`matched`** finds the column for each field: by its name, your `title` and the names in `also`, without regard to capitals and signs, also when it is a part
of a longer title or has a slip in it (`Amuont`). A column whose cells are something else is not taken for it. Show the person the result:
`match.place("day")` is the place in `file.titles`, `match.set("day", 4)` chooses another, and `match.missing(columns)` are the ones still to be found.

**`taken`** reads each row.

| Kind | In the file | For a field |
|---|---|---|
| `.text` | anything | `String` |
| `.number` | `1,234.50`, `1.234,50 €`, `Rp 1.500.000`, `(12)`, `12-` | `Double` |
| `.whole` | the same, without a part behind the point | `Int` |
| `.day` | `2026-12-30`, `30/12/2026`, `30.12.26`, `Dec 30, 2026`, `30 Desember 2026` | `String`, as `2026-12-30` |
| `.yesNo` | `yes`, `x`, `1`, `true`, `ya`, `ja`, … | `Bool` |
| `.among(["food", "rent"])` | one of these, capitals aside | `String` |

`isOnce: true` refuses a value that an earlier row has. Rules of your own come from [`validate`](../validate/README.md), in the same list of faults:
`intake.taken[Expense](file, match, columns) { it.faults() }?`

## What can be read in two ways

`1.234` is a thousand in one country and one and a bit in another, and `03/04` is in March or in April. The whole file is looked at: one `14/04` in it
settles all of its dates. When nothing does, it is read day first, and the number by the sign between the cells, and `taken.doubts` has an example of
both ways to ask the person about. Their answer goes into `match.isDayFirst` or `match.isCommaDecimal`, and `taken` is called again.

## Mending

`file.put(row, column, text)` changes a cell, for a table where faults are mended in place. Or give the person `taken.leftOver(file)`: the rows that were not
taken, as CSV, with what is wrong in a last column.

## Limits

- More than 100,000 rows (`most`) or 100 MB (`maxSize`) are refused; give less for an upload to a server. All rows are held in memory.
- Old `.xls` files and those with a password are refused with a word on what to do.
- Names of months are known in English, Indonesian, German, French, Spanish, Portuguese and Dutch. Percentages are not numbers here.
- The time after a date is left out.

A CSV file of 100,000 rows and four columns, 4 MB, takes 0.8 seconds on an Apple laptop. 30,000 damaged files ended in rows, faults or an error, and none in
a crash. Files out of many different programs have not been collected and tried yet.
