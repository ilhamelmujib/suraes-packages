# Benchmarks

The same workloads in each library, on the same files (`python3 data.py data` makes them;
the photo is a public photograph from Wikimedia Commons, resized to 1080p and 4K with a
little noise, the screenshots are drawn). Each program prints one line per workload: its
name, the best of several runs in milliseconds, and a number that keeps the work from
being optimized away (a size or a width).

| Workload | What it does |
|---|---|
| `png_decode_*` | decode a PNG (1920×1080 and 3840×2160, a photograph and a screenshot) to 8-bit RGB in memory |
| `jpeg_decode_*` | decode a JPEG (quality 90 with 4:2:0 chroma; quality 75 with 4:4:4; a screenshot) to 8-bit RGB |
| `png_encode_*` | encode the RGB image as PNG at zlib level 6, adaptive filters, to memory |
| `jpeg_encode_*` | encode the RGB image as JPEG at quality 90, 4:2:0 where the library allows it |
| `resize_4k_thumb` | the 3840×2160 photograph to 256×144 (Lanczos3; Go has only Catmull-Rom, stb is run with Catmull-Rom) |
| `totensor_224` | a 224×224 RGB image to a `Float[3, 224, 224]` (CHW, `/255`, ImageNet mean and std) |
| `startup` | the process, from its start to the first decoded image (a 768×512 PNG) |

## Running

```sh
python3 -m pip install pillow numpy
python3 data.py data                                  # the images, in ./data
export IMG_DATA=$PWD/data
(cd suraes && suraes build && ./build/imagebench)
(cd go && go run .)                                   # image/png, image/jpeg, x/image/draw
(cd rust && cargo build --release && ./target/release/imagebench image)   # image-rs; `zune` for zune-png and zune-jpeg
sh c/fetch.sh && cc -O3 c/main.c -lm -o imagebench-c && ./imagebench-c   # stb_image
python3 python/main.py                                # Pillow 13
(cd node && npm install && node main.js)              # sharp (libvips)
sh run.sh && python3 report.py results.txt            # all of it, the tables of RESULTS.md
```

Set `ONLY=name` (or give the name as an argument) to run one workload. `run.sh` takes a
lock (`BENCH_LOCK`) so that two benchmarks never overlap, runs each client and workload
as a process of its own `ROUNDS` times (3), and keeps the process's peak memory and CPU
time from `time -l`.

Notes on fairness: Go's `image/jpeg` returns the pixels as YCbCr; the benchmark converts
them to RGBA, as the others give RGB. Go's PNG encoder writes RGBA here, Rust's `image`
encodes with the `png` crate at `Level(6)` with adaptive filters, stb at level 6, Pillow at
`compress_level=6`, sharp at `compressionLevel: 6`; the encoded sizes are in the third
column of each program's output and in RESULTS.md. libvips, libjpeg-turbo (Pillow) and
zune use SIMD; the rest of the libraries do not. suraes uses NEON kernels (arm64) and threads
(JPEG and PNG decoding 2 or 3, PNG encoding, JPEG encoding and resizing up to 8): the tables
say wall time; `results.txt` has the CPU time too. The stb_image tensor loop ends with an
empty `asm` with a memory clobber so that the compiler cannot drop the stores.
