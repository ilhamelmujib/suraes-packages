# scene

**Draws shapes, gradients, pictures and layers of them, on all cores and without a GPU,** and only what changed: for a canvas that moves and zooms, for thumbnails on a server, for exports. The same code draws everywhere. Uses [vector](../vector/).

```sh
suraes add scene --git https://github.com/ilhamelmujib/suraes-packages.git --dir scene
```

Not released yet: this takes what is on main. Needs Suraes 0.7.

```suraes
import pkg.scene.{Layer, Scene, Shadow, picture}
import pkg.vector.{Corners, roundRect}

fun main() {
    let s = Scene.make()
    s.begin(Layer(shadows: [Shadow(y: 4.0, blur: 8.0)]))
    s.fill(roundRect(20.0, 20.0, 200.0, 120.0, Corners.all(12.0)), .solid(0xff3366ff))
    s.end()
    let p = picture(s, 240, 160, background: 0xffffffff)
    print("{p.width} x {p.height}, {p.bytes().count} bytes")
}
```

| | |
|---|---|
| `Scene` | `fill`, `stroke`, `draw(shape, paint)`, `begin(layer)` … `end()`, `within(matrix) { … }` |
| `Paint` | `.solid(0xAARRGGBB)`, `.gradient(…)` (linear, radial, angular, diamond), `.pattern(…)` |
| `Layer` | opacity, 18 blend modes, a clip, blur, blur of what is behind, shadows outside and within |
| `picture(scene, width, height, view)` | all of it once |
| `Stage` | shows a scene through a window: `show(picture, view)` copies the tiles it has and draws the others; `put(i, command)` changes one shape, `changed(areas)` several |

A `Shape` keeps its lines while the zoom stays the same: hold on to it where the same shape is drawn again.

## Speed

`bench`, a window of 2560 × 1600 with 10,000 shapes in it at once (boxes, circles, strokes, stars, gradients, 100 shadows), Apple M5, 30 December 2026, while other programs kept half of the cores busy:

| | middle | slowest 1% |
|---|---|---|
| moved | 1.7 ms | 6.5 ms |
| one shape dragged | 9.7 ms | 12 ms |
| all drawn anew | 88 ms | 107 ms |

## Not there

- A GPU; colours wider than sRGB; `spread` of shadows is not drawn yet.
- Text: give it the outlines of the letters as paths.
