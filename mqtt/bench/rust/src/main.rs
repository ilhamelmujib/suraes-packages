// The workloads of bench/README.md with rumqttc (MQTT 3.1.1 as `v4`, MQTT 5.0 as `v5`).
use std::env;
use std::time::{Duration, Instant};

fn addr() -> (String, u16) {
    let a = env::var("MQTT_ADDR").unwrap_or_else(|_| "127.0.0.1:1883".to_string());
    let (h, p) = a.rsplit_once(':').unwrap();
    (h.to_string(), p.parse().unwrap())
}

fn result(w: &str, n: usize, secs: f64, extra: &str) {
    println!("RESULT workload={} n={} secs={}{}", w, n, secs, extra);
}

fn percentile(sorted: &[f64], p: usize) -> f64 {
    sorted[sorted.len() * p / 100]
}

fn rtt_extra(mut lat: Vec<f64>) -> String {
    lat.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let mean: f64 = lat.iter().sum::<f64>() / lat.len() as f64;
    format!(" p50_us={} p99_us={} mean_us={}", percentile(&lat, 50), percentile(&lat, 99), mean)
}

macro_rules! bench {
    ($m:ident, { $($path:tt)* }, $qp:path, $cfg:expr) => {
        mod $m {
            use super::*;
            use $($path)*::{AsyncClient, Event, EventLoop, MqttOptions};
            use $qp;
            use $($path)*::{Incoming};
            use tokio::task::JoinHandle;

            fn opts(id: &str) -> MqttOptions {
                let (h, p) = addr();
                let mut o = MqttOptions::new(id, h, p);
                o.set_keep_alive(Duration::from_secs(60));
                $cfg(&mut o);
                o
            }

            fn qos(q: u8) -> QoS {
                match q { 0 => QoS::AtMostOnce, 1 => QoS::AtLeastOnce, _ => QoS::ExactlyOnce }
            }

            /// Polls the event loop, counting what the workload waits for, until it ends.
            fn spawn_loop(mut el: EventLoop, acks: std::sync::Arc<tokio::sync::Semaphore>, msgs: std::sync::Arc<std::sync::atomic::AtomicUsize>, notify: std::sync::Arc<tokio::sync::Notify>) -> JoinHandle<()> {
                tokio::spawn(async move {
                    loop {
                        match el.poll().await {
                            Ok(Event::Incoming(Incoming::PubAck(_))) | Ok(Event::Incoming(Incoming::PubComp(_))) => {
                                acks.add_permits(1);
                            }
                            Ok(Event::Incoming(Incoming::SubAck(_))) => {
                                acks.add_permits(1);
                            }
                            Ok(Event::Incoming(Incoming::Publish(_))) => {
                                msgs.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                                notify.notify_one();
                            }
                            Ok(_) => {}
                            Err(_) => break,
                        }
                    }
                })
            }

            struct Conn {
                client: AsyncClient,
                acks: std::sync::Arc<tokio::sync::Semaphore>,
                msgs: std::sync::Arc<std::sync::atomic::AtomicUsize>,
                notify: std::sync::Arc<tokio::sync::Notify>,
                task: JoinHandle<()>,
            }

            fn connect(id: &str) -> Conn {
                let (client, el) = AsyncClient::new(opts(id), 10000);
                let acks = std::sync::Arc::new(tokio::sync::Semaphore::new(0));
                let msgs = std::sync::Arc::new(std::sync::atomic::AtomicUsize::new(0));
                let notify = std::sync::Arc::new(tokio::sync::Notify::new());
                let task = spawn_loop(el, acks.clone(), msgs.clone(), notify.clone());
                Conn { client, acks, msgs, notify, task }
            }

            pub async fn publish(w: &str, n: usize, size: usize, q: u8) {
                let c = connect(&format!("bench-pub-{}", w));
                let data = vec![120u8; size];
                let start = Instant::now();
                for _ in 0..n {
                    c.client.publish("bench/pub", qos(q), false, data.clone()).await.unwrap();
                }
                if q > 0 {
                    let _ = c.acks.acquire_many(n as u32).await.unwrap();
                }
                // everything queued is written before the disconnect goes out
                c.client.disconnect().await.unwrap();
                let _ = c.task.await;
                result(w, n, start.elapsed().as_secs_f64(), "");
            }

            pub async fn pubsub(w: &str, n: usize, size: usize, q: u8) {
                let sc = connect(&format!("bench-sub-{}", w));
                let pc = connect(&format!("bench-pub-{}", w));
                sc.client.subscribe("bench/ps", qos(q)).await.unwrap();
                let _ = sc.acks.acquire().await.unwrap();
                let data = vec![120u8; size];
                let start = Instant::now();
                let publisher = {
                    let client = pc.client.clone();
                    tokio::spawn(async move {
                        for _ in 0..n {
                            client.publish("bench/ps", qos(q), false, data.clone()).await.unwrap();
                        }
                    })
                };
                while sc.msgs.load(std::sync::atomic::Ordering::Relaxed) < n {
                    sc.notify.notified().await;
                }
                let secs = start.elapsed().as_secs_f64();
                let _ = publisher.await;
                result(w, n, secs, "");
                let _ = sc.client.disconnect().await;
                let _ = pc.client.disconnect().await;
            }

            pub async fn rtt(w: &str, n: usize, q: u8) {
                let c = connect(&format!("bench-rtt-{}", w));
                c.client.subscribe("bench/rtt", qos(q)).await.unwrap();
                let _ = c.acks.acquire().await.unwrap();
                let data = b"0123456789abcdef".to_vec();
                for _ in 0..1000 {
                    let before = c.msgs.load(std::sync::atomic::Ordering::Relaxed);
                    c.client.publish("bench/rtt", qos(q), false, data.clone()).await.unwrap();
                    while c.msgs.load(std::sync::atomic::Ordering::Relaxed) == before {
                        c.notify.notified().await;
                    }
                }
                let mut lat = Vec::with_capacity(n);
                let start = Instant::now();
                for _ in 0..n {
                    let t = Instant::now();
                    let before = c.msgs.load(std::sync::atomic::Ordering::Relaxed);
                    c.client.publish("bench/rtt", qos(q), false, data.clone()).await.unwrap();
                    while c.msgs.load(std::sync::atomic::Ordering::Relaxed) == before {
                        c.notify.notified().await;
                    }
                    lat.push(t.elapsed().as_secs_f64() * 1e6);
                }
                let secs = start.elapsed().as_secs_f64();
                result(w, n, secs, &rtt_extra(lat));
                let _ = c.client.disconnect().await;
            }

            pub async fn conns(n: usize) {
                let start = Instant::now();
                let mut all = Vec::new();
                for i in 0..n {
                    let (h, p) = addr();
                    let mut o = MqttOptions::new(format!("bench-conn-{}", i), h, p);
                    o.set_keep_alive(Duration::from_secs(60));
                    let (client, mut el) = AsyncClient::new(o, 10);
                    let (tx, rx) = tokio::sync::oneshot::channel::<()>();
                    let mut tx = Some(tx);
                    let task = tokio::spawn(async move {
                        loop {
                            match el.poll().await {
                                Ok(Event::Incoming(Incoming::ConnAck(_))) => {
                                    if let Some(t) = tx.take() { let _ = t.send(()); }
                                }
                                Ok(_) => {}
                                Err(_) => break,
                            }
                        }
                    });
                    all.push((client, task, rx));
                }
                for (_, _, rx) in all.iter_mut() {
                    let _ = rx.await;
                }
                result("conns", n, start.elapsed().as_secs_f64(), "");
                tokio::time::sleep(Duration::from_millis(500)).await;
                for (client, task, _) in all {
                    let _ = client.disconnect().await;
                    let _ = task.await;
                }
            }

            pub async fn startup() {
                let t = Instant::now();
                let c = connect("bench-startup");
                c.client.publish("bench/first", QoS::AtLeastOnce, false, b"x".to_vec()).await.unwrap();
                let _ = c.acks.acquire().await.unwrap();
                result("startup", 1, t.elapsed().as_secs_f64(), "");
                let _ = c.client.disconnect().await;
                let _ = c.task.await;
            }
        }
    };
}

