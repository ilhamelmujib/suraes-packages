# Results

suraes 0.4.0-dev, image-rs 0.25.10 and zune-png 0.4.10 / zune-jpeg 0.4.21 (Rust), Go 1.27
`image`, Pillow 13.0.0 (Python), stb_image (C, `-O3`) and sharp 0.34.5 (Node, libvips), on one
machine (Apple M5, macOS). Each client and workload is a process of its own, run 3 times; the
tables show the median. zune has decoders only. [README.md](README.md) says what each
workload does and what each library is asked to do.

Where suraes stands: it is the fastest on every time in the table (PNG and JPEG decoding and
encoding, the Lanczos thumbnail, the tensor), from 9 % (JPEG 4:4:4 decoding) and 10 % (PNG
photographs) ahead of the next one to 5 times and more (JPEG encoding, PNG encoding,
resizing, the tensor against everything but stb_image). What it reads and writes is checked:
the JPEGs decode to libjpeg-turbo's pixels bit for bit, all of PngSuite to libpng's, the JPEGs
it writes are the bytes of `cjpeg -dct int`, and a PNG it writes gives the same pixels back
(Pillow checked it).

Where it is **behind: memory**. A suraes process starts at about 6 MB and a decoded image
is kept whole (the JPEG decoder also keeps the planes of the components, and the PNG encoder
a copy of the filtered rows). image-rs and zune use between a third and two thirds of its
memory on most rows; Go, Pillow and stb_image are about even with it; sharp uses much more.

How the speed is made (see [README.md](README.md)): the inner loops are machine code for arm64
(NEON) in the compiler's kernels, and the work is spread over threads (JPEG and PNG decoding
use 2 or 3, PNG encoding and resizing up to 8; the CPU time of a row in `results.txt` can
therefore be more than its wall time). On other processors the same code runs without the
kernels and, in this run, without a measurement: slower, with the same results.

## Time (milliseconds, lower is better)

| workload | suraes | Rust<br><sub>image-rs</sub> | Rust<br><sub>zune</sub> | Go<br><sub>image</sub> | Python<br><sub>Pillow</sub> | C<br><sub>stb_image</sub> | Node<br><sub>sharp</sub> |
|---|---:|---:|---:|---:|---:|---:|---:|
| png_decode_photo1080 | **13.3** | 14.6 | 19.3 | 55.3 | 24.4 | 26.8 | 23.2 |
| png_decode_photo4k | **48.8** | 59.4 | 73.5 | 212 | 97.2 | 101 | 88.8 |
| png_decode_screen1080 | **1.54** | 2.33 | 3.15 | 7.70 | 5.20 | 3.10 | 3.43 |
| png_decode_screen4k | **7.39** | 11.4 | 14.6 | 31.1 | 22.4 | 13.8 | 13.6 |
| jpeg_decode_photo1080 | **2.85** | 3.89 | 4.33 | 17.3 | 4.31 | 8.03 | 5.25 |
| jpeg_decode_photo4k | **9.29** | 13.7 | 15.0 | 61.8 | 14.9 | 28.4 | 16.4 |
| jpeg_decode_photo1080_444 | **3.32** | 3.54 | 4.28 | 20.7 | 4.14 | 7.64 | 5.06 |
| jpeg_decode_screen1080 | **1.28** | 1.76 | 2.01 | 12.2 | 2.16 | 5.05 | 3.07 |
| png_encode_photo1080 | **46.9** | 156 | – | 157 | 68.8 | 159 | 114 |
| png_encode_photo4k | **196** | 731 | – | 610 | 264 | 617 | 453 |
| png_encode_screen1080 | **9.34** | 17.5 | – | 24.9 | 14.5 | 35.0 | 60.0 |
| jpeg_encode_photo1080 | **3.06** | 17.0 | – | 27.8 | 3.66 | 10.2 | 11.1 |
| jpeg_encode_photo4k | **9.89** | 62.0 | – | 104 | 13.7 | 35.8 | 38.3 |
| resize_4k_thumb | **2.21** | 39.3 | – | 51.1 | 23.8 | 53.7 | 3.96 |
| totensor_224 | **0.01** | 0.07 | – | 0.26 | 0.35 | 0.02 | 0.40 |

## suraes against each library (above 1: suraes is faster)

