// The workloads of bench/README.md with async-nats.
use bytes::Bytes;
use futures::StreamExt;
use std::time::{Duration, Instant};

fn url() -> String {
    std::env::var("NATS_URL").unwrap_or_else(|_| "nats://127.0.0.1:14222".into())
}

fn result(w: &str, n: usize, secs: f64, extra: &str) {
    println!("RESULT workload={} n={} secs={:.6}{}", w, n, secs, extra);
}

async fn publish(w: &str, n: usize, size: usize) {
    let nc = async_nats::connect(url()).await.unwrap();
    let data = Bytes::from(vec![120u8; size]);
    let start = Instant::now();
    for _ in 0..n {
        nc.publish("bench.pub", data.clone()).await.unwrap();
    }
    nc.flush().await.unwrap();
    result(w, n, start.elapsed().as_secs_f64(), "");
}

async fn pubsub(w: &str, n: usize, size: usize) {
    // a subscription buffers up to a million messages (the default of 1,024 drops messages)
    let sc = async_nats::ConnectOptions::new().subscription_capacity(1_000_000).connect(url()).await.unwrap();
    let pc = async_nats::connect(url()).await.unwrap();
    let data = Bytes::from(vec![120u8; size]);
    let mut sub = sc.subscribe("bench.ps").await.unwrap();
    sc.flush().await.unwrap();
    let start = Instant::now();
    let consumer = tokio::spawn(async move {
        let mut got = 0usize;
        while got < n {
            if sub.next().await.is_none() {
                break;
            }
            got += 1;
        }
        got
    });
    for _ in 0..n {
        pc.publish("bench.ps", data.clone()).await.unwrap();
    }
    pc.flush().await.unwrap();
    let got = tokio::time::timeout(Duration::from_secs(60), consumer).await.unwrap().unwrap();
    if got != n {
        eprintln!("got only {}", got);
        std::process::exit(1);
    }
    result(w, n, start.elapsed().as_secs_f64(), "");
}

async fn reqrep(n: usize) {
    let nc = async_nats::connect(url()).await.unwrap();
    let data = Bytes::from_static(b"0123456789abcdef");
    for _ in 0..1000 {
        nc.request("bench.echo", data.clone()).await.unwrap();
    }
    let mut lat = Vec::with_capacity(n);
    let start = Instant::now();
    for _ in 0..n {
        let t = Instant::now();
        nc.request("bench.echo", data.clone()).await.unwrap();
        lat.push(t.elapsed().as_nanos() as f64 / 1000.0);
    }
    let secs = start.elapsed().as_secs_f64();
    lat.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let sum: f64 = lat.iter().sum();
    result("reqrep", n, secs, &format!(" p50_us={:.1} p99_us={:.1} mean_us={:.1}", lat[n / 2], lat[n * 99 / 100], sum / n as f64));
}

async fn startup() {
    let t = Instant::now();
    let nc = async_nats::connect(url()).await.unwrap();
    nc.flush().await.unwrap();
    result("startup", 1, t.elapsed().as_secs_f64(), "");
}

#[tokio::main]
async fn main() {
    let w = std::env::args().nth(1).unwrap_or_else(|| "startup".into());
    match w.as_str() {
        "startup" => startup().await,
        "pub-small" => publish(&w, 2_000_000, 16).await,
        "pub-1k" => publish(&w, 500_000, 1024).await,
        "pubsub-small" => pubsub(&w, 500_000, 16).await,
        "pubsub-1k" => pubsub(&w, 200_000, 1024).await,
        "reqrep" => reqrep(20_000).await,
        _ => {
            eprintln!("unknown workload {}", w);
            std::process::exit(2);
        }
    }
}
