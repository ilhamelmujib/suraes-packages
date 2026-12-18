# Test data

- `pngsuite/`: PngSuite by Willem van Schaik (permission to copy, modify and distribute
  for any purpose, see `pngsuite/LICENSE`). `expected.txt` has what libpng gives for each
  file: the size, channels, bit depth and the SHA-256 of the pixels (`error` for the files
  libpng refuses).
- `jpeg/`: small JPEGs made from a crop of Kodak test image 23 (released by Kodak for
  unrestricted use) with `cjpeg` of libjpeg-turbo 3.2 and Pillow 13. `expected.txt` has
  what `djpeg -dct int` (libjpeg-turbo) gives for each: the size, channels and the SHA-256
  of the pixels. `cmyk_adobe.rgb` is Pillow's conversion of the CMYK file to RGB.
