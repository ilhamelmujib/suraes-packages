# diagram

Drawings out of a few lines of text, in Suraes alone: flow charts, sequence and class drawings, placed by themselves, in an app made with
[`ui`](../ui/README.md) or as SVG. The text is written as for Mermaid, so the drawings in your documents and in the answers of a language model come out too.

```sh
suraes add diagram            # writes diagram = "0.1" in suraes.toml
```

## In an app

```suraes
import pkg.diagram.{Diagram}

Diagram("flowchart LR
  idea[An idea] --> good\{Is it good?\}
  good -->|yes| build[Build it]
  good -->|no| idea")
```

It has the colors of the app, light and dark, follows the size of text the reader chose, and becomes smaller where there is less room. With
`isScrolling: true` it keeps its size and moves under the finger. A screen reader says what goes to what. Text that is no drawing is shown as it is.

A large drawing in a view that is built often is better read once: `let p = figure.read(text)?`, and then `Shown(p)`.

## In a page

```suraes
import pkg.diagram.figure

figure.svg(text)?                                   // <svg …>
figure.svg(text, look: .dark)?
figure.svg(text, look: Look(box: "#e8f0ff", edge: "#88a"))?     // import pkg.diagram.svg.{Look}
figure.read(text)?.said                             // An idea to Is it good?; …
```

`pkg.diagram.figure` needs no screen, no browser and no script. A mistake has a line: `diagram: “]” is missing (line 2)`.

## What it draws

- **`flowchart`, `graph`**: the shapes in brackets and the usual ones by name (`a@\{ shape: diam \}`; others become boxes), all arrows with their words and
  lengths, groups within groups, the four ways to go, `classDef`, `class`, `style` and `linkStyle`. The `direction` of a single group is not followed.
- **`sequenceDiagram`**: people and boxes, all arrows, who is at work, notes, `loop`, `alt`, `par` and the other frames, `rect`, `box`, `autonumber`.
- **`classDiagram`**: members, generic types, all relations with their counts and words, namespaces and notes.

Of 1,368 drawings of these three kinds from the documentation and the tests of Mermaid it reads 1,356; most of the others have a drawing of another kind
in them. Other kinds, such as `erDiagram`, `stateDiagram`, `gantt` and `pie`, are not known. Links and scripts in a drawing are left out.

## How they are placed

`pkg.diagram.layered` puts things in layers so that arrows go one way, cross little and are short, with the network simplex method, as `dot` of Graphviz
does. It can be used by itself: `arrange(items, links, groups, .down)` has a place for each thing and a line for each arrow.

On an Apple laptop half of the drawings above take less than 0.2 ms, and nine of ten less than 0.7 ms, reading and SVG together. One of 100 things
and 150 arrows without any order takes 0.2 seconds, and one of 500 and 700 takes 2.3.

Mermaid is a project of its own that this package does not come from.
