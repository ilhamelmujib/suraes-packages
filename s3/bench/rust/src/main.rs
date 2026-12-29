// The workloads of bench/README.md with the official aws-sdk-s3 crate: `s3bench <workload>`.
use aws_credential_types::Credentials;
use aws_sdk_s3::config::{Builder, Region, RequestChecksumCalculation, ResponseChecksumValidation};
use aws_sdk_s3::primitives::ByteStream;
use aws_sdk_s3::types::{CompletedMultipartUpload, CompletedPart};
use aws_sdk_s3::Client;
use std::sync::Arc;
use std::time::Instant;
use tokio::io::{AsyncSeekExt, AsyncWriteExt};

const BUCKET: &str = "bench";
const PART: u64 = 16 << 20;

fn threads() -> usize {
    std::env::var("BENCH_CONC").ok().and_then(|v| v.parse().ok()).unwrap_or(8)
}

fn env(k: &str, d: &str) -> String {
    std::env::var(k).unwrap_or_else(|_| d.to_string())
}

fn emit(name: &str, ops: usize, secs: f64) {
    println!("{}\t{}\t{:.6}", name, ops, secs);
}

fn client() -> Client {
    let conf = Builder::new()
        .behavior_version_latest()
        .region(Region::new("us-east-1"))
        .endpoint_url(env("S3_ENDPOINT", "http://127.0.0.1:19000"))
        .force_path_style(true)
        .credentials_provider(Credentials::new(env("S3_ACCESS_KEY", ""), env("S3_SECRET_KEY", ""), None, None, "bench"))
        .request_checksum_calculation(RequestChecksumCalculation::WhenRequired)
        .response_checksum_validation(ResponseChecksumValidation::WhenRequired)
        .build();
    Client::from_conf(conf)
}

async fn run(c: Arc<Client>, kind: &'static str, tasks: usize, each: usize) {
    let body = vec![b'a'; 4096];
    let t0 = Instant::now();
    let mut hs = vec![];
    for t in 0..tasks {
        let c = c.clone();
        let body = body.clone();
        hs.push(tokio::spawn(async move {
            for i in 0..each {
                let key = format!("s/{}", (t * each + i) % 100);
                if kind == "put" {
                    c.put_object().bucket(BUCKET).key(key).body(ByteStream::from(body.clone())).send().await.unwrap();
                } else {
                    let r = c.get_object().bucket(BUCKET).key(key).send().await.unwrap();
                    let _ = r.body.collect().await.unwrap().into_bytes();
                }
            }
        }));
    }
    for h in hs {
        h.await.unwrap();
    }
    emit(&format!("{}{}", kind, tasks), tasks * each, t0.elapsed().as_secs_f64());
}

async fn upload(c: Arc<Client>, key: &str, path: &str) {
    let size = tokio::fs::metadata(path).await.unwrap().len();
    let up = c.create_multipart_upload().bucket(BUCKET).key(key).send().await.unwrap();
    let id = up.upload_id().unwrap().to_string();
    let count = (size + PART - 1) / PART;
    let next = Arc::new(std::sync::atomic::AtomicU64::new(0));
    let mut hs = vec![];
    for _ in 0..threads() {
        let (c, next, id, key, path) = (c.clone(), next.clone(), id.clone(), key.to_string(), path.to_string());
        hs.push(tokio::spawn(async move {
            let mut done = vec![];
            loop {
                let i = next.fetch_add(1, std::sync::atomic::Ordering::SeqCst);
                if i >= count {
                    break;
                }
                let from = i * PART;
                let len = PART.min(size - from);
                let bs = ByteStream::read_from().path(&path).offset(from).length(aws_sdk_s3::primitives::Length::Exact(len)).build().await.unwrap();
                let r = c.upload_part().bucket(BUCKET).key(&key).upload_id(&id).part_number(i as i32 + 1).body(bs).send().await.unwrap();
                done.push(CompletedPart::builder().part_number(i as i32 + 1).e_tag(r.e_tag().unwrap()).build());
            }
            done
        }));
    }
    let mut parts = vec![];
    for h in hs {
        parts.extend(h.await.unwrap());
    }
    parts.sort_by_key(|p| p.part_number());
    c.complete_multipart_upload()
        .bucket(BUCKET)
        .key(key)
        .upload_id(&id)
        .multipart_upload(CompletedMultipartUpload::builder().set_parts(Some(parts)).build())
        .send()
        .await
        .unwrap();
}

