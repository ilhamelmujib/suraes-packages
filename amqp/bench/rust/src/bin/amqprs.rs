// amqprs benchmark client. Usage: amqprs <workload> <count> <size>
use amqprs::{
    callbacks::{DefaultConnectionCallback, ChannelCallback},
    channel::*,
    connection::{Connection, OpenConnectionArguments},
    consumer::AsyncConsumer,
    error::Error,
    BasicProperties, Ack, Cancel, CloseChannel, Deliver, Nack, Return,
};
use async_trait::async_trait;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;
use std::time::{Duration, Instant};
use tokio::sync::{mpsc, Notify};

const QUEUE: &str = "bench.q";
const WINDOW: u64 = 1000;

fn out(n: usize, d: Duration, p50: u128, p99: u128) {
    let s = d.as_secs_f64();
    println!("ok msgs={} secs={:.4} rate={:.0} p50_us={} p99_us={}", n, s, n as f64 / s, p50, p99);
}

fn parse_url() -> OpenConnectionArguments {
    let u = std::env::var("AMQP_URL").unwrap_or_else(|_| "amqp://guest:guest@127.0.0.1:35672/%2f".into());
    // amqp://user:pass@host:port/vhost (vhost %2f = "/")
    let rest = u.strip_prefix("amqp://").expect("amqp:// url");
    let (auth, rest) = rest.split_once('@').unwrap_or(("guest:guest", rest));
    let (hostport, vhost) = rest.split_once('/').unwrap_or((rest, "%2f"));
    let (user, pass) = auth.split_once(':').unwrap_or((auth, ""));
    let (host, port) = hostport.split_once(':').unwrap_or((hostport, "5672"));
    let mut args = OpenConnectionArguments::new(host, port.parse().unwrap(), user, pass);
    if vhost != "%2f" && !vhost.is_empty() {
        args.virtual_host(vhost);
    }
    args
}

async fn open() -> (Connection, Channel) {
    let conn = Connection::open(&parse_url()).await.expect("connect");
    conn.register_callback(DefaultConnectionCallback).await.unwrap();
    let ch = conn.open_channel(None).await.expect("channel");
    (conn, ch)
}

async fn declare(ch: &Channel, name: &str, purge: bool) {
    ch.queue_declare(QueueDeclareArguments::new(name).durable(true).finish()).await.unwrap();
    if purge {
        ch.queue_purge(QueuePurgeArguments::new(name)).await.unwrap();
    }
}

struct ConfirmCb {
    acked: Arc<AtomicU64>,
    notify: Arc<Notify>,
}

#[async_trait]
impl ChannelCallback for ConfirmCb {
    async fn close(&mut self, _c: &Channel, _x: CloseChannel) -> Result<(), Error> { Ok(()) }
    async fn cancel(&mut self, _c: &Channel, _x: Cancel) -> Result<(), Error> { Ok(()) }
    async fn flow(&mut self, _c: &Channel, active: bool) -> Result<bool, Error> { Ok(active) }
    async fn publish_ack(&mut self, _c: &Channel, ack: Ack) {
        self.acked.fetch_max(ack.delivery_tag(), Ordering::Release);
        self.notify.notify_one();
    }
    async fn publish_nack(&mut self, _c: &Channel, _n: Nack) { eprintln!("nack"); std::process::exit(1); }
    async fn publish_return(&mut self, _c: &Channel, _r: Return, _p: BasicProperties, _b: Vec<u8>) {}
}

struct Counter {
    n: u64,
    count: u64,
    auto: bool,
    done: Arc<Notify>,
}

#[async_trait]
impl AsyncConsumer for Counter {
    async fn consume(&mut self, ch: &Channel, d: Deliver, _p: BasicProperties, _b: Vec<u8>) {
        self.n += 1;
        if !self.auto && (self.n % 100 == 0 || self.n == self.count) {
            ch.basic_ack(BasicAckArguments::new(d.delivery_tag(), true)).await.unwrap();
        }
        if self.n == self.count {
            self.done.notify_one();
        }
    }
}

struct Responder;

