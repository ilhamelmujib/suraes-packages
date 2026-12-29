# vector

**Paths of lines and curves:** drawn, measured, stroked, and combined with each other while curves stay curves. Pure Suraes, no other package.

```sh
suraes add vector --git https://github.com/ilhamelmujib/suraes-packages.git --dir vector
```

Not released yet: this takes what is on main. Needs Suraes 0.7.

```suraes
import pkg.vector.{Corners, Stroke, combine, ellipse, outlined, roundRect, svgData}

fun main() {
    let card = roundRect(0.0, 0.0, 200.0, 120.0, Corners.all(16.0), smooth: 0.6)
    let hole = ellipse(150.0, 20.0, 30.0, 30.0)
    print(svgData(combine([card, hole], .subtract)))
    print(svgData(outlined(hole, Stroke(4.0))))
}
```

| | |
|---|---|
| `Path` | `move`, `line`, `curve`, `bend`, `arc`, `close`; `bounds()` around the curves and not their handles, `length()`, `placeAt(long)`, `nearest(p)`, `contains(p, rule)`, `moved(matrix)`, `contours()` |
| `rect`, `roundRect`, `ellipse`, `polygon`, `star`, `rounded` | shapes; corners can flow into their sides (`smooth`), ellipses can be slices and rings |
| `combine(paths, .union)` | also `.subtract`, `.intersect`, `.exclude` |
| `simplified(path)` | the same area without parts over each other |
| `stroked(path, Stroke(…))` | the lines to fill for a pen with caps, joins and dashes |
| `outlined(path, Stroke(…))` | the same as a path with few curves |
| `fitted(points, near)`, `simpler(path, near)` | few curves through many points: a pencil, or a path with too many |
| `parseSvg(d)`, `svgData(path)` | path data of SVG |

## Good to know

- y goes down, angles go clockwise.
- `combine` works on a grid of 2^26 steps across all shapes together: details smaller than about a fifty-thousandth of the whole are lost.
- An open part of a path counts as closed where areas are asked for.

## Not there

- Offsetting a closed shape by itself (`outlined` and `combine` together do it).
