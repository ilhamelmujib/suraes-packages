import os, random, sys, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont
# Usage: python3 data.py [folder]   (default: ./data). Needs Pillow and numpy.
# The photo is "Mount Everest as seen from Drukair2 PLW edit.jpg" on Wikimedia Commons (a
# public photograph); the 1080p and 4K images are resized from it, with a little noise
# added, so they compress like camera files. The screenshots are drawn.
D = (sys.argv[1] if len(sys.argv) > 1 else 'data').rstrip('/') + '/'
os.makedirs(D, exist_ok=True)
PHOTO = 'https://commons.wikimedia.org/wiki/Special:FilePath/Mount_Everest_as_seen_from_Drukair2_PLW_edit.jpg'
if not os.path.exists(D + 'everest.jpg'):
    req = urllib.request.Request(PHOTO, headers={'User-Agent': 'suraes-image-bench/1.0'})
    open(D + 'everest.jpg', 'wb').write(urllib.request.urlopen(req).read())
if not os.path.exists(D + 'kodim23.png'):
    urllib.request.urlretrieve('https://r0k.us/graphics/kodak/kodak/kodim23.png', D + 'kodim23.png')
src = Image.open(D + 'everest.jpg').convert('RGB')
def photo(w, h):
    im = src.resize((w, h), Image.LANCZOS)
    a = np.asarray(im).astype(np.int16)
    rng = np.random.default_rng(7)
    a = np.clip(a + rng.normal(0, 1.5, a.shape), 0, 255).astype(np.uint8)  # a little sensor noise
    return Image.fromarray(a)
def screenshot(w, h):
    random.seed(3)
    im = Image.new('RGB', (w, h), (245, 246, 248))
    d = ImageDraw.Draw(im)
    s = w / 1920
    d.rectangle([0, 0, w, int(48 * s)], fill=(32, 36, 44))
    d.rectangle([0, int(48 * s), int(280 * s), h], fill=(236, 239, 243))
    try:
        f = ImageFont.load_default(size=max(10, int(15 * s)))
    except Exception:
        f = ImageFont.load_default()
    words = "the quick brown fox jumps over a lazy dog while suraes decodes images without any C library".split()
    for row in range(int(60 * s), h - 20, int(24 * s)):
        x = int(300 * s)
        line = ' '.join(random.choice(words) for _ in range(random.randint(6, 18)))
        d.text((x, row), line, fill=(30, 30, 36), font=f)
    for i in range(14):
        x0 = random.randint(int(320 * s), w - 400); y0 = random.randint(int(80 * s), h - 300)
        d.rectangle([x0, y0, x0 + int(300 * s), y0 + int(160 * s)], fill=(random.randint(40, 255), random.randint(40, 255), random.randint(40, 255)), outline=(0, 0, 0))
    for y in range(int(48 * s), h, int(40 * s)):
        d.text((int(16 * s), y), "item %d" % (y // 40), fill=(60, 60, 70), font=f)
    return im
for name, im in [('photo1080', photo(1920, 1080)), ('photo4k', photo(3840, 2160)),
                 ('screen1080', screenshot(1920, 1080)), ('screen4k', screenshot(3840, 2160))]:
    im.save(D + name + '.png', compress_level=6)
    im.save(D + name + '.jpg', quality=90, subsampling=2)   # 4:2:0
    if name.startswith('photo'):
        im.save(D + name + '_q75_444.jpg', quality=75, subsampling=0)
    print(name, im.size)
photo(3840, 2160).resize((224, 224), Image.LANCZOS).save(D + 'thumb224.png')
