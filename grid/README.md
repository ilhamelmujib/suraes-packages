# grid

A table that people work in, for apps made with [`ui`](../ui/README.md): thousands of rows, columns they order, move and widen, cells they change
where they are, and copying to and from a spreadsheet.

```sh
suraes add grid            # writes grid = "0.1" in suraes.toml
```

```suraes
import pkg.grid
import pkg.grid.{GridView}

let table = grid.open(products, columns: [             // once, where the screen sets itself up
    grid.text("Name", { p -> p.name }, isPinned: true) { inout p, s -> p.name = s },
    grid.number("Price", { p -> p.price }, decimals: 2) { inout p, n -> p.price = n },
    grid.yes("In the shop", { p -> p.isShown }),
])
table.onChange = { edits -> save(edits) }              // [Edit(row:, was:, now:)]

Column [ GridView(table) ]
```

The rows are your own structs. A column says what to show of one, and with a second closure how to put in what was typed; without it the column is
only read. For a short list of texts that nobody changes, `ui.Table` is enough.

## What people do with it

| | |
| --- | --- |
| Order | a click on a head: up, down, as it was. With Shift it comes after the order there is |
| Columns | drag a head to move it, its edge to widen it; a double click on the edge fits it to what is in it |
| Go | arrows, Tab, Home, End, Page Up and Down; with Cmd or Ctrl to the end; with Shift to select, as the mouse does |
| Change | type, or Enter, F2 or a double click. Enter goes down, Tab to the right, Escape gives up. Space ticks a box |
| Copy | Cmd or Ctrl with C, X, V, and Z for back. Delete empties cells |

A finger scrolls, a tap chooses a cell, and one more changes it.

## A column of your own

```suraes
Col(title: "Stock", value: { p -> .number(Double(p.stock)) }, change: { p, typed ->
    let n = grid.numberOf(typed) else { return err("not a number") }
    var q = p
    q.stock = Int(n)
    ok(q)
}, color: { p -> if p.stock == 0 { .danger } else { .text } })
```

`value` is what it is ordered and copied by, `shown` what stands there, if that is something else. What `change` refuses stays in the field, with the reason below it.
`grid.numberOf` reads numbers as people write them: "1,234.50", "1.234,50", "3,5", "(12)". `1,234` is a thousand and more.

## Finding

```suraes
table.search("rice jak")                              // both words, anywhere in the row
table.filter({ p -> p.stock == 0 })
table.sort("Price", isDown: true)
```

A row that was changed stays where it is, even when it no longer fits; `table.arrange()` puts all in order again.

## Spreadsheets

What is copied goes into Excel, Numbers or Google Sheets as cells, and theirs come back in, also with line feeds and quotes in them. One copied cell fills all
that are selected. With `table.newRow = { Product() }` what is pasted below the end makes new rows, and `onAdd` hears of them. `table.last.refused` says what a
paste could not put where, as "row 5, Price: not a number".

`table.toCsv()` is all that is shown, for a file.

## The columns as somebody left them

`table.layout()` is a list to keep as JSON, `table.lay(kept)` puts it back. A column that is new since then comes last.

## What to know

- No formulas, no groups of rows, no cells over several columns. All rows are of one height.
- The rows are all in memory. With a million (Apple M5): 0.8 s to order by a number, 1.7 s by text, 3.4 s for the first search and 0.3 s for the next, 3 ms for a frame while scrolling.
  With 100,000 it is 0.06, 0.17, 0.16 and 0.01 s, and 0.9 ms.
- Text is compared letter by letter, without regard to capitals: "item 10" comes before "item 2", and "é" after "z".
- A screen reader is told the chosen cell; it cannot go through the table by itself. In languages written from the right the columns still begin at the left.
- Tried with tests, which click, type and paste without a window, and 6,000 random steps. Not tried by hand on a phone, nor with a real spreadsheet beside it.