bench!(v4, { rumqttc }, rumqttc::QoS, |o: &mut rumqttc::MqttOptions| {
    o.set_max_packet_size(10 * 1024 * 1024, 10 * 1024 * 1024);
    o.set_inflight(1000);
});
bench!(v5, { rumqttc::v5 }, rumqttc::v5::mqttbytes::QoS, |o: &mut rumqttc::v5::MqttOptions| {
    o.set_max_packet_size(Some(10 * 1024 * 1024));
    o.set_outgoing_inflight_upper_limit(1000);
});

macro_rules! run {
    ($m:ident, $w:expr) => {
        match $w {
            "startup" => $m::startup().await,
            "pub-q0-small" => $m::publish($w, 2000000, 16, 0).await,
            "pub-q0-1k" => $m::publish($w, 500000, 1024, 0).await,
            "pub-q1-small" => $m::publish($w, 500000, 16, 1).await,
            "pub-q1-1k" => $m::publish($w, 200000, 1024, 1).await,
            "pub-q2-small" => $m::publish($w, 200000, 16, 2).await,
            "pub-q2-1k" => $m::publish($w, 100000, 1024, 2).await,
            "pubsub-q0-small" => $m::pubsub($w, 500000, 16, 0).await,
            "pubsub-q0-1k" => $m::pubsub($w, 200000, 1024, 0).await,
            "pubsub-q1-small" => $m::pubsub($w, 300000, 16, 1).await,
            "pubsub-q1-1k" => $m::pubsub($w, 100000, 1024, 1).await,
            "rtt-q0" => $m::rtt($w, 20000, 0).await,
            "rtt-q1" => $m::rtt($w, 20000, 1).await,
            "conns" => $m::conns(1000).await,
            _ => panic!("unknown workload"),
        }
    };
}

#[tokio::main]
async fn main() {
    let w = env::args().nth(1).unwrap_or_else(|| "startup".to_string());
    let v: u32 = env::var("MQTT_VERSION").ok().and_then(|s| s.parse().ok()).unwrap_or(4);
    if v == 5 {
        run!(v5, w.as_str());
    } else {
        run!(v4, w.as_str());
    }
}
