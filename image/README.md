<p align="center">
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/image-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

<h3 align="center">Images for suraes: PNG, JPEG, GIF, BMP and PPM, and tensors for models.</h3>

<p align="center">
  Reads and writes the formats of the web, resizes with a filter that is right when the<br>
  picture shrinks, and hands the pixels to <code>std.ai</code>. JPEGs decode to the same pixels as<br>
  libjpeg-turbo, bit for bit. No C library.
</p>

<p align="center">
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#what-it-does">Features</a> ·
  <a href="#guides">Guides</a> ·
  <a href="bench/">Run the benchmarks</a>
</p>

## Benchmarks

Decoding, encoding and resizing in suraes and in image-rs (Rust), Go's `image`, Pillow
(Python), stb_image (C) and sharp (Node, on libvips), on one machine (Apple M5, macOS,
median of 3 runs, each in a process of its own). Milliseconds, lower is better.
[bench/](bench/) has the programs; [bench/RESULTS.md](bench/RESULTS.md) every row, with
zune, memory and start-up.

| Workload | suraes | image-rs | Go | Pillow | stb_image | sharp |
|---|---:|---:|---:|---:|---:|---:|
| PNG decode, photograph 1920×1080 | 31.4 | **14.6** | 55.3 | 24.4 | 26.8 | 23.2 |
| PNG decode, screenshot 1920×1080 | 8.37 | **2.33** | 7.70 | 5.20 | 3.10 | 3.43 |
| JPEG decode, photograph 1920×1080 | 21.0 | **3.89** | 17.3 | 4.31 | 8.03 | 5.25 |
| JPEG decode, photograph 3840×2160 | 77.9 | **13.7** | 61.8 | 14.9 | 28.4 | 16.4 |
| PNG encode, photograph 1920×1080 | 221 | 156 | 157 | **68.8** | 159 | 114 |
| JPEG encode, photograph 1920×1080 | 33.6 | 17.0 | 27.8 | **3.66** | 10.2 | 11.1 |
| thumbnail of a 3840×2160 photograph | 36.5 | 39.3 | 51.1 | 23.8 | 53.7 | **3.96** |
| image to a 3×224×224 tensor | 2.74 | 0.07 | 0.26 | 0.35 | **0.00** | 0.40 |

