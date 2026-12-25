// The workloads of bench/README.md with the `zstd` crate (libzstd, the C library) and
// with `ruzstd` (Rust only): `zstdbench <zstd|ruzstd> <data dir>`.
use std::io::Read;
use std::time::Instant;

fn best<F: FnMut() -> usize>(mut f: F) -> (f64, usize) {
    let (mut least, mut spent, mut check, mut runs) = (1e9f64, 0.0f64, 0usize, 0);
    while runs < 3 || spent < 1.0 {
        let t0 = Instant::now();
        check = f();
        let t = t0.elapsed().as_secs_f64();
        least = least.min(t);
        spent += t;
        runs += 1;
    }
    (least, check)
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let pure = args[1] == "ruzstd";
    let dir = &args[2];
    for name in ["log.txt", "rows.json", "code.txt", "nums.bin"] {
        let data = std::fs::read(format!("{dir}/{name}")).unwrap();
        for level in [1, 3] {
            if pure {
                if level == 3 {
                    continue; // ruzstd writes its fastest level only
                }
                let (t, size) = best(|| ruzstd::encoding::compress_to_vec(&data[..], ruzstd::encoding::CompressionLevel::Fastest).len());
                println!("c{level}\t{name}\t{}\t{size}\t{t}\t{size}", data.len());
            } else {
                let mut c = zstd::bulk::Compressor::new(level).unwrap();
                let mut packed = vec![0u8; zstd::zstd_safe::compress_bound(data.len())];
                let (t, size) = best(|| c.compress_to_buffer(&data, &mut packed[..]).unwrap());
                println!("c{level}\t{name}\t{}\t{size}\t{t}\t{size}", data.len());
            }
        }
        let frame = std::fs::read(format!("{dir}/{name}.zst")).unwrap();
        let mut out = vec![0u8; data.len() + 64];
        if pure {
            let (t, size) = best(|| {
                let mut d = ruzstd::decoding::StreamingDecoder::new(&frame[..]).unwrap();
                let mut v = Vec::with_capacity(data.len());
                d.read_to_end(&mut v).unwrap();
                out[..v.len()].copy_from_slice(&v);
                v.len()
            });
            println!("d\t{name}\t{}\t{size}\t{t}\t{}", frame.len(), out[size / 2] as usize + out[size - 1] as usize);
        } else {
            let mut d = zstd::bulk::Decompressor::new().unwrap();
            let (t, size) = best(|| d.decompress_to_buffer(&frame, &mut out[..]).unwrap());
            println!("d\t{name}\t{}\t{size}\t{t}\t{}", frame.len(), out[size / 2] as usize + out[size - 1] as usize);
        }
    }
    let all = std::fs::read(format!("{dir}/msgs.json")).unwrap();
    let msgs: Vec<&[u8]> = all.split_inclusive(|b| *b == b'\n').collect();
    for level in [1, 3] {
        if pure && level == 3 {
            continue;
        }
        let mut frames: Vec<Vec<u8>> = Vec::new();
        let (t, size) = if pure {
            best(|| {
                frames.clear();
                let mut total = 0;
                for m in &msgs {
                    let f = ruzstd::encoding::compress_to_vec(*m, ruzstd::encoding::CompressionLevel::Fastest);
                    total += f.len();
                    frames.push(f);
                }
                total
            })
        } else {
            let mut c = zstd::bulk::Compressor::new(level).unwrap();
            best(|| {
                frames.clear();
                let mut total = 0;
                for m in &msgs {
                    let f = c.compress(m).unwrap();
                    total += f.len();
                    frames.push(f);
                }
                total
            })
        };
        println!("mc{level}\tmsgs.json\t{}\t{size}\t{t}\t{}", all.len(), msgs.len());
        if level == 3 || pure {
            let (td, back) = if pure {
                best(|| {
                    let mut total = 0;
                    for f in &frames {
                        let mut d = ruzstd::decoding::StreamingDecoder::new(&f[..]).unwrap();
                        let mut v = Vec::new();
                        d.read_to_end(&mut v).unwrap();
                        total += v.len();
                    }
                    total
                })
            } else {
                let mut d = zstd::bulk::Decompressor::new().unwrap();
                best(|| {
                    let mut total = 0;
                    for f in &frames {
                        total += d.decompress(f, 4096).unwrap().len();
                    }
                    total
                })
            };
            println!("md\tmsgs.json\t{size}\t{back}\t{td}\t{}", msgs.len());
        }
    }
}
