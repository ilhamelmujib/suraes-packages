// image-rs (png crate, zune-jpeg inside) and zune-png / zune-jpeg directly, on the workloads
// of ../README.md.  `imagebench image [workload]` or `imagebench zune [workload]`.
use image::{ImageEncoder, codecs::{jpeg::JpegEncoder, png::{CompressionType, FilterType, PngEncoder}}, imageops, ColorType};
use std::time::Instant;

fn dir() -> String { std::env::var("IMG_DATA").map(|d| d + "/").unwrap_or("data/".into()) }
fn rd(name: &str) -> Vec<u8> { std::fs::read(dir() + name).unwrap() }

fn bench(name: &str, n: usize, mut f: impl FnMut() -> usize) {
    let mut best = 1e18f64;
    let mut out = 0;
    for _ in 0..n {
        let t = Instant::now();
        out = f();
        best = best.min(t.elapsed().as_secs_f64() * 1000.0);
    }
    println!("{} {:.2} {}", name, best, out);
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let lib = args.get(1).cloned().unwrap_or("image".into());
    let only = args.get(2).cloned().or(std::env::var("ONLY").ok()).unwrap_or_default();
    let want = |n: &str| only.is_empty() || only == n;
    let decodes = [
        ("png_decode_photo1080", "photo1080.png", 7), ("png_decode_photo4k", "photo4k.png", 5),
        ("png_decode_screen1080", "screen1080.png", 7), ("png_decode_screen4k", "screen4k.png", 5),
        ("jpeg_decode_photo1080", "photo1080.jpg", 7), ("jpeg_decode_photo4k", "photo4k.jpg", 5),
        ("jpeg_decode_photo1080_444", "photo1080_q75_444.jpg", 7), ("jpeg_decode_screen1080", "screen1080.jpg", 7),
    ];
    for (name, file, n) in decodes {
        if !want(name) { continue; }
        let b = rd(file);
        if lib == "zune" {
            if file.ends_with(".png") {
                bench(name, n, || {
                    let mut d = zune_png::PngDecoder::new(&b[..]);
                    d.decode_headers().unwrap();
                    let o = d.decode().unwrap();
                    match o { zune_core::result::DecodingResult::U8(v) => v.len(), _ => 0 }
                });
            } else {
                bench(name, n, || {
                    let opts = zune_core::options::DecoderOptions::default().jpeg_set_out_colorspace(zune_core::colorspace::ColorSpace::RGB);
                    let mut d = zune_jpeg::JpegDecoder::new_with_options(&b[..], opts);
                    d.decode().unwrap().len()
                });
            }
        } else {
            bench(name, n, || image::load_from_memory(&b).unwrap().into_rgb8().len());
        }
    }
    if lib == "zune" { 
        if want("startup") {
            let t = Instant::now();
            let b = rd("kodim23.png");
            let mut d = zune_png::PngDecoder::new(&b[..]);
            let o = d.decode().unwrap();
            let n = match o { zune_core::result::DecodingResult::U8(v) => v.len(), _ => 0 };
            println!("startup {:.2} {}", t.elapsed().as_secs_f64() * 1000.0, n % 2);
        }
        return;
    }
    for (name, file) in [("png_encode_photo1080", "photo1080.png"), ("png_encode_photo4k", "photo4k.png"), ("png_encode_screen1080", "screen1080.png")] {
        if !want(name) { continue; }
        let img = image::load_from_memory(&rd(file)).unwrap().into_rgb8();
        bench(name, 3, || {
            let mut o = Vec::new();
            PngEncoder::new_with_quality(&mut o, CompressionType::Level(6), FilterType::Adaptive)
                .write_image(&img, img.width(), img.height(), ColorType::Rgb8.into()).unwrap();
            o.len()
        });
    }
    for (name, file) in [("jpeg_encode_photo1080", "photo1080.png"), ("jpeg_encode_photo4k", "photo4k.png")] {
        if !want(name) { continue; }
        let img = image::load_from_memory(&rd(file)).unwrap().into_rgb8();
        bench(name, 5, || {
            let mut o = Vec::new();
            JpegEncoder::new_with_quality(&mut o, 90).write_image(&img, img.width(), img.height(), ColorType::Rgb8.into()).unwrap();
            o.len()
        });
    }
    if want("resize_4k_thumb") {
        let img = image::load_from_memory(&rd("photo4k.png")).unwrap().into_rgb8();
        bench("resize_4k_thumb", 5, || imageops::resize(&img, 256, 144, imageops::FilterType::Lanczos3).width() as usize);
    }
    if want("totensor_224") {
        let img = image::load_from_memory(&rd("thumb224.png")).unwrap().into_rgb8();
        let mean = [0.485f32, 0.456, 0.406];
        let std = [0.229f32, 0.224, 0.225];
        bench("totensor_224", 9, || {
            let (w, h) = (img.width() as usize, img.height() as usize);
            let mut out = vec![0f32; 3 * w * h];
            let raw = img.as_raw();
            for y in 0..h { for x in 0..w { for c in 0..3 {
                out[c * w * h + y * w + x] = (raw[(y * w + x) * 3 + c] as f32 / 255.0 - mean[c]) / std[c];
            } } }
            h + (out[0] as usize) * 0
        });
    }
    if want("startup") {
        let t = Instant::now();
        let img = image::load_from_memory(&rd("kodim23.png")).unwrap().into_rgb8();
        println!("startup {:.2} {}", t.elapsed().as_secs_f64() * 1000.0, img.width() % 2);
    }
}
