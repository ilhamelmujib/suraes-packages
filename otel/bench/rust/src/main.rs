use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Weak};
use std::time::{Duration, Instant};

use opentelemetry::metrics::MeterProvider as _;
use opentelemetry::trace::{Span as _, Status, Tracer as _, TracerProvider as _};
use opentelemetry::{InstrumentationScope, KeyValue};
use opentelemetry_otlp::{Protocol, SpanExporter as OtlpSpanExporter, WithExportConfig};
use opentelemetry_sdk::error::OTelSdkResult;
use opentelemetry_sdk::metrics::data::{AggregatedMetrics, MetricData, ResourceMetrics};
use opentelemetry_sdk::metrics::reader::MetricReader;
use opentelemetry_sdk::metrics::{
    InstrumentKind, ManualReader, Pipeline, SdkMeterProvider, Temporality,
};
use opentelemetry_sdk::trace::{
    BatchConfigBuilder, BatchSpanProcessor, Sampler, SdkTracerProvider, SpanData, SpanExporter,
};
use opentelemetry_sdk::Resource;

fn resource() -> Resource {
    Resource::builder_empty()
        .with_attribute(KeyValue::new("service.name", "bench"))
        .build()
}

fn scaled(n: u64, scale: f64) -> u64 {
    (((n as f64) * scale) as u64).max(8)
}

// ---- discard exporter that counts spans ----
#[derive(Debug, Clone)]
struct CountExporter(Arc<AtomicU64>);
impl SpanExporter for CountExporter {
    fn export(&self, batch: Vec<SpanData>) -> impl std::future::Future<Output = OTelSdkResult> + Send {
        self.0.fetch_add(batch.len() as u64, Ordering::Relaxed);
        std::future::ready(Ok(()))
    }
}

// ---- manual reader shared via Arc so we can collect after handing it to the provider ----
#[derive(Debug, Clone)]
struct SharedReader(Arc<ManualReader>);
impl MetricReader for SharedReader {
    fn register_pipeline(&self, p: Weak<Pipeline>) {
        self.0.register_pipeline(p)
    }
    fn collect(&self, rm: &mut ResourceMetrics) -> OTelSdkResult {
        self.0.collect(rm)
    }
    fn force_flush(&self) -> OTelSdkResult {
        self.0.force_flush()
    }
    fn shutdown_with_timeout(&self, t: Duration) -> OTelSdkResult {
        self.0.shutdown_with_timeout(t)
    }
    fn temporality(&self, k: InstrumentKind) -> Temporality {
        self.0.temporality(k)
    }
}

fn batch_provider<E: SpanExporter + 'static>(
    exp: E,
    sampler: Sampler,
    queue: usize,
) -> SdkTracerProvider {
    let cfg = BatchConfigBuilder::default()
        .with_max_queue_size(queue)
        .with_max_export_batch_size(512)
        .with_scheduled_delay(Duration::from_secs(5))
        .build();
    let proc = BatchSpanProcessor::builder(exp).with_batch_config(cfg).build();
    SdkTracerProvider::builder()
        .with_resource(resource())
        .with_sampler(sampler)
        .with_span_processor(proc)
        .build()
}

fn span_loop(tracer: &opentelemetry_sdk::trace::SdkTracer, n: u64) {
    for _ in 0..n {
        let mut s = tracer.start("GET /orders");
        s.set_attribute(KeyValue::new("http.request.method", "GET"));
        s.set_attribute(KeyValue::new("http.response.status_code", 200i64));
        s.set_attribute(KeyValue::new("url.path", "/orders/42"));
        s.end();
    }
}

fn wl_span_off(scale: f64) -> (u64, f64, String) {
    let n = scaled(5_000_000, scale);
    let prov = batch_provider(CountExporter(Arc::new(AtomicU64::new(0))), Sampler::AlwaysOff, 2048);
    let tracer = prov.tracer("bench");
    let t = Instant::now();
    span_loop(&tracer, n);
    let secs = t.elapsed().as_secs_f64();
    let _ = prov.shutdown();
    (n, secs, String::new())
}

fn wl_span_on(scale: f64, threads: u64) -> (u64, f64, String) {
    let n = scaled(1_000_000, scale) / threads * threads;
    let cnt = Arc::new(AtomicU64::new(0));
    let prov = batch_provider(CountExporter(cnt.clone()), Sampler::AlwaysOn, 2048);
    let tracer = prov.tracer("bench");
    let t = Instant::now();
    if threads == 1 {
        span_loop(&tracer, n);
    } else {
        std::thread::scope(|sc| {
            for _ in 0..threads {
                let tr = tracer.clone();
                sc.spawn(move || span_loop(&tr, n / threads));
            }
        });
    }
    let secs = t.elapsed().as_secs_f64();
    let _ = prov.shutdown();
    let exported = cnt.load(Ordering::Relaxed);
    (n, secs, format!(" dropped={}", n.saturating_sub(exported)))
}

