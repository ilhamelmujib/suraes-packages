# blur

A picture in about 25 bytes: sent with a list, and shown blurred in its place until the real one is there. It needs no other package, so a server can make it with
[image](../image/README.md) and an app can show it with [`ui`](../ui/README.md).

```sh
suraes add blur            # writes blur = "0.1" in suraes.toml
```

On the server, once for each picture, kept beside it:

```suraes
let photo = image.read("beach.jpg")?.toRgb().to8Bit()
let small = blur.of(photo.data, photo.width, photo.height, channels: 3)      // "1QcSHQRnh493V4dIh4eXh1h4kJUI"
```

In the app, under the real picture:

```suraes
// once, beside your state
if let p = blur.pixels(small) { under = Image.fromRgba(p.width, p.height, p.rgba) }

// in the view; the clear color leaves out the gray box of a picture that is still loading
Stack [
    ui.Image(.decoded(under), height: 240, fit: .fill)
    ui.Image(.url(address), height: 240, fit: .cover, bg: Color("#00000000"))
]
```

`blur.color(small)` is its color on the whole, for a place that shows only that. `blur.ratio(small)` is about its width for a height of 1; send the real size where
the place must not jump.

The text is a [ThumbHash](https://github.com/evanw/thumbhash) in base64, which others read as well. It knows the shape of a picture and where it is clear.

## BlurHash

For pictures whose [BlurHash](https://github.com/woltapp/blurhash) another program made: `blur.blurHash(text, width: 32, height: 24)`. `blur.toBlurHash` makes one.
It does not know the shape, and what is clear counts as it is colored, or as black.

## Good to know

People can tell a face or a place in a blurred picture at times. Do not use it to hide something.

See [the example](examples/small.sur), which shows one in the terminal.
