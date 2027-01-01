# undo

Steps back and forward for any value: a document, a drawing, a form. It knows which changes belong together, and whether there is something to save.

```sh
suraes add undo            # writes undo = "0.1" in suraes.toml
```

```suraes
import pkg.undo

let steps = undo.history(doc)
steps.put(changed, "Move")         // steps.now is `changed`
steps.undo()                       // steps.now is `doc` again
steps.redo()

Button("Undo {steps.undoName}") { steps.undo() }.disabled(!steps.canUndo)
```

Keep the whole value in it, not what changed. Lists and maps share what stayed the same, so a step of a large document takes little room.

## Changes that are one step

Somebody who types a title, or drags a box, makes many small changes and wants one step:

```suraes
steps.put(doc, "Typing", join: "title")         // one step while no more than a second is between them
steps.put(doc, "Move", join: "box 7")
steps.seal()                                    // the finger is lifted: the next is a step of its own
```

## Something to save

`steps.saved()` says that the value of now is in the file. `steps.isChanged` is then false until something changes, and false again when those changes were taken
back. `steps.reset(other)` is for when another file is opened.

200 steps are kept; `undo.history(doc, limit: 1000)` for more.

## Not in it

- Taking back only your own changes where several people write: see [merge](../merge/README.md).
- Keeping the steps when the app is closed.
- The keys: in an app with `ui` bind Command or Ctrl with Z to `steps.undo()`.

See [the example](examples/list.sur).