#[async_trait]
impl AsyncConsumer for Responder {
    async fn consume(&mut self, ch: &Channel, _d: Deliver, p: BasicProperties, b: Vec<u8>) {
        let rt = p.reply_to().cloned().unwrap_or_default();
        let props = BasicProperties::default()
            .with_correlation_id(p.correlation_id().cloned().unwrap_or_default().as_str())
            .finish();
        ch.basic_publish(props, b, BasicPublishArguments::new("", &rt)).await.unwrap();
    }
}

struct Replies(mpsc::UnboundedSender<()>);

#[async_trait]
impl AsyncConsumer for Replies {
    async fn consume(&mut self, _ch: &Channel, _d: Deliver, _p: BasicProperties, _b: Vec<u8>) {
        let _ = self.0.send(());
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
                ch.basic_publish(BasicProperties::default(), body.clone(), BasicPublishArguments::new("", QUEUE))
                    .await.unwrap();
            }
            ch.queue_declare(QueueDeclareArguments::new(QUEUE).passive(true).finish()).await.unwrap();
            out(count, t.elapsed(), 0, 0);
            conn.close().await.ok();
        }
        "confirm" => {
            let (conn, ch) = open().await;
            declare(&ch, QUEUE, true).await;
            let acked = Arc::new(AtomicU64::new(0));
            let notify = Arc::new(Notify::new());
            ch.register_callback(ConfirmCb { acked: acked.clone(), notify: notify.clone() }).await.unwrap();
            ch.confirm_select(ConfirmSelectArguments::default()).await.unwrap();
            let t = Instant::now();
            for i in 0..count as u64 {
                while i - acked.load(Ordering::Acquire) >= WINDOW {
                    notify.notified().await;
                }
                ch.basic_publish(BasicProperties::default(), body.clone(), BasicPublishArguments::new("", QUEUE))
                    .await.unwrap();
            }
            while acked.load(Ordering::Acquire) < count as u64 {
                notify.notified().await;
            }
            out(count, t.elapsed(), 0, 0);
            conn.close().await.ok();
        }
        "consume" | "consume-auto" => {
            let auto = w == "consume-auto";
            let (conn, ch) = open().await;
            if !auto {
                ch.basic_qos(BasicQosArguments::new(0, 1000, false)).await.unwrap();
            }
            let done = Arc::new(Notify::new());
            let t = Instant::now();
            ch.basic_consume(
                Counter { n: 0, count: count as u64, auto, done: done.clone() },
                BasicConsumeArguments::new(QUEUE, "").manual_ack(!auto).finish(),
            ).await.unwrap();
            done.notified().await;
            out(count, t.elapsed(), 0, 0);
            conn.close().await.ok();
        }
        "rpc" => {
            let (conn, ch) = open().await;
            let rch = conn.open_channel(None).await.unwrap();
            declare(&rch, "bench.rpc", true).await;
            rch.basic_consume(Responder, BasicConsumeArguments::new("bench.rpc", "").manual_ack(false).finish()).await.unwrap();
            let (tx, mut rx) = mpsc::unbounded_channel();
            ch.basic_consume(Replies(tx), BasicConsumeArguments::new("amq.rabbitmq.reply-to", "").manual_ack(false).finish()).await.unwrap();
            let mut lat: Vec<u128> = Vec::with_capacity(count);
            let t = Instant::now();
            for i in 0..count {
                let s = Instant::now();
                let props = BasicProperties::default()
                    .with_reply_to("amq.rabbitmq.reply-to")
                    .with_correlation_id(&i.to_string())
                    .finish();
                ch.basic_publish(props, body.clone(), BasicPublishArguments::new("", "bench.rpc")).await.unwrap();
                rx.recv().await.unwrap();
                lat.push(s.elapsed().as_micros());
            }
            let el = t.elapsed();
            lat.sort();
            out(count, el, lat[lat.len() / 2], lat[lat.len() * 99 / 100]);
            conn.close().await.ok();
        }
        "startup" => {
            let t = Instant::now();
            let (conn, ch) = open().await;
            ch.queue_declare(QueueDeclareArguments::new(QUEUE).durable(true).finish()).await.unwrap();
            conn.close().await.ok();
            out(1, t.elapsed(), 0, 0);
        }
        _ => { eprintln!("unknown workload"); std::process::exit(2); }
    }
}
