// anthropic (the official Rust SDK) on the workloads of bench/README.md:
// `anthropicbench <workload>`. Prints the same line as the other clients.
use std::time::Instant;

use anthropic::{
    types::messages::{batches::MessageBatchResult, ContentBlock, MessageCreateParams, MessageParam},
    Client,
};

fn emit(name: &str, ops: usize, secs: f64, mut lat: Vec<f64>, check: usize) {
    lat.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let (mut p50, mut p99) = (0.0, 0.0);
    if !lat.is_empty() {
        p50 = lat[lat.len() / 2];
        p99 = lat[(lat.len() * 99 / 100).min(lat.len() - 1)];
    }
    println!("{name}\t{ops}\t{secs:.6}\t{:.0}\t{:.0}\t{check}", (p50 * 1e6f64).round(), (p99 * 1e6f64).round());
}

fn params(model: &str) -> MessageCreateParams {
    MessageCreateParams::new(model, [MessageParam::user("Say hello.")], 1024).system("You are a benchmark.")
}

fn die(e: impl std::fmt::Display) -> ! {
    eprintln!("{e}");
    std::process::exit(1)
}

async fn messages(c: &Client, tasks: usize, each: usize) {
    let t0 = Instant::now();
    let mut handles = Vec::new();
    for _ in 0..tasks {
        let c = c.clone();
        handles.push(tokio::spawn(async move {
            let p = params("bench");
            let mut mine = Vec::with_capacity(each);
            let mut bad = 0;
            for _ in 0..each {
                let a = Instant::now();
                match c.messages().create(&p).await {
                    Ok(m) if !m.text().is_empty() => {}
                    _ => bad += 1,
                }
                mine.push(a.elapsed().as_secs_f64());
            }
            (mine, bad)
        }));
    }
    let mut lats = Vec::new();
    let mut failed = 0;
    for h in handles {
        let (mine, bad) = h.await.unwrap();
        lats.extend(mine);
        failed += bad;
    }
    let dt = t0.elapsed().as_secs_f64();
    if failed > 0 {
        die(format!("{failed} requests failed"));
    }
    emit(&format!("msg{tasks}"), tasks * each, dt, lats, 0);
}

#[tokio::main]
async fn main() {
    let what = std::env::args().nth(1).unwrap_or_else(|| "startup".into());
    let base = std::env::var("BENCH_URL").unwrap_or_default();
    let c = Client::builder()
        .api_key("sk-ant-bench")
        .base_url(base)
        .max_retries(0)
        .build()
        .unwrap_or_else(|e| die(e));
    match what.as_str() {
        "startup" => {
            let t0 = Instant::now();
            let m = c.messages().create(&params("bench")).await.unwrap_or_else(|e| die(e));
            emit("startup", 1, t0.elapsed().as_secs_f64(), vec![], m.text().len());
        }
        "msg1" => messages(&c, 1, 2000).await,
        "msg64" => messages(&c, 64, 125).await,
        "stream" => {
            let t0 = Instant::now();
            let mut s = c.messages().create_stream(params("stream-100000")).await.unwrap_or_else(|e| die(e));
            let (mut events, mut size) = (0, 0);
            while let Some(ev) = s.try_next().await.unwrap_or_else(|e| die(e)) {
                if let Some(t) = ev.text_delta() {
                    events += 1;
                    size += t.len();
                }
            }
            emit("stream", events, t0.elapsed().as_secs_f64(), vec![], size);
        }
        "ttft" => {
            let mut lats = Vec::new();
            let t0 = Instant::now();
            for _ in 0..300 {
                let a = Instant::now();
                let mut s = c.messages().create_stream(params("bench")).await.unwrap_or_else(|e| die(e));
                let mut first = false;
                while let Some(ev) = s.try_next().await.unwrap_or_else(|e| die(e)) {
                    if ev.text_delta().is_some() && !first {
                        lats.push(a.elapsed().as_secs_f64());
                        first = true;
                    }
                }
            }
            emit("ttft", 300, t0.elapsed().as_secs_f64(), lats, 0);
        }
        "tool" => {
            let t0 = Instant::now();
            let mut s = c.messages().create_stream(params("tool-100000")).accumulate().await.unwrap_or_else(|e| die(e));
            while s.try_next().await.unwrap_or_else(|e| die(e)).is_some() {}
            let msg = s.final_message().await.unwrap_or_else(|e| die(e));
            let mut size = 0;
            for b in &msg.content {
                if let ContentBlock::ToolUse(t) = b {
                    size = t.input.get("text").and_then(|v| v.as_str()).map_or(0, |v| v.len()) + 12;
                }
            }
            emit("tool", 100002, t0.elapsed().as_secs_f64(), vec![], size);
        }
        "batch" => {
            let t0 = Instant::now();
            let batches = c.messages().batches();
            let b = batches.retrieve("msgbatch_50000").await.unwrap_or_else(|e| die(e));
            let mut r = batches.results(&b.id).await.unwrap_or_else(|e| die(e));
            let (mut n, mut size) = (0, 0);
            while let Some(line) = r.try_next().await.unwrap_or_else(|e| die(e)) {
                if let MessageBatchResult::Succeeded(ok) = line.result {
                    n += 1;
                    size += ok.message.text().len();
                }
            }
            emit("batch", n, t0.elapsed().as_secs_f64(), vec![], size);
        }
        _ => die("unknown workload"),
    }
}
