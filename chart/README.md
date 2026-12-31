# chart

Charts as pictures, in Suraes alone, without a screen or a browser: for a mail, a PDF, a report or a page made on a server. For charts to touch in an app,
[`ui`](../ui/README.md) has its own.

```sh
suraes add chart            # writes chart = "0.1" in suraes.toml
```

```suraes
import pkg.chart
import pkg.chart.{Goal, Series}
import std.fs

let sales = chart.line(
    [Series("Shop", [12000.0, 14500.0, 13200.0]), Series("Market", [9000.0, 9800.0, 11000.0])],
    labels: ["Jan", "Feb", "Mar"],
    title: "Sales by channel",
    goal: Goal("Target", 14000.0),
)
fs.writeText("sales.svg", sales.svg())?
fs.writeBytes("sales.png", sales.png(width: 600.0, height: 320.0)?)?
```

## The charts

- **`chart.line`**: how something changes. `isFilled` fills the room under a line, `isStacked` puts areas on each other.
- **`chart.bars`**: how much there is of each. `isStacked` puts them on each other, `isAcross` lets them go to the right, for long names.
- **`chart.parts`**: the parts of a whole as a ring, with names, shares and values beside it. From the ninth on, the smaller end of your list becomes
  "Other", so put the largest first.

A value that is not known is `chart.MISSING`: a gap in the line, no bar. `format` says how a number is written, `\{ "$" + chart.short(it) \}` for money; as
it is, 12900 becomes 12.9K. Bars and areas always begin at zero.

Names and numbers stand at the ends of lines and at bars where there is room, else in a key above. Long names are cut, and names under the chart are
left out evenly when they are too many.

## SVG or PNG

SVG is small and sharp, for pages. Most mail programs do not show it: send a PNG there. `scale: 2.0` makes it sharp on phones.

A PNG has the letters of the system. A small container has none; name a file then: `png(font: "Inter.ttf", bold: "Inter-Bold.ttf")`.

`look: .dark` is for dark pages, and a `Look` of your own has your colors. An SVG says its title and values to a screen reader; give a PNG that text
yourself, `sales.said()`.

On an Apple laptop a chart of twelve bars takes about 0.13 ms as SVG and 0.1 s as PNG of 1280 × 720 pixels, reading the fonts included.
