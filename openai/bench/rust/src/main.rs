// async-openai on the workloads of bench/README.md: `openaibench <workload>`.
use async_openai::{
    config::OpenAIConfig,
    types::chat::{
        ChatCompletionRequestMessage, ChatCompletionRequestSystemMessage,
        ChatCompletionRequestUserMessage, CreateChatCompletionRequest,
        CreateChatCompletionRequestArgs,
    },
    types::embeddings::{CreateEmbeddingRequestArgs, EmbeddingInput, EncodingFormat},
    Client,
};
use futures::StreamExt;
use std::time::Instant;

fn emit(name: &str, ops: usize, secs: f64, mut lat: Vec<f64>, check: i64) {
    lat.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let (mut p50, mut p99) = (0.0, 0.0);
    if !lat.is_empty() {
        p50 = lat[lat.len() / 2];
        p99 = lat[(lat.len() * 99 / 100).min(lat.len() - 1)];
    }
    println!("{}\t{}\t{:.6}\t{:.0}\t{:.0}\t{}", name, ops, secs, p50 * 1e6, p99 * 1e6, check);
}

fn client() -> Client<OpenAIConfig> {
    let base = std::env::var("BENCH_URL").unwrap_or("http://127.0.0.1:8080/v1".into());
    Client::with_config(OpenAIConfig::new().with_api_base(base).with_api_key("sk-bench"))
}

fn request(model: &str) -> CreateChatCompletionRequest {
    CreateChatCompletionRequestArgs::default()
        .model(model)
        .messages(vec![
            ChatCompletionRequestMessage::System(ChatCompletionRequestSystemMessage::from("You are a benchmark.")),
            ChatCompletionRequestMessage::User(ChatCompletionRequestUserMessage::from("Say hello.")),
        ])
        .temperature(0.7)
        .max_tokens(64u32)
        .build()
        .unwrap()
}

async fn chat(c: &Client<OpenAIConfig>, tasks: usize, each: usize) {
    let t0 = Instant::now();
    let mut handles = vec![];
    for _ in 0..tasks {
        let c = c.clone();
        handles.push(tokio::spawn(async move {
            let mut mine = Vec::with_capacity(each);
            for _ in 0..each {
                let a = Instant::now();
                let r = c.chat().create(request("bench")).await.expect("chat failed");
                assert!(!r.choices.is_empty());
                mine.push(a.elapsed().as_secs_f64());
            }
            mine
        }));
    }
    let mut lats = vec![];
    for h in handles {
        lats.extend(h.await.unwrap());
    }
    emit(&format!("chat{}", tasks), tasks * each, t0.elapsed().as_secs_f64(), lats, 0);
}

#[tokio::main]
async fn main() {
    let what = std::env::args().nth(1).unwrap_or("startup".into());
    let c = client();
    match what.as_str() {
        "startup" => {
            let t0 = Instant::now();
            let r = c.chat().create(request("bench")).await.unwrap();
            let n = r.choices[0].message.content.as_ref().map(|s| s.len()).unwrap_or(0);
            emit("startup", 1, t0.elapsed().as_secs_f64(), vec![], n as i64);
        }
        "chat1" => chat(&c, 1, 2000).await,
        "chat64" => chat(&c, 64, 125).await,
        "stream" => {
            let t0 = Instant::now();
            let mut s = c.chat().create_stream(request("stream-100000")).await.unwrap();
            let (mut events, mut size) = (0usize, 0i64);
            while let Some(r) = s.next().await {
                let ch = r.unwrap();
                for choice in ch.choices {
                    if let Some(t) = choice.delta.content {
                        if !t.is_empty() {
                            size += t.len() as i64;
                            events += 1;
                        }
                    }
                }
            }
            emit("stream", events, t0.elapsed().as_secs_f64(), vec![], size);
        }
        "ttft" => {
            let (mut lat, mut size) = (vec![], 0i64);
            let t0 = Instant::now();
            for _ in 0..300 {
                let a = Instant::now();
                let mut s = c.chat().create_stream(request("stream-20")).await.unwrap();
                let mut first = true;
                while let Some(r) = s.next().await {
                    for choice in r.unwrap().choices {
                        if let Some(t) = choice.delta.content {
                            if first && !t.is_empty() {
                                lat.push(a.elapsed().as_secs_f64());
                                first = false;
                            }
                            size += t.len() as i64;
                        }
                    }
                }
            }
            emit("ttft", 300, t0.elapsed().as_secs_f64(), lat, size);
        }
        "embedf" | "embedb" => {
            let b64 = what == "embedb";
            let t0 = Instant::now();
            let mut sum = 0.0f64;
            for _ in 0..3 {
                let req = CreateEmbeddingRequestArgs::default()
                    .model("embed-2048-1536")
                    .input(EmbeddingInput::StringArray(vec!["hello".to_string()]))
                    .encoding_format(if b64 { EncodingFormat::Base64 } else { EncodingFormat::Float })
                    .build()
                    .unwrap();
                if b64 {
                    let r = c.embeddings().create_base64(req).await.unwrap();
                    for e in r.data {
                        let v: Vec<f32> = e.embedding.into();
                        sum += v[0] as f64 + v[v.len() - 1] as f64;
                    }
                } else {
                    let r = c.embeddings().create(req).await.unwrap();
                    for e in r.data {
                        sum += e.embedding[0] as f64 + e.embedding[e.embedding.len() - 1] as f64;
                    }
                }
            }
            emit(&what, 3, t0.elapsed().as_secs_f64(), vec![], (sum * 1e6) as i64);
        }
        _ => panic!("unknown workload"),
    }
}
