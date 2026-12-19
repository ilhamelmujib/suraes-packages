# Results

suraes 0.4.0-dev, image-rs 0.25.10 and zune-png 0.4.10 / zune-jpeg 0.4.21 (Rust), Go 1.27
`image`, Pillow 13.0.0 (Python), stb_image (C, `-O3`) and sharp 0.34.5 (Node, libvips), on one
machine (Apple M5, macOS). Each client and workload is a process of its own, run 3 times; the
tables show the median. zune has decoders only. [README.md](README.md) says what each
workload does and what each library is asked to do.

Where suraes loses: almost everywhere. Against image-rs it decodes PNG photographs at
half the speed, PNG screenshots at a third and JPEG at a sixth to a fifth, and it encodes
3 to 9 times slower than the fastest library. It is
ahead of Go on PNG photographs and ahead of image-rs, Go and stb on the Lanczos thumbnail;
sharp's thumbnail, which shrinks while it reads, is 9 times faster than all of them. Its
tensor conversion and memory are behind too.

## Time (milliseconds, lower is better)

| workload | suraes | Rust<br><sub>image-rs</sub> | Rust<br><sub>zune</sub> | Go<br><sub>image</sub> | Python<br><sub>Pillow</sub> | C<br><sub>stb_image</sub> | Node<br><sub>sharp</sub> |
|---|---:|---:|---:|---:|---:|---:|---:|
| png_decode_photo1080 | 31.4 | **14.6** | 19.3 | 55.3 | 24.4 | 26.8 | 23.2 |
| png_decode_photo4k | 115 | **59.4** | 73.5 | 212 | 97.2 | 101 | 88.8 |
| png_decode_screen1080 | 8.37 | **2.33** | 3.15 | 7.70 | 5.20 | 3.10 | 3.43 |
| png_decode_screen4k | 35.6 | **11.4** | 14.6 | 31.1 | 22.4 | 13.8 | 13.6 |
| jpeg_decode_photo1080 | 21.0 | **3.89** | 4.33 | 17.3 | 4.31 | 8.03 | 5.25 |
| jpeg_decode_photo4k | 77.9 | **13.7** | 15.0 | 61.8 | 14.9 | 28.4 | 16.4 |
| jpeg_decode_photo1080_444 | 22.4 | **3.54** | 4.28 | 20.7 | 4.14 | 7.64 | 5.06 |
| jpeg_decode_screen1080 | 12.0 | **1.76** | 2.01 | 12.2 | 2.16 | 5.05 | 3.07 |
| png_encode_photo1080 | 221 | 156 | – | 157 | **68.8** | 159 | 114 |
| png_encode_photo4k | 1019 | 731 | – | 610 | **264** | 617 | 453 |
| png_encode_screen1080 | 48.4 | 17.5 | – | 24.9 | **14.5** | 35.0 | 60.0 |
| jpeg_encode_photo1080 | 33.6 | 17.0 | – | 27.8 | **3.66** | 10.2 | 11.1 |
| jpeg_encode_photo4k | 127 | 62.0 | – | 104 | **13.7** | 35.8 | 38.3 |
| resize_4k_thumb | 36.5 | 39.3 | – | 51.1 | 23.8 | 53.7 | **3.96** |
| totensor_224 | 2.74 | 0.07 | – | 0.26 | 0.35 | **0.00** | 0.40 |

## suraes against each library (above 1: suraes is faster)

