"""Pillow on the workloads of ../README.md: python3 main.py [workload]  (ONLY=name works too)."""
import io, os, sys, time
D = os.environ.get("IMG_DATA", "data") + "/"
ONLY = os.environ.get("ONLY", "") or (sys.argv[1] if len(sys.argv) > 1 else "")
t_start = time.perf_counter()
from PIL import Image
import numpy as np

def want(n): return ONLY in ("", n)

def bench(name, n, f):
    best, out = 1e18, 0
    for _ in range(n):
        t = time.perf_counter()
        out = f()
        best = min(best, (time.perf_counter() - t) * 1000)
    print(name, "%.2f" % best, out, flush=True)

def rd(name): return open(D + name, "rb").read()

def decode(name, file, n):
    if want(name):
        b = rd(file)
        def f():
            im = Image.open(io.BytesIO(b)); im.load(); return im.size[0]
        bench(name, n, f)

decode("png_decode_photo1080", "photo1080.png", 7)
decode("png_decode_photo4k", "photo4k.png", 5)
decode("png_decode_screen1080", "screen1080.png", 7)
decode("png_decode_screen4k", "screen4k.png", 5)
decode("jpeg_decode_photo1080", "photo1080.jpg", 7)
decode("jpeg_decode_photo4k", "photo4k.jpg", 5)
decode("jpeg_decode_photo1080_444", "photo1080_q75_444.jpg", 7)
decode("jpeg_decode_screen1080", "screen1080.jpg", 7)
for name, file in [("png_encode_photo1080", "photo1080.png"), ("png_encode_photo4k", "photo4k.png"), ("png_encode_screen1080", "screen1080.png")]:
    if want(name):
        im = Image.open(D + file).convert("RGB"); im.load()
        def f():
            o = io.BytesIO(); im.save(o, "PNG", compress_level=6); return len(o.getvalue())
        bench(name, 3, f)
for name, file in [("jpeg_encode_photo1080", "photo1080.png"), ("jpeg_encode_photo4k", "photo4k.png")]:
    if want(name):
        im = Image.open(D + file).convert("RGB"); im.load()
        def f():
            o = io.BytesIO(); im.save(o, "JPEG", quality=90, subsampling=2); return len(o.getvalue())
        bench(name, 5, f)
if want("resize_4k_thumb"):
    im = Image.open(D + "photo4k.png").convert("RGB"); im.load()
    bench("resize_4k_thumb", 5, lambda: im.resize((256, 144), Image.LANCZOS).size[0])
if want("totensor_224"):
    im = Image.open(D + "thumb224.png").convert("RGB"); im.load()
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(1, 1, 3)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(1, 1, 3)
    def f():
        a = np.asarray(im, dtype=np.uint8)
        x = np.ascontiguousarray(((a.astype(np.float32) / 255.0 - mean) / std).transpose(2, 0, 1))
        return x.shape[1]
    bench("totensor_224", 9, f)
if want("startup"):
    im = Image.open(D + "kodim23.png"); im.load()
    print("startup %.2f" % ((time.perf_counter() - t_start) * 1000), im.size[0] % 2)
