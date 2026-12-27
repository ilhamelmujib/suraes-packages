# Changelog

## 0.1.4

- Runs on Suraes 0.7 too.

## 0.1.3

- Works with Suraes 0.6 too (`suraes = ">=0.4, <0.7"`). No change in the code.

## 0.1.2

- Works with Suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.1.1

Speed: the package is now the fastest on every workload of `bench/` (15 of them) against
image-rs, zune, Go, Pillow, stb_image and sharp; the results, unchanged by it, stay exact.

| workload (ms, Apple M5) | before | now |
|---|---:|---:|
| PNG decode, photograph 1080p / 4K | 31.4 / 115 | 13.3 / 48.8 |
| PNG decode, screenshot 1080p / 4K | 8.37 / 35.6 | 1.54 / 7.39 |
| JPEG decode, photograph 1080p / 4K | 21.0 / 77.9 | 2.85 / 9.29 |
| JPEG decode, 4:4:4 1080p / screenshot | 22.4 / 12.0 | 3.32 / 1.28 |
| PNG encode, photograph 1080p / 4K | 221 / 1019 | 46.9 / 196 |
| PNG encode, screenshot 1080p | 48.4 | 9.34 |
| JPEG encode, photograph 1080p / 4K | 33.6 / 127 | 3.06 / 9.89 |
| thumbnail of 4K to 256×144 (Lanczos3) | 36.5 | 2.21 |
| image to a 3×224×224 tensor | 2.74 | 0.01 |

- NEON kernels (the compiler's `@kernel`, as in `std.crypto`) for the JPEG Huffman decoding,
  the inverse transform, the upsampling and the color conversion, the removal of the
  stuffing, the JPEG encoder (conversion, transform, quantization, Huffman), PNG
  unfiltering, the CRC-32 (the hardware instructions), a DEFLATE reader, the passes of
  resizing and the conversion of samples to floats. Each has a portable body in the package
  that gives the same bytes, which runs on the other processors (no kernel there, so slower).
- JPEG and PNG decoding in steps over threads (the entropy decoding in the calling thread, the
  transform and the conversion in two others); the PNG decoder unfilters in the buffer of
  the inflated data and keeps no copy of the compressed one; PNG encoding compresses bands of
  rows on several threads, as pieces of one zlib stream; resizing and JPEG encoding use
  threads for bands of rows.
- The JPEG decoder keeps the fast Huffman table at 11 bits and does the whole symbol in
  it, as libjpeg-turbo does, with 64-bit refills.
- Behind on memory: the JPEG decoder and the PNG encoder keep buffers for each thread, and
  a Suraes process starts at about 6 MB.
- Needs the Suraes that follows 0.4.0 (`@kernel` entries, `std.compress.deflate(…, last=)`,
  big byte lists from fresh pages, `Float[a, b, c]` data at an address).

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
- Needs Suraes 0.4: `std.compress` (DEFLATE, zlib, CRC-32). Not read: WebP (its size can be),
  arithmetic-coded, lossless or 12-bit JPEG, run-length BMP, TIFF, the frames of an
  animation after the first. Not for the `wasm32-wasi` target (the inner loops read the
  lists' memory directly).
