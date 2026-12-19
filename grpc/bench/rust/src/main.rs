use std::pin::Pin;
use std::time::{Duration, Instant};

use tokio_stream::Stream;
use tonic::{transport::Server, Request, Response, Status};

pub mod hello_world {
    tonic::include_proto!("helloworld");
}

use hello_world::greeter_client::GreeterClient;
use hello_world::greeter_server::{Greeter, GreeterServer};
use hello_world::{HelloReply, HelloRequest};

#[derive(Default)]
pub struct MyGreeter {}

type Replies = Pin<Box<dyn Stream<Item = Result<HelloReply, Status>> + Send>>;

#[tonic::async_trait]
impl Greeter for MyGreeter {
    async fn say_hello(&self, request: Request<HelloRequest>) -> Result<Response<HelloReply>, Status> {
        Ok(Response::new(HelloReply { message: request.into_inner().name }))
    }

    type SayHellosStream = Replies;

    // The count is the number at the start of the name.
    async fn say_hellos(&self, request: Request<HelloRequest>) -> Result<Response<Replies>, Status> {
        let name = request.into_inner().name;
        let n: usize = name.split(' ').next().unwrap_or("0").parse().unwrap_or(0);
        let reply = HelloReply { message: name };
        let s = tokio_stream::iter((0..n).map(move |_| Ok(reply.clone())));
        Ok(Response::new(Box::pin(s)))
    }
}

async fn client(addr: String, conc: usize, n: usize, size: usize) -> Result<(), Box<dyn std::error::Error>> {
    let c = GreeterClient::connect(format!("http://{}", addr)).await?;
    let name = "x".repeat(size);
    c.clone().say_hello(HelloRequest { name: name.clone() }).await?;
    let start = Instant::now();
    let mut tasks = Vec::new();
    for _ in 0..conc {
        let mut c = c.clone();
        let name = name.clone();
        let mine = n / conc;
        tasks.push(tokio::spawn(async move {
            let mut lat = Vec::with_capacity(mine);
            for _ in 0..mine {
                let t0 = Instant::now();
                let r = c.say_hello(HelloRequest { name: name.clone() }).await.expect("call failed");
                assert_eq!(r.into_inner().message.len(), size);
                lat.push(t0.elapsed());
            }
            lat
        }));
    }
    let mut all: Vec<Duration> = Vec::new();
    for t in tasks {
        all.extend(t.await?);
    }
    let secs = start.elapsed().as_secs_f64();
    all.sort();
    let us = |p: f64| all[(p * (all.len() - 1) as f64) as usize].as_nanos() as f64 / 1000.0;
    println!("{{\"calls\": {}, \"seconds\": {:.4}, \"rate\": {:.0}, \"p50_us\": {:.1}, \"p99_us\": {:.1}}}", all.len(), secs, all.len() as f64 / secs, us(0.5), us(0.99));
    Ok(())
}

async fn stream(addr: String, count: usize, size: usize) -> Result<(), Box<dyn std::error::Error>> {
    let mut c = GreeterClient::connect(format!("http://{}", addr)).await?;
    let mut name = format!("{} ", count);
    name.push_str(&"x".repeat(size - name.len()));
    let start = Instant::now();
    let mut s = c.say_hellos(HelloRequest { name }).await?.into_inner();
    let mut got = 0;
    while let Some(r) = s.message().await? {
        assert_eq!(r.message.len(), size);
        got += 1;
    }
    let secs = start.elapsed().as_secs_f64();
    assert_eq!(got, count);
    println!("{{\"messages\": {}, \"seconds\": {:.4}, \"rate\": {:.0}}}", got, secs, got as f64 / secs);
    Ok(())
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<String> = std::env::args().collect();
    let mt = args.len() > 3 && args[3] == "mt" || args[1] != "server";
    let rt = if mt {
        tokio::runtime::Builder::new_multi_thread().enable_all().build()?
    } else {
        tokio::runtime::Builder::new_current_thread().enable_all().build()?
    };
    let num = |i: usize| args[i].parse::<usize>().unwrap();
    match args[1].as_str() {
        "client" => rt.block_on(client(args[2].clone(), num(3), num(4), num(5))),
        "stream" => rt.block_on(stream(args[2].clone(), num(3), num(4))),
        _ => {
            let addr = args[2].parse()?;
            rt.block_on(async {
                Server::builder()
                    .add_service(GreeterServer::new(MyGreeter::default()))
                    .serve(addr)
                    .await
            })?;
            Ok(())
        }
    }
}