**suraes is behind on speed.** Against image-rs it decodes PNG photographs at half the
speed, PNG screenshots at a third and JPEG at a sixth to a fifth, and it encodes 3 to 9
times slower than the fastest library; it is ahead of Go on
PNG photographs and of image-rs, Go and stb_image on the Lanczos thumbnail. What it has is
correctness (JPEGs decode to libjpeg-turbo's pixels, bit for bit) and no C library.

## Install

```sh
suraes add image               # or image@0.1.0
```

With suraes 0.4-dev, which cannot add by name yet:
`suraes add image --git https://github.com/ilhamelmujib/suraes-packages.git --tag image-v0.1.0 --dir image`.
The package needs suraes 0.4 for `std.compress`.

## Quick start

```suraes
import pkg.image

fun main() -> Result[(), Error] {
    let photo = image.read("photo.jpg")?              // PNG, JPEG, GIF, BMP or PPM, by what the bytes are
    let small = photo.thumbnail(256, 256)?            // fits in 256 × 256, keeps the proportions
    image.write("small.png", small)?                  // the format by the extension
    let x = small.toRgb().toTensor()                  // Float[3, h, w], 0…1: what a vision model reads
    print(x.shape)
    ok(())
}
```

<table>
  <tr>
    <td width="33%" valign="top"><b>The same pixels as libjpeg-turbo</b><br>Baseline and progressive, every sampling, restart markers, CMYK. Checked file by file against <code>djpeg</code>; the writer's files equal <code>cjpeg</code>'s.</td>
    <td width="33%" valign="top"><b>Every PNG</b><br>All color types and bit depths, palettes, <code>tRNS</code>, Adam7, checksums. All of PngSuite gives libpng's pixels, and the broken files are refused.</td>
    <td width="33%" valign="top"><b>Hostile files are errors</b><br>A size limit before any memory is spent, a check of what the file can hold, and mutated files of every format tried: no panic, no hang, no leak.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><b>Tensors</b><br><code>toTensor</code> and <code>fromTensor</code>: CHW or HWC, scaled, with a mean and a standard deviation for each channel.</td>
    <td width="33%" valign="top"><b>Resizing</b><br>Nearest, bilinear, Catmull-Rom and Lanczos3, all with the filter widened when the image shrinks, within 1 of Pillow's pixels.</td>
    <td width="33%" valign="top"><b>Size without decoding</b><br><code>sniff</code> reads the format and size from the header (PNG, JPEG, GIF, BMP, PNM, WebP).</td>
  </tr>
</table>

## What it does

| | |
|---|---|
| Read | `image.read(path)`, `image.decode(bytes, maxPixels=, orient=)` → `Image`. PNG (all color types and depths from 1 to 16 bits, palettes with `tRNS`, Adam7, the first image of an animated PNG, `gAMA` and `iCCP` kept), JPEG (baseline, extended and progressive; gray, YCbCr, RGB, CMYK and YCCK; EXIF orientation applied; ICC kept), GIF (first frame with transparency), BMP (1 to 32 bits, palettes, bit masks), PBM/PGM/PPM/PAM |
| Write | `image.write(path, img)`, `img.encoded(Format.png)`, `toPng(level=)`, `toJpeg(quality=, subsampling=)`; PNG, JPEG, BMP, PPM/PGM/PAM |
| Image | `Image.blank(w, h, channels, depth)`, `Image.make(w, h, channels, depth, bytes)`, `width` `height` `channels` `depth` `data` `icc` `gamma` `frames`, `pixel(x, y)`, `setPixel(x, y, [..])` |
| Channels | `converted(channels, depth=)`, `toGray()` `toRgb()` `toRgba()` `to8Bit()` `to16Bit()` |
| Geometry | `cropped(x, y, w, h)`, `flippedHorizontally()` `flippedVertically()`, `rotated90()` `rotated180()` `rotated270()`, `transposed()`, `oriented(exif)` |
| Resize | `resized(w, h, filter=)` with `Filter.nearest` `.bilinear` `.catmullRom` `.lanczos3`; `thumbnail(maxW, maxH)` |
| Tensors | `toTensor(layout=, mean=, std=, scale=)` → `Float[c, h, w]` or `Float[h, w, c]`; `Image.fromTensor(t, layout=, mean=, std=, scale=, depth=)` |
| Look | `image.sniff(bytes)` → `Info` (format, size, channels, depth), `image.detect(bytes)` → `Format?`, `image.formatOf(path)` |
| Errors | `ImageError`: `malformed`, `unsupported`, `tooLarge`, `argument`, `io` |

Not supported: WebP (its size can be read), arithmetic-coded, lossless or 12-bit JPEG,
run-length BMP, TIFF, and the frames after the first of a GIF or an animated PNG. Gray and
RGB images with an ICC profile keep the profile in `icc`; the pixels are not converted.

## Guides

### Samples, channels and depth

An `Image` holds `channels` samples (1 gray, 2 gray and alpha, 3 RGB, 4 RGBA) of `depth`
bits (8, or 16 as two bytes, most significant first) for every pixel, row by row from the top
left, in `data`. Decoding gives the most natural form of a file: a palette becomes RGB (or
RGBA with `tRNS`), gray of fewer than 8 bits is stretched to 8 bits, CMYK becomes RGB.
`converted` goes between forms: gray is repeated for color, color becomes gray by its luma
(Rec. 601, as JPEG does), a missing alpha is opaque, and an alpha that is not wanted is
dropped, not blended.

### Resizing

```suraes
let a = photo.resized(800, 600)?                                  // Lanczos3
let b = photo.resized(800, 600, Filter.catmullRom)?
let c = photo.thumbnail(256, 256, Filter.bilinear)?               // keeps the proportions
```

When the image gets smaller the filter is made wider by the ratio, so every source pixel
counts and detail does not turn into noise (a plain bilinear lookup does that). The
computations are in integers (16 bits of fraction), and the result is within 1 of what
Pillow's `resize` gives, for each filter. `Filter.nearest` takes the pixel at the centre,
as Pillow does, except where its float arithmetic rounds a tie down.

### Models

```suraes
let x = img.resized(224, 224, Filter.catmullRom)?.toTensor(Layout.chw, mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
// x: Float[3, 224, 224], (pixel / 255 - mean) / std
let y = Image.fromTensor(x, Layout.chw, mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])?   // back to pixels
```

`Layout.chw` is what PyTorch-style vision encoders take; `Layout.hwc` is what the image
libraries of other languages return. `toTensor` makes a `Float[?, ?, ?]`, so a model
function that expects a fixed shape takes it with `expectShape`.

### Limits and hostile files

`decode(bytes, maxPixels=100000000)` refuses an image of more pixels than that, as soon as
the header is read, and before any memory is allocated for the pixels. A file that is
too short for the pixels its header claims (more than DEFLATE, LZW or any JPEG can
pack into it) is refused the same way, so a few bytes cannot ask for gigabytes. Every
failure is an `ImageError`; a damaged file is an error, not a panic, and never a hang
(the decoders are fuzzed with bytes flipped, replaced, cut, repeated and removed in every
file of the tests). `tests/fuzz_test.sur` runs this; `FUZZ_ITERS=2000 suraes test
tests/fuzz_test.sur` mutates each file 2000 times.

### Exactness

- **JPEG decoding is libjpeg-turbo's** with its default settings (the "islow" transform
  and "fancy" upsampling): every test file decodes to the same bytes as `djpeg -dct int`,
  tolerance 0. CMYK is converted to RGB as Pillow does (within 1 of its rounding).
- **JPEG encoding is `cjpeg -dct int`**: the same bytes for 4:4:4, 4:2:2 and 4:2:0, gray,
  and every quality from 1 to 100 (below 24 the tables are kept at 255 as `cjpeg -baseline`
  does). A file it writes opens everywhere.
- **PNG decoding** gives libpng's pixels for every file of PngSuite.
- **PNG encoding** chooses the filter of each row with the usual sum of absolute values and
  compresses the rows with DEFLATE from `std.compress`; the files are read by libpng and
  by Pillow.

### Notes

- The inner loops (the PNG filters, the JPEG transforms, resizing) read and write the
  lists' memory directly, with `unsafe`, as `std.crypto` and `std.compress` do, after
  checking the sizes once for each row or block. The package does not call C, and it
  does not build for `wasm32-wasi`.
- `std.compress` writes DEFLATE at the same sizes as zlib (a PNG of a photograph comes out
  smaller than zlib's, since `filtered=true` drops matches of 5 bytes or fewer, as zlib's
  `Z_FILTERED` does) and reads it at 2 to 3 times the speed it did before this package.

## What the numbers say

[bench/RESULTS.md](bench/RESULTS.md) has every row with the sizes, memory and where suraes
loses. In short: it is slower than the libraries it was measured against, by 2 to 3.5
times on PNG decoding and 5 to 6.5 times on JPEG decoding against image-rs, and it uses more memory; the
thumbnail with Lanczos is the one workload where it is ahead of most of them.
