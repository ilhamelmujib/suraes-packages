# signature

A place to sign with a finger, a pen or the mouse, and the signature as SVG or PNG. For apps made with [`ui`](../ui/README.md).

```sh
suraes add signature       # writes signature = "0.1" in suraes.toml
```

```suraes
import pkg.signature.{Pad, SignaturePad}

// beside your state
pad = Pad()

// in the view
SignaturePad(pad, hint: "Sign here")
Button("Clear") { pad.clear() }

// when it is done
if pad.sign.reach > 100.0 { send(pad.sign.png()) }
```

The line is smooth, and thinner where the finger went fast, as with ink. A pen that feels how hard it is pressed decides the width itself.

`pad.undo()` takes the last stroke away. `reach` is how far the line went, so that a slip of the finger is not taken for a name.

## Keeping it

- `pad.sign.svg(color: "#101828")`: sharp at any size, for a page or a printer.
- `pad.sign.png(scale: 3.0)`: cut to the ink, and clear where there is none, so that it can lie over a form.
- `pad.sign` itself is a small value with `@derive(Json)`. Keep it to draw the signature again at any size or in another color: `SignatureView(sign)`. All three can
  be made on a server as well.

The width of the line is a `Nib(thin: 0.9, thick: 2.8)`, in points.

## For who cannot draw

A screen reader says only whether it is signed. Give another way beside it, such as a field for the name.

## Not in it

A signature that a court takes. This is a picture of a name: it does not say who drew it, or that the paper was not changed after.

See [the example](examples/sign.sur).
