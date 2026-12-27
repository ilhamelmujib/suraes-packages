# Changelog

## 0.1.0

The first version.

- `workbook` with `Sheet` and `SheetOf`: columns from your structs, formats, looks, links, formulas, choices, totals, filters, titles that stay in sight.
- `create`: a workbook of any size, written row by row.
- `open` and `read`: sheets as cells, as rows one by one, or as your structs with `@derive(Record)`. `checked` tells about each row that does not fit, with
  its cell.