async fn download(c: Arc<Client>, key: &str, path: &str) {
    // ranged parts in parallel into one file, as the other clients' download managers do
    let head = c.head_object().bucket(BUCKET).key(key).send().await.unwrap();
    let size = head.content_length().unwrap() as u64;
    let f = tokio::fs::File::create(path).await.unwrap();
    f.set_len(size).await.unwrap();
    drop(f);
    let count = (size + PART - 1) / PART;
    let next = Arc::new(std::sync::atomic::AtomicU64::new(0));
    let mut hs = vec![];
    for _ in 0..threads() {
        let (c, next, key, path) = (c.clone(), next.clone(), key.to_string(), path.to_string());
        hs.push(tokio::spawn(async move {
            let mut f = tokio::fs::OpenOptions::new().write(true).open(&path).await.unwrap();
            loop {
                let i = next.fetch_add(1, std::sync::atomic::Ordering::SeqCst);
                if i >= count {
                    break;
                }
                let from = i * PART;
                let to = (from + PART).min(size) - 1;
                let r = c.get_object().bucket(BUCKET).key(&key).range(format!("bytes={}-{}", from, to)).send().await.unwrap();
                let data = r.body.collect().await.unwrap().into_bytes();
                f.seek(std::io::SeekFrom::Start(from)).await.unwrap();
                f.write_all(&data).await.unwrap();
            }
            // the last write done, and the file closed: tokio leaves both to another thread
            // otherwise, and the other clients wait for them
            f.flush().await.unwrap();
            drop(f.into_std().await);
        }));
    }
    for h in hs {
        h.await.unwrap();
    }
}

#[tokio::main]
async fn main() {
    let what = std::env::args().nth(1).unwrap_or_else(|| "startup".into());
    let c = Arc::new(client());
    match what.as_str() {
        "startup" => {
            let t0 = Instant::now();
            c.put_object().bucket(BUCKET).key("s/0").body(ByteStream::from(vec![b'a'; 4096])).send().await.unwrap();
            let r = c.get_object().bucket(BUCKET).key("s/0").send().await.unwrap();
            let _ = r.body.collect().await.unwrap();
            emit("startup", 2, t0.elapsed().as_secs_f64());
        }
        "put1" => run(c, "put", 1, 2000).await,
        "get1" => run(c, "get", 1, 2000).await,
        "put32" => run(c, "put", 32, 250).await,
        "get32" => run(c, "get", 32, 250).await,
        "upload" => {
            let t0 = Instant::now();
            upload(c, "up-rust", &env("BENCH_FILE", "big.bin")).await;
            emit("upload", 1, t0.elapsed().as_secs_f64());
        }
        "download" => {
            let out = format!("{}/down-rust.bin", env("BENCH_OUT", "."));
            let t0 = Instant::now();
            download(c, "big", &out).await;
            emit("download", 1, t0.elapsed().as_secs_f64());
            let _ = std::fs::remove_file(&out);
        }
        "list" => {
            let t0 = Instant::now();
            let mut n = 0;
            for _ in 0..10 {
                let mut p = c.list_objects_v2().bucket(BUCKET).prefix("l/").into_paginator().send();
                while let Some(page) = p.next().await {
                    n += page.unwrap().contents().len();
                }
            }
            emit("list", n, t0.elapsed().as_secs_f64());
        }
        _ => {
            eprintln!("unknown workload");
            std::process::exit(2);
        }
    }
}
