// lettre (sync and tokio) on the workloads of bench/README.md. The first argument is
// `sync` or `tokio`; ONLY= picks a workload, ROUNDS= the rounds (best of).
use lettre::message::header::ContentType;
use lettre::message::{Attachment, MultiPart, SinglePart};
use lettre::transport::smtp::extension::ClientId;
use lettre::transport::smtp::PoolConfig;
use lettre::{AsyncSmtpTransport, AsyncTransport, Message, SmtpTransport, Tokio1Executor, Transport};
use std::sync::Arc;
use std::time::Instant;

const BODY_1K: &str = "Halo Budi, ini adalah pesan percobaan untuk mengukur kecepatan pengiriman surel. Isinya sengaja dibuat kira-kira seribu karakter agar sama untuk setiap klien yang diukur. Baris kedua berisi kalimat yang lain lagi supaya tidak terlalu seragam, tetapi tetap hanya huruf ASCII biasa tanpa tanda baca yang aneh. Terima kasih sudah membaca sampai di sini, semoga harimu menyenangkan dan lancar dalam segala urusan. Pesan ini diulang beberapa kali. Halo Budi, ini adalah pesan percobaan untuk mengukur kecepatan pengiriman surel. Isinya sengaja dibuat kira-kira seribu karakter agar sama untuk setiap klien yang diukur. Baris kedua berisi kalimat yang lain lagi supaya tidak terlalu seragam, tetapi tetap hanya huruf ASCII biasa tanpa tanda baca yang aneh. Terima kasih sudah membaca sampai di sini, semoga harimu menyenangkan dan lancar dalam segala urusan.";

fn addr() -> (String, u16) {
    let a = std::env::var("SINK").unwrap_or("127.0.0.1:12525".into());
    let (h, p) = a.rsplit_once(':').unwrap();
    (h.to_string(), p.parse().unwrap())
}

fn want(n: &str) -> bool {
    match std::env::var("ONLY") {
        Ok(o) if !o.is_empty() => o == n,
        _ => true,
    }
}

fn rounds() -> usize {
    std::env::var("ROUNDS").ok().and_then(|s| s.parse().ok()).unwrap_or(3)
}

fn blob(n: usize) -> Vec<u8> {
    (0..n).map(|i| (i % 251) as u8).collect()
}

fn small(i: usize) -> Message {
    Message::builder()
        .from("Ani <ani@example.com>".parse().unwrap())
        .to("Budi <budi@example.org>".parse().unwrap())
        .subject(format!("Message {i}"))
        .header(ContentType::TEXT_PLAIN)
        .body(BODY_1K.to_string())
        .unwrap()
}

fn rich(i: usize, att: &[u8]) -> Message {
    let text = format!("Halo Budi,\n\nLaporan bulan ini ada di lampiran. Café ☕ dan teh – semuanya aman.\n{BODY_1K}");
    let html = format!("<html><body><p>Halo <b>Budi</b>,</p><p>Laporan bulan ini ada di lampiran. Café ☕ dan teh – semuanya aman.</p><p>{BODY_1K}</p></body></html>");
    Message::builder()
        .from("Ani Putri <ani@example.com>".parse().unwrap())
        .to("Budi <budi@example.org>".parse().unwrap())
        .to("Citra <citra@example.org>".parse().unwrap())
        .cc("dewi@example.org".parse().unwrap())
        .subject(format!("Laporan bulan Desember – résumé {i}"))
        .multipart(
            MultiPart::mixed()
                .multipart(MultiPart::alternative().singlepart(SinglePart::plain(text)).singlepart(SinglePart::html(html)))
                .singlepart(Attachment::new("laporan.pdf".to_string()).body(att.to_vec(), ContentType::parse("application/pdf").unwrap())),
        )
        .unwrap()
}

fn big_message(big: &[u8]) -> Message {
    Message::builder()
        .from("ani@example.com".parse().unwrap())
        .to("budi@example.org".parse().unwrap())
        .subject("10 MB")
        .multipart(
            MultiPart::mixed()
                .singlepart(SinglePart::plain("attached".to_string()))
                .singlepart(Attachment::new("big.bin".to_string()).body(big.to_vec(), ContentType::parse("application/octet-stream").unwrap())),
        )
        .unwrap()
}

fn best(name: &str, mut f: impl FnMut()) {
    if !want(name) {
        return;
    }
    let mut b = 1e18f64;
    for _ in 0..rounds() {
        let t = Instant::now();
        f();
        let d = t.elapsed().as_secs_f64() * 1000.0;
        if d < b {
            b = d;
        }
    }
    println!("{name} {b:.2}");
}