fn wl_export_batch(scale: f64) -> (u64, f64, String) {
    let n = scaled(200_000, scale);
    let base = std::env::var("OTLP_ENDPOINT").unwrap_or_else(|_| "http://127.0.0.1:14318".into());
    let url = format!("{}/v1/traces", base.trim_end_matches('/'));
    let exp = OtlpSpanExporter::builder()
        .with_http()
        .with_protocol(Protocol::HttpBinary)
        .with_endpoint(url)
        .build()
        .expect("otlp exporter");
    let prov = batch_provider(exp, Sampler::AlwaysOn, 262_144);
    let tracer = prov.tracer("bench");
    let t = Instant::now();
    for i in 0..n {
        let mut s = tracer.start("GET /orders");
        s.set_attribute(KeyValue::new("http.request.method", "GET"));
        s.set_attribute(KeyValue::new("http.response.status_code", 200i64));
        s.set_attribute(KeyValue::new("url.path", "/orders/42"));
        s.set_attribute(KeyValue::new("cache.hit", true));
        s.set_attribute(KeyValue::new("latency.ms", 12.5f64));
        s.add_event("cache.miss", vec![KeyValue::new("key", "orders:42")]);
        if i % 10 == 9 {
            s.set_status(Status::error("boom"));
        }
        s.end();
    }
    let r = prov.shutdown();
    let secs = t.elapsed().as_secs_f64();
    if let Err(e) = r {
        eprintln!("shutdown error: {e:?}");
        std::process::exit(2);
    }
    (n, secs, String::new())
}

fn meter() -> (SdkMeterProvider, Arc<ManualReader>) {
    let reader = Arc::new(ManualReader::builder().build());
    let prov = SdkMeterProvider::builder()
        .with_resource(resource())
        .with_reader(SharedReader(reader.clone()))
        .build();
    (prov, reader)
}

/// returns (sum for counters / count for histograms)
fn collect_total(reader: &ManualReader) -> u64 {
    let mut rm = ResourceMetrics::default();
    reader.collect(&mut rm).expect("collect");
    let mut total = 0u64;
    for sm in rm.scope_metrics() {
        for m in sm.metrics() {
            match m.data() {
                AggregatedMetrics::U64(MetricData::Sum(s)) => {
                    total += s.data_points().map(|d| d.value()).sum::<u64>()
                }
                AggregatedMetrics::F64(MetricData::Histogram(h)) => {
                    total += h.data_points().map(|d| d.count()).sum::<u64>()
                }
                _ => {}
            }
        }
    }
    total
}

fn verify(got: u64, want: u64) {
    if got != want {
        eprintln!("VERIFY FAILED: got {got} want {want}");
        std::process::exit(1);
    }
}

fn wl_counter(scale: f64, base_n: u64, attrs: bool, threads: u64) -> (u64, f64, String) {
    let n = scaled(base_n, scale) / threads * threads;
    let (prov, reader) = meter();
    let meter = prov.meter_with_scope(InstrumentationScope::builder("bench").build());
    let c = meter.u64_counter("requests").build();
    let run = |c: &opentelemetry::metrics::Counter<u64>, k: u64| {
        if attrs {
            for _ in 0..k {
                // construct per call, as an idiomatic call site would
                c.add(
                    1,
                    &[
                        KeyValue::new("http.request.method", "GET"),
                        KeyValue::new("http.route", "/orders/:id"),
                        KeyValue::new("http.response.status_code", 200i64),
                    ],
                );
            }
        } else {
            for _ in 0..k {
                c.add(1, &[]);
            }
        }
    };
    let t = Instant::now();
    if threads == 1 {
        run(&c, n);
    } else {
        std::thread::scope(|sc| {
            for _ in 0..threads {
                let c = c.clone();
                let run = &run;
                sc.spawn(move || run(&c, n / threads));
            }
        });
    }
    let secs = t.elapsed().as_secs_f64();
    verify(collect_total(&reader), n);
    let _ = prov.shutdown();
    (n, secs, String::new())
}

fn wl_histogram(scale: f64) -> (u64, f64, String) {
    let n = scaled(5_000_000, scale);
    let (prov, reader) = meter();
    let meter = prov.meter_with_scope(InstrumentationScope::builder("bench").build());
    let h = meter
        .f64_histogram("latency")
        .with_boundaries(vec![
            0.0, 5.0, 10.0, 25.0, 50.0, 75.0, 100.0, 250.0, 500.0, 750.0, 1000.0, 2500.0,
            5000.0, 7500.0, 10000.0,
        ])
        .build();
    let t = Instant::now();
    for i in 0..n {
        h.record(
            (i % 1000) as f64 / 10.0,
            &[
                KeyValue::new("http.route", "/orders/:id"),
                KeyValue::new("http.response.status_code", 200i64),
            ],
        );
    }
    let secs = t.elapsed().as_secs_f64();
    verify(collect_total(&reader), n);
    let _ = prov.shutdown();
    (n, secs, String::new())
}

fn main() {
    let name = std::env::args().nth(1).unwrap_or_default();
    let scale: f64 = std::env::var("BENCH_SCALE")
        .ok()
        .and_then(|s| s.parse().ok())
        .unwrap_or(1.0);
    let (n, secs, extra) = match name.as_str() {
        "span-off" => wl_span_off(scale),
        "span-on" => wl_span_on(scale, 1),
        "span-on-par" => wl_span_on(scale, 8),
        "export-batch" => wl_export_batch(scale),
        "counter-add" => wl_counter(scale, 20_000_000, false, 1),
        "counter-add-attrs" => wl_counter(scale, 5_000_000, true, 1),
        "counter-par" => wl_counter(scale, 8_000_000, true, 8),
        "histogram-record" => wl_histogram(scale),
        _ => {
            eprintln!("unknown workload {name:?}");
            std::process::exit(64);
        }
    };
    println!("RESULT workload={name} n={n} secs={secs:.6}{extra}");
}
