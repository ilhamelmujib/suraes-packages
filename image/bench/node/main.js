// sharp (libvips) on the workloads of ../README.md.
const sharp = require("sharp");
const fs = require("fs");
const dir = (process.env.IMG_DATA || "data") + "/";
const only = process.env.ONLY || process.argv[2] || "";
const want = (n) => only === "" || only === n;
const rd = (f) => fs.readFileSync(dir + f);
sharp.cache(false);
sharp.concurrency(1);

async function bench(name, n, f) {
  let best = 1e18, out = 0;
  for (let i = 0; i < n; i++) {
    const t = process.hrtime.bigint();
    out = await f();
    best = Math.min(best, Number(process.hrtime.bigint() - t) / 1e6);
  }
  console.log(name, best.toFixed(2), out);
}

(async () => {
  const t0 = process.hrtime.bigint();
  for (const [name, file, n] of [
    ["png_decode_photo1080", "photo1080.png", 7], ["png_decode_photo4k", "photo4k.png", 5],
    ["png_decode_screen1080", "screen1080.png", 7], ["png_decode_screen4k", "screen4k.png", 5],
    ["jpeg_decode_photo1080", "photo1080.jpg", 7], ["jpeg_decode_photo4k", "photo4k.jpg", 5],
    ["jpeg_decode_photo1080_444", "photo1080_q75_444.jpg", 7], ["jpeg_decode_screen1080", "screen1080.jpg", 7]]) {
    if (!want(name)) continue;
    const b = rd(file);
    await bench(name, n, async () => (await sharp(b).removeAlpha().raw().toBuffer({ resolveWithObject: true })).info.width);
  }
  for (const [name, file] of [["png_encode_photo1080", "photo1080.png"], ["png_encode_photo4k", "photo4k.png"], ["png_encode_screen1080", "screen1080.png"]]) {
    if (!want(name)) continue;
    const { data, info } = await sharp(rd(file)).removeAlpha().raw().toBuffer({ resolveWithObject: true });
    await bench(name, 3, async () => (await sharp(data, { raw: info }).png({ compressionLevel: 6, adaptiveFiltering: true }).toBuffer()).length);
  }
  for (const [name, file] of [["jpeg_encode_photo1080", "photo1080.png"], ["jpeg_encode_photo4k", "photo4k.png"]]) {
    if (!want(name)) continue;
    const { data, info } = await sharp(rd(file)).removeAlpha().raw().toBuffer({ resolveWithObject: true });
    await bench(name, 5, async () => (await sharp(data, { raw: info }).jpeg({ quality: 90, chromaSubsampling: "4:2:0" }).toBuffer()).length);
  }
  if (want("resize_4k_thumb")) {
    const { data, info } = await sharp(rd("photo4k.png")).removeAlpha().raw().toBuffer({ resolveWithObject: true });
    await bench("resize_4k_thumb", 5, async () => (await sharp(data, { raw: info }).resize(256, 144, { fit: "fill", kernel: "lanczos3" }).raw().toBuffer()).length);
  }
  if (want("totensor_224")) {
    const { data, info } = await sharp(rd("thumb224.png")).removeAlpha().raw().toBuffer({ resolveWithObject: true });
    const mean = [0.485, 0.456, 0.406], std = [0.229, 0.224, 0.225];
    await bench("totensor_224", 9, async () => {
      const w = info.width, h = info.height, out = new Float32Array(3 * w * h);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let c = 0; c < 3; c++)
        out[c * w * h + y * w + x] = (data[(y * w + x) * 3 + c] / 255 - mean[c]) / std[c];
      return h;
    });
  }
  if (want("startup")) {
    const r = await sharp(rd("kodim23.png")).removeAlpha().raw().toBuffer({ resolveWithObject: true });
    console.log("startup", (Number(process.hrtime.bigint() - t0) / 1e6).toFixed(2), r.info.width % 2);
  }
})();
