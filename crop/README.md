# crop

Lets people choose which part of a picture is kept: for a round face in a profile, a wide picture above an article, a photo of a receipt. For apps made with
[`ui`](../ui/README.md).

```sh
suraes add crop            # writes crop = "0.1" in suraes.toml
```

```suraes
import pkg.crop
import pkg.crop.{Crop, CropTools, Cropper}

// beside your state
picture = crop.picture(bytes)?
kept = Crop(ratio: 1.0, isRound: true)

// in the view
Cropper(picture, kept) { kept = it }
CropTools(picture, kept) { kept = it }       // straighten, turn, mirror

// when it is right
let face = picture.cut(kept, maxSize: 512).toJpeg()
```

The frame stays and the picture moves under it: with a finger or the mouse, zoomed with two fingers or the wheel, turned with two fingers. With the keyboard:
arrows, `+`, `-`, and `r` for a quarter. The frame is always full; the picture cannot be moved out of it. What is cut out is what was seen in the frame.

`crop.picture` reads PNG, JPEG, WebP and GIF, and a photo from a phone stands upright.

## The shape

`ratio` is the width for a height of 1: `1.0` is a square, `16.0 / 9.0` wide, `4.0 / 5.0` upright, and `0.0` the picture's own shape. `isRound` shows a circle; what
is cut out is its square, since a JPEG has no round corners: give the view that shows it a `radius`. To let people choose, put a `Segmented` below it that sets
`kept.ratio`, as in [the example](examples/face.sur).

## Cutting later

A `Crop` is only a few numbers, `@derive(Json)`, and the same for any size of the picture. Keep it with the original to let people change their mind, or
choose on a small copy and cut the large one: `kept.frame(width, height)` has the place, the size and the four `corners` in the pixels of a picture that is
`width` by `height`.

`cut` never makes a picture larger than that part was, and no side longer than `maxSize`.

## Limits

- No filters, no free frame with corners to pull.
- Of an animation the first picture is cut.
- Tried with the mouse and fingers of tests, not yet on a phone.

On an Apple laptop showing a photo of 13 megapixels at a slant takes about 7 ms for 800 × 1600 pixels, and cutting it to 2,048 pixels 55 ms.