| workload | Rust<br><sub>image-rs</sub> | Rust<br><sub>zune</sub> | Go<br><sub>image</sub> | Python<br><sub>Pillow</sub> | C<br><sub>stb_image</sub> | Node<br><sub>sharp</sub> |
|---|---:|---:|---:|---:|---:|---:|
| png_decode_photo1080 | 0.47× | 0.62× | 1.76× | 0.78× | 0.85× | 0.74× |
| png_decode_photo4k | 0.52× | 0.64× | 1.85× | 0.85× | 0.88× | 0.77× |
| png_decode_screen1080 | 0.28× | 0.38× | 0.92× | 0.62× | 0.37× | 0.41× |
| png_decode_screen4k | 0.32× | 0.41× | 0.87× | 0.63× | 0.39× | 0.38× |
| jpeg_decode_photo1080 | 0.18× | 0.21× | 0.82× | 0.20× | 0.38× | 0.25× |
| jpeg_decode_photo4k | 0.18× | 0.19× | 0.79× | 0.19× | 0.37× | 0.21× |
| jpeg_decode_photo1080_444 | 0.16× | 0.19× | 0.92× | 0.19× | 0.34× | 0.23× |
| jpeg_decode_screen1080 | 0.15× | 0.17× | 1.01× | 0.18× | 0.42× | 0.25× |
| png_encode_photo1080 | 0.71× | – | 0.71× | 0.31× | 0.72× | 0.52× |
| png_encode_photo4k | 0.72× | – | 0.60× | 0.26× | 0.61× | 0.45× |
| png_encode_screen1080 | 0.36× | – | 0.52× | 0.30× | 0.72× | 1.24× |
| jpeg_encode_photo1080 | 0.51× | – | 0.83× | 0.11× | 0.30× | 0.33× |
| jpeg_encode_photo4k | 0.49× | – | 0.82× | 0.11× | 0.28× | 0.30× |
| resize_4k_thumb | 1.08× | – | 1.40× | 0.65× | 1.47× | 0.11× |
| totensor_224 | 0.03× | – | 0.09× | 0.13× | 0.00× | 0.15× |

## Peak memory (MB of resident set, lower is better)

| workload | suraes | Rust<br><sub>image-rs</sub> | Rust<br><sub>zune</sub> | Go<br><sub>image</sub> | Python<br><sub>Pillow</sub> | C<br><sub>stb_image</sub> | Node<br><sub>sharp</sub> |
|---|---:|---:|---:|---:|---:|---:|---:|
| png_decode_photo1080 | 28.0 | **11.0** | 23.0 | 33.0 | 42.0 | 22.0 | 119 |
| png_decode_photo4k | 92.0 | **39.0** | 131 | 147 | 76.0 | 130 | 188 |
| png_decode_screen1080 | 14.0 | **8.00** | 13.0 | 29.0 | 39.0 | 13.0 | 115 |
| png_decode_screen4k | 51.0 | **26.0** | 50.0 | 134 | 63.0 | 49.0 | 175 |
| jpeg_decode_photo1080 | 13.0 | 9.00 | **8.00** | 31.0 | 39.0 | 11.0 | 116 |
| jpeg_decode_photo4k | 44.0 | 29.0 | **27.0** | 94.0 | 64.0 | 38.0 | 176 |
| jpeg_decode_photo1080_444 | 15.0 | **8.00** | **8.00** | 33.0 | 39.0 | 13.0 | 116 |
| jpeg_decode_screen1080 | 11.0 | **8.00** | **8.00** | 27.0 | 39.0 | 10.0 | 115 |
| png_encode_photo1080 | 37.0 | **17.0** | – | 29.0 | 52.0 | 32.0 | 95.0 |
| png_encode_photo4k | 132 | **80.0** | – | 94.0 | 136 | 139 | 154 |
| png_encode_screen1080 | 27.0 | **8.00** | – | 22.0 | 47.0 | 14.0 | 79.0 |
| jpeg_encode_photo1080 | 28.0 | **12.0** | – | 28.0 | 47.0 | 22.0 | 98.0 |
| jpeg_encode_photo4k | 92.0 | **42.0** | – | 95.0 | 96.0 | 77.0 | 167 |
| resize_4k_thumb | 92.0 | **39.0** | – | 168 | 96.0 | 77.0 | 114 |
| totensor_224 | 92.0 | 2.00 | – | 8.00 | 32.0 | **1.00** | 76.0 |

## Start of the process to the first decoded image (milliseconds of wall time)

| | suraes | Rust<br><sub>image-rs</sub> | Rust<br><sub>zune</sub> | Go<br><sub>image</sub> | Python<br><sub>Pillow</sub> | C<br><sub>stb_image</sub> | Node<br><sub>sharp</sub> |
|---|---:|---:|---:|---:|---:|---:|---:|
| 768 × 512 PNG | 10.0 | **0.00** | **0.00** | 10.0 | 50.0 | 10.0 | 30.0 |

