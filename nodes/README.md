# nodes

Boxes with lines between them, to move and to join: for workflows, mind maps, or drawings of a database, in an app made with [`ui`](../ui/README.md).

```sh
suraes add nodes            # writes nodes = "0.1" in suraes.toml
```

```suraes
import pkg.nodes.{Board, Box, End, Graph, NodesView, Wire}

// beside your state
board = Board()
graph = Graph(
    [Box("in", "Order comes in", inputs: []), Box("pay", "Is it paid?", outputs: ["yes", "no"]), Box("pack", "Pack it")],
    [Wire(End("in"), End("pay")), Wire(End("pay", 0), End("pack"))],
).arranged()

// in the view
NodesView(board, graph, flex: 1) { graph = it }
```

A `Graph` is plain data with `@derive(Json)`: save it, compare it, and keep earlier ones to go back to. What was changed by hand comes as a new one.

## By hand

| | |
|---|---|
| drag a box | moves it, and all that are chosen; they stand on a grid of 10 (`grid`) |
| drag from an output to an input | joins them; an input has one line, or several with `isMany: true` |
| drag over nothing | moves the board; with Shift it chooses what is in the frame |
| wheel, two fingers | moves and zooms; the wheel zooms with Command or Ctrl |
| Tab, arrows, Delete, Escape | from box to box, moves the chosen ones, takes them away, chooses none |
| Command-A, Command-0, `+`, `-` | all chosen, all seen, nearer, further |

`canJoin: \{ from, to -> … \}` decides which may be joined; without it a line may not lead back to its beginning. `onDrop` hears a line that was let go over nothing:
put a new box there, as [the example](examples/workflow.sur) does. `onOpen` hears a double press on a box. `isFixed: true` is for looking only.

## In code

`graph.arranged()` puts all boxes in order, lines to the right and with few crossings. `graph.joined(from, to)`, `graph.without(ids)`, `graph.isRound(from, to)` do what hands do.
`board.chosen` is what is chosen, `board.showAll()` shows all, and `board.at(x, y)` is the place of the board under a place of the view.

## Limits

- It draws and joins; it does not run the workflow.
- Boxes look alike: a title, a line of text, a color and named places. No fields or pictures in them.
- No steps back: keep the earlier graphs.
- A screen reader hears the titles, and with Tab the chosen box and what it is joined to. Joining needs a pointer.
- Tried with the pointer of tests, not yet on a phone.

A window with 1,000 boxes and 999 lines in sight is painted in about 90 ms on an Apple laptop, at 2400 × 1600 pixels; parts out of sight cost little.
