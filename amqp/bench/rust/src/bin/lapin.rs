// lapin benchmark client. Usage: lapin <workload> <count> <size>
use futures_lite::StreamExt;
use lapin::{
    options::*, types::FieldTable, BasicProperties, Channel, Connection, ConnectionProperties,
    PublisherConfirm,
};
use std::collections::VecDeque;
use std::time::{Duration, Instant};

const QUEUE: &str = "bench.q";
const WINDOW: usize = 1000;

fn out(n: usize, d: Duration, p50: u128, p99: u128) {
    let s = d.as_secs_f64();
    println!("ok msgs={} secs={:.4} rate={:.0} p50_us={} p99_us={}", n, s, n as f64 / s, p50, p99);
}

async fn open() -> (Connection, Channel) {
    let u = std::env::var("AMQP_URL").unwrap_or_else(|_| "amqp://guest:guest@127.0.0.1:35672/%2f".into());
    let conn = Connection::connect(&u, ConnectionProperties::default()).await.expect("connect");
    let ch = conn.create_channel().await.expect("channel");
    (conn, ch)
}

async fn declare(ch: &Channel, name: &str, purge: bool) {
    ch.queue_declare(name.into(), QueueDeclareOptions { durable: true, ..Default::default() }, FieldTable::default()).await.unwrap();
    if purge {
        ch.queue_purge(name.into(), QueuePurgeOptions::default()).await.unwrap();
    }
}

#[tokio::main]
async fn main() {
    let a: Vec<String> = std::env::args().collect();
    let w = a.get(1).expect("workload").as_str();
    let count: usize = a.get(2).map(|s| s.parse().unwrap()).unwrap_or(0);
    let size: usize = a.get(3).map(|s| s.parse().unwrap()).unwrap_or(0);
    let body = vec![b'x'; size];
    match w {
        "publish" => {
            let (conn, ch) = open().await;
            declare(&ch, QUEUE, true).await;
            let t = Instant::now();
            for _ in 0..count {
                ch.basic_publish("".into(), QUEUE.into(), BasicPublishOptions::default(), &body, BasicProperties::default())
                    .await.unwrap();
            }
            ch.queue_declare(QUEUE.into(), QueueDeclareOptions { passive: true, ..Default::default() }, FieldTable::default())
                .await.unwrap();
            out(count, t.elapsed(), 0, 0);
            conn.close(200, "".into()).await.ok();
        }
        "confirm" => {
            let (conn, ch) = open().await;
            declare(&ch, QUEUE, true).await;
            ch.confirm_select(ConfirmSelectOptions::default()).await.unwrap();
            let mut pending: VecDeque<PublisherConfirm> = VecDeque::new();
            let t = Instant::now();
            for _ in 0..count {
                if pending.len() >= WINDOW {
                    let c = pending.pop_front().unwrap().await.unwrap();
                    assert!(c.is_ack());
                }
                let c = ch.basic_publish("".into(), QUEUE.into(), BasicPublishOptions::default(), &body, BasicProperties::default())
                    .await.unwrap();
                pending.push_back(c);
            }
            while let Some(c) = pending.pop_front() {
                assert!(c.await.unwrap().is_ack());
            }
            out(count, t.elapsed(), 0, 0);
            conn.close(200, "".into()).await.ok();
        }
        "consume" | "consume-auto" => {
            let auto = w == "consume-auto";
            let (conn, ch) = open().await;
            if !auto {
                ch.basic_qos(1000, BasicQosOptions::default()).await.unwrap();
            }
            let t = Instant::now();
            let mut c = ch
                .basic_consume(QUEUE.into(), "".into(), BasicConsumeOptions { no_ack: auto, ..Default::default() }, FieldTable::default())
                .await.unwrap();
            let mut n = 0usize;
            while let Some(d) = c.next().await {
                let d = d.unwrap();
                n += 1;
                if !auto && (n % 100 == 0 || n == count) {
                    d.ack(BasicAckOptions { multiple: true }).await.unwrap();
                }
                if n == count { break; }
            }
            out(n, t.elapsed(), 0, 0);
            conn.close(200, "".into()).await.ok();
        }
        "rpc" => {
            let (conn, ch) = open().await;
            let rch = conn.create_channel().await.unwrap();
            declare(&rch, "bench.rpc", true).await;
            let mut rc = rch
                .basic_consume("bench.rpc".into(), "".into(), BasicConsumeOptions { no_ack: true, ..Default::default() }, FieldTable::default())
                .await.unwrap();
            let rch2 = rch.clone();
            tokio::spawn(async move {
                while let Some(d) = rc.next().await {
                    let d = d.unwrap();
                    let rt = d.properties.reply_to().clone().unwrap();
                    let mut p = BasicProperties::default();
                    if let Some(c) = d.properties.correlation_id() { p = p.with_correlation_id(c.clone()); }
                    rch2.basic_publish("".into(), rt, BasicPublishOptions::default(), &d.data, p).await.unwrap();
                }
            });
            let mut replies = ch
                .basic_consume("amq.rabbitmq.reply-to".into(), "".into(), BasicConsumeOptions { no_ack: true, ..Default::default() }, FieldTable::default())
                .await.unwrap();
            let mut lat: Vec<u128> = Vec::with_capacity(count);
            let t = Instant::now();
            for i in 0..count {
                let s = Instant::now();
                let p = BasicProperties::default()
                    .with_reply_to("amq.rabbitmq.reply-to".into())
                    .with_correlation_id(i.to_string().into());
                ch.basic_publish("".into(), "bench.rpc".into(), BasicPublishOptions::default(), &body, p).await.unwrap();
                replies.next().await.unwrap().unwrap();
                lat.push(s.elapsed().as_micros());
            }
            let el = t.elapsed();
            lat.sort();
            out(count, el, lat[lat.len() / 2], lat[lat.len() * 99 / 100]);
            conn.close(200, "".into()).await.ok();
        }
        "startup" => {
            let t = Instant::now();
            let (conn, ch) = open().await;
            ch.queue_declare(QUEUE.into(), QueueDeclareOptions { durable: true, ..Default::default() }, FieldTable::default()).await.unwrap();
            conn.close(200, "".into()).await.ok();
            out(1, t.elapsed(), 0, 0);
        }
        _ => { eprintln!("unknown workload"); std::process::exit(2); }
    }
}