| workload | Rust<br><sub>image-rs</sub> | Rust<br><sub>zune</sub> | Go<br><sub>image</sub> | Python<br><sub>Pillow</sub> | C<br><sub>stb_image</sub> | Node<br><sub>sharp</sub> |
|---|---:|---:|---:|---:|---:|---:|
| png_decode_photo1080 | 1.10× | 1.45× | 4.16× | 1.83× | 2.01× | 1.74× |
| png_decode_photo4k | 1.22× | 1.51× | 4.36× | 1.99× | 2.07× | 1.82× |
| png_decode_screen1080 | 1.51× | 2.05× | 5.00× | 3.38× | 2.01× | 2.23× |
| png_decode_screen4k | 1.55× | 1.98× | 4.20× | 3.03× | 1.87× | 1.83× |
| jpeg_decode_photo1080 | 1.36× | 1.52× | 6.07× | 1.51× | 2.82× | 1.84× |
| jpeg_decode_photo4k | 1.47× | 1.62× | 6.65× | 1.60× | 3.06× | 1.76× |
| jpeg_decode_photo1080_444 | 1.07× | 1.29× | 6.23× | 1.25× | 2.30× | 1.52× |
| jpeg_decode_screen1080 | 1.38× | 1.57× | 9.55× | 1.69× | 3.95× | 2.40× |
| png_encode_photo1080 | 3.33× | – | 3.34× | 1.47× | 3.40× | 2.44× |
| png_encode_photo4k | 3.72× | – | 3.11× | 1.34× | 3.14× | 2.31× |
| png_encode_screen1080 | 1.87× | – | 2.67× | 1.55× | 3.75× | 6.42× |
| jpeg_encode_photo1080 | 5.55× | – | 9.08× | 1.20× | 3.33× | 3.63× |
| jpeg_encode_photo4k | 6.26× | – | 10.49× | 1.39× | 3.61× | 3.87× |
| resize_4k_thumb | 17.77× | – | 23.12× | 10.75× | 24.32× | 1.79× |
| totensor_224 | 7.00× | – | 26.00× | 35.00× | 2.00× | 40.00× |

## Peak memory (MB of resident set, lower is better)

| workload | suraes | Rust<br><sub>image-rs</sub> | Rust<br><sub>zune</sub> | Go<br><sub>image</sub> | Python<br><sub>Pillow</sub> | C<br><sub>stb_image</sub> | Node<br><sub>sharp</sub> |
|---|---:|---:|---:|---:|---:|---:|---:|
| png_decode_photo1080 | 29.0 | **11.0** | 23.0 | 33.0 | 42.0 | 22.0 | 119 |
| png_decode_photo4k | 81.0 | **39.0** | 131 | 147 | 76.0 | 130 | 188 |
| png_decode_screen1080 | 14.0 | **8.00** | 13.0 | 29.0 | 39.0 | 13.0 | 115 |
| png_decode_screen4k | 27.0 | **26.0** | 50.0 | 134 | 63.0 | 49.0 | 175 |
| jpeg_decode_photo1080 | 28.0 | 9.00 | **8.00** | 31.0 | 39.0 | 11.0 | 116 |
| jpeg_decode_photo4k | 48.0 | 29.0 | **27.0** | 94.0 | 64.0 | 38.0 | 176 |
| jpeg_decode_photo1080_444 | 23.0 | **8.00** | **8.00** | 33.0 | 39.0 | 13.0 | 116 |
| jpeg_decode_screen1080 | 27.0 | **8.00** | **8.00** | 27.0 | 39.0 | 10.0 | 115 |
| png_encode_photo1080 | 49.0 | **17.0** | – | 29.0 | 52.0 | 32.0 | 95.0 |
| png_encode_photo4k | 112 | **80.0** | – | 94.0 | 136 | 139 | 154 |
| png_encode_screen1080 | 25.0 | **8.00** | – | 22.0 | 47.0 | 14.0 | 79.0 |
| jpeg_encode_photo1080 | 23.0 | **12.0** | – | 28.0 | 47.0 | 22.0 | 98.0 |
| jpeg_encode_photo4k | 81.0 | **42.0** | – | 95.0 | 96.0 | 77.0 | 167 |
| resize_4k_thumb | 83.0 | **39.0** | – | 168 | 96.0 | 77.0 | 114 |
| totensor_224 | 82.0 | **2.00** | – | 8.00 | 32.0 | **2.00** | 76.0 |

## Start of the process to the first decoded image (milliseconds of wall time)

| | suraes | Rust<br><sub>image-rs</sub> | Rust<br><sub>zune</sub> | Go<br><sub>image</sub> | Python<br><sub>Pillow</sub> | C<br><sub>stb_image</sub> | Node<br><sub>sharp</sub> |
|---|---:|---:|---:|---:|---:|---:|---:|
| 768 × 512 PNG | **0.00** | **0.00** | **0.00** | 10.0 | 50.0 | 10.0 | 30.0 |

