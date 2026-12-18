# Changelog

## 0.1.0

The first release.

- **Reads** PNG (every color type and bit depth from 1 to 16, palettes with `tRNS`, Adam7
  interlacing, checksums, `gAMA`/`sRGB` and `iCCP` kept as `gamma` and `icc`, the first
  image of an animated PNG), JPEG (baseline, extended sequential and progressive; gray,
  YCbCr, RGB, CMYK and YCCK; any sampling factors; restart markers; EXIF orientation and
  ICC profile; the same pixels as libjpeg-turbo, bit for bit), GIF (the first frame,
  with its transparency, and the number of frames), BMP (1 to 32 bits, palettes, bit
  masks, bottom-up and top-down) and Netpbm (P1 to P7, any maximum up to 65535).
- **Writes** PNG (adaptive filters, levels 0 to 9, 8 and 16 bits, gray to RGBA), JPEG
  (baseline, quality 1 to 100, 4:4:4, 4:2:2 or 4:2:0; the same file as `cjpeg -dct int`),
  BMP and PPM/PGM/PAM.
- **`Image`**: channels (1 to 4) and depth (8 or 16), `pixel`/`setPixel`, `converted`,
  `toGray`/`toRgb`/`toRgba`, `cropped`, `flippedHorizontally`/`flippedVertically`,
  `rotated90`/`180`/`270`, `transposed`, `oriented` (EXIF 1 to 8), `resized` (nearest,
  bilinear, Catmull-Rom and Lanczos3, with the filter widened when the image shrinks, the
  pixels of Pillow's `resize` within 1), `thumbnail`.
- **Tensors**: `toTensor` (CHW or HWC, scale, per-channel mean and std) and `fromTensor`,
  for `std.ai` models and the training samples.
- **`sniff`** reads the format, size and channels from the header only (WebP included),
  `detect` the format from the first bytes; `read` and `write` choose the format by the
  file name.
- **Hostile files** give an `ImageError` (`malformed`, `unsupported`, `tooLarge`,
  `argument`, `io`): the size is checked against `maxPixels` and against what the file
  could hold before memory is allocated; the decoders were fuzzed with mutated files
  (bits flipped, bytes replaced, cut, repeated) with no panic, no hang and no leak.
- **Tested** against PngSuite (all 175 files, the same pixels as libpng, and the 14 broken
  ones refused), 42 JPEGs made by libjpeg-turbo in every layout (the same pixels as
  `djpeg`), Pillow's BMP, PNM, GIF, APNG and orientation files, Pillow's resizes, and the
  JPEG encoder against `cjpeg`.
- Needs suraes 0.4: `std.compress` (DEFLATE, zlib, CRC-32). Not read: WebP (its size can be),
  arithmetic-coded, lossless or 12-bit JPEG, run-length BMP, TIFF, the frames of an
  animation after the first. Not for the `wasm32-wasi` target (the inner loops read the
  lists' memory directly).