fn sync_transport(size: u32) -> SmtpTransport {
    let (h, p) = addr();
    SmtpTransport::builder_dangerous(h)
        .port(p)
        .hello_name(ClientId::Domain("localhost".into()))
        .pool_config(PoolConfig::new().min_idle(0).max_size(size))
        .build()
}

fn async_transport(size: u32) -> AsyncSmtpTransport<Tokio1Executor> {
    let (h, p) = addr();
    AsyncSmtpTransport::<Tokio1Executor>::builder_dangerous(h)
        .port(p)
        .hello_name(ClientId::Domain("localhost".into()))
        .pool_config(PoolConfig::new().min_idle(0).max_size(size))
        .build()
}

fn run_sync() {
    let att = blob(10000);
    if want("startup") {
        let t = Instant::now();
        let m = sync_transport(1);
        m.send(&small(0)).unwrap();
        drop(m);
        println!("startup {:.2}", t.elapsed().as_secs_f64() * 1000.0);
    }
    best("seq_small_5000", || {
        let m = sync_transport(1);
        for i in 0..5000 {
            m.send(&small(i)).unwrap();
        }
    });
    best("seq_rich_2000", || {
        let m = sync_transport(1);
        for i in 0..2000 {
            m.send(&rich(i, &att)).unwrap();
        }
    });
    best("pool_small_c16_20000", || {
        let m = Arc::new(sync_transport(8));
        let hs: Vec<_> = (0..16)
            .map(|w| {
                let m = m.clone();
                std::thread::spawn(move || {
                    for i in 0..1250 {
                        m.send(&small(w * 1250 + i)).unwrap();
                    }
                })
            })
            .collect();
        for h in hs {
            h.join().unwrap();
        }
    });
    let big = if want("large_10mb") { blob(10_000_000) } else { Vec::new() };
    best("large_10mb", || {
        let m = sync_transport(1);
        m.send(&big_message(&big)).unwrap();
    });
    best("build_small_100k", || {
        let mut n = 0;
        for i in 0..100000 {
            n += small(i).formatted().len();
        }
        if n == 0 {
            println!("empty");
        }
    });
    best("build_rich_20k", || {
        let mut n = 0;
        for i in 0..20000 {
            n += rich(i, &att).formatted().len();
        }
        if n == 0 {
            println!("empty");
        }
    });
}

async fn run_tokio() {
    let att = blob(10000);
    if want("startup") {
        let t = Instant::now();
        let m = async_transport(1);
        m.send(small(0)).await.unwrap();
        drop(m);
        println!("startup {:.2}", t.elapsed().as_secs_f64() * 1000.0);
    }
    macro_rules! bestA {
        ($name:expr, $body:expr) => {
            if want($name) {
                let mut b = 1e18f64;
                for _ in 0..rounds() {
                    let t = Instant::now();
                    $body.await;
                    let d = t.elapsed().as_secs_f64() * 1000.0;
                    if d < b {
                        b = d;
                    }
                }
                println!("{} {:.2}", $name, b);
            }
        };
    }
    bestA!("seq_small_5000", async {
        let m = async_transport(1);
        for i in 0..5000 {
            m.send(small(i)).await.unwrap();
        }
    });
    bestA!("seq_rich_2000", async {
        let m = async_transport(1);
        for i in 0..2000 {
            m.send(rich(i, &att)).await.unwrap();
        }
    });
    bestA!("pool_small_c16_20000", async {
        let m = Arc::new(async_transport(8));
        let hs: Vec<_> = (0..16)
            .map(|w| {
                let m = m.clone();
                tokio::spawn(async move {
                    for i in 0..1250 {
                        m.send(small(w * 1250 + i)).await.unwrap();
                    }
                })
            })
            .collect();
        for h in hs {
            h.await.unwrap();
        }
    });
    let big = if want("large_10mb") { blob(10_000_000) } else { Vec::new() };
    bestA!("large_10mb", async {
        let m = async_transport(1);
        m.send(big_message(&big)).await.unwrap();
    });
}

fn main() {
    let which = std::env::args().nth(1).unwrap_or("sync".into());
    if which == "sync" {
        run_sync();
    } else {
        tokio::runtime::Builder::new_multi_thread().enable_all().build().unwrap().block_on(run_tokio());
    }
}
