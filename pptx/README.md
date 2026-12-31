# pptx

PowerPoint decks (`.pptx`), in Suraes alone: made out of titles, lists, tables and pictures, and the text of any deck.

```sh
suraes add pptx               # writes pptx = "0.1" in suraes.toml
```

## Make a deck

```suraes
import pkg.pptx
import pkg.pptx.{Bullets, Columns, Image, Slide, Table, Title}

let deck = pptx.deck(title: "Sales in 2026", author: "Ana Nobody") [
    Title("Sales in 2026", "Ana Nobody"),
    Slide("What went well", notes: "Be short") [
        Columns [
            Bullets(["More orders", "\tmost from Jakarta", "Fewer returns"]),
            Image(fs.readBytes("chart.png")?, text: "Orders by month"),
        ],
    ],
    Slide("Figures") [ Table(rows, header: ["City", "Orders"], align: [.left, .right]) ],
]?
deck.write("sales.pptx")?        // or deck.bytes(), with pptx.CONTENT_TYPE for a response
```

You say what is on a slide, and not where. Things stand below each other, or beside each other in `Columns`, with letters as large as there is room for. A list or a table that
is too long goes on on the next slide, under the same title, a table with its header again.

| On a slide | |
|---|---|
| `Text`, `Rich([Piece(…)])` | a paragraph, with bold, italic, colors and links |
| `Bullets`, `Numbers` | a list; an item that begins with a tab lies deeper |
| `Table` | rows of texts, the columns as wide as they need |
| `Image` | PNG, JPEG or GIF; its `text` is for people who do not see it |
| `Columns`, `Column` | beside each other, and below each other in one of them |

`Title` is the first slide and `Section` one between two parts. The titles and lists are real ones, so they are in the outline, and a person can go on working with the deck.

```suraes
pptx.deck(slides, theme: pptx.Theme(accent: "#b3261e", font: "Georgia"), isWide: false, hasNumbers: false, language: "id-ID")
```

## Read a deck

```suraes
for s in (pptx.open("theirs.pptx")?).slides()? {
    print(s.title, s.text, s.notes)     // s.tables, s.pictures, s.isHidden
}
```

`text()` is all of it in one piece, for a search index or a model that is to read it.

## Good to know

- Every part of the decks it makes was checked against the schemas of the standard (ECMA-376), python-pptx opens them, and the preview of macOS shows them right. **Not tried: PowerPoint itself**,
  Keynote, LibreOffice and Google Slides.
- 162 decks, the test files of Apache POI and python-pptx, were read beside python-pptx: none of the 23,322 words that it finds is missing. The slowest took 0.2 s. The 11 that are broken files were
  refused.
- Fonts are not in the file: a computer without the font takes another. How much fits is reckoned with the widths of Arial.
- No animations, no charts of PowerPoint (draw one as a picture), and no filling in of somebody's template yet. What is written in charts and SmartArt is not read.

PowerPoint is a trademark of Microsoft. This package is not from Microsoft, nor approved by it.
