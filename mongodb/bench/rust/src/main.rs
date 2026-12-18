// The official `mongodb` crate (async, tokio) on the workloads of bench/README.md.
use futures::TryStreamExt;
use mongodb::bson::{doc, oid::ObjectId, Bson, Document};
use mongodb::Client;
use serde::{Deserialize, Serialize};
use std::time::Instant;

#[derive(Serialize, Deserialize, Debug, Clone)]
struct Address {
    city: String,
    zip: String,
}

#[derive(Serialize, Deserialize, Debug, Clone)]
struct Flat {
    name: String,
    age: i32,
    email: String,
    active: bool,
    score: f64,
}

#[derive(Serialize, Deserialize, Debug, Clone)]
struct User {
    #[serde(rename = "_id")]
    id: ObjectId,
    name: String,
    age: i32,
    email: String,
    active: bool,
    score: f64,
    tags: Vec<String>,
    address: Address,
}

fn mk(i: i64) -> Document {
    doc! {
        "name": format!("user-{}", i),
        "age": (i % 90) as i32,
        "email": format!("user{}@example.com", i),
        "active": i % 2 == 0,
        "score": (i as f64) * 0.5,
        "tags": ["a", "b", "c"],
        "address": { "city": "Jakarta", "zip": "12345" },
    }
}

fn ms(t: Instant) -> f64 {
    t.elapsed().as_micros() as f64 / 1000.0
}

fn want(n: &str) -> bool {
    match std::env::var("ONLY") {
        Ok(o) => o.is_empty() || o == n,
        Err(_) => true,
    }
}

fn need_seed() -> bool {
    match std::env::var("ONLY") {
        Ok(o) => o.is_empty() || o == "seed" || o == "find_one_by_id_c1_3000" || o == "find_10k_struct" || o == "find_10k_flat" || o == "find_10k_doc",
        Err(_) => true,
    }
}

fn best_sync(name: &str, mut f: impl FnMut()) {
    if !want(name) {
        return;
    }
    let mut b = f64::MAX;
    for _ in 0..5 {
        let t = Instant::now();
        f();
        b = b.min(ms(t));
    }
    println!("{} {:.2}", name, b);
}

#[tokio::main]
async fn main() {
    let url = std::env::var("MONGO_URL").unwrap();
    let t0 = Instant::now();
    let client = Client::with_uri_str(&url).await.unwrap();
    client.database("admin").run_command(doc! {"ping": 1}).await.unwrap();
    println!("startup {:.2}", ms(t0));
    if std::env::var("ONLY").map(|o| o == "startup_noauth").unwrap_or(false) {
        let t1 = Instant::now();
        let c2 = Client::with_uri_str(&std::env::var("MONGO_URL_NOAUTH").unwrap()).await.unwrap();
        c2.database("admin").run_command(doc! {"ping": 1}).await.unwrap();
        println!("startup_noauth {:.2}", ms(t1));
        return;
    }
    if std::env::var("ONLY").map(|o| o == "startup").unwrap_or(false) {
        return;
    }
    let db = client.database("bench_rust");
    db.drop().await.unwrap();
    let col = db.collection::<Document>("c");

    let d = mk(7);
    let raw = mongodb::bson::to_vec(&d).unwrap();
    best_sync("bson_encode_100k", || {
        for _ in 0..100000 {
            let _ = std::hint::black_box(mongodb::bson::to_vec(&d).unwrap());
        }
    });
    best_sync("bson_decode_100k", || {
        for _ in 0..100000 {
            let _: Document = std::hint::black_box(mongodb::bson::from_slice(&raw).unwrap());
        }
    });
    let mut with_id = mk(7);
    with_id.insert("_id", ObjectId::new());
    let raw2 = mongodb::bson::to_vec(&with_id).unwrap();
    best_sync("bson_decode_struct_100k", || {
        for _ in 0..100000 {
            let _: User = std::hint::black_box(mongodb::bson::from_slice(&raw2).unwrap());
        }
    });

    async fn best<F, Fut>(name: &str, mut f: F)
    where
        F: FnMut() -> Fut,
        Fut: std::future::Future<Output = ()>,
    {
        if !want(name) {
            return;
        }
        let mut b = f64::MAX;
        for _ in 0..5 {
            let t = Instant::now();
            f().await;
            b = b.min(ms(t));
        }
        println!("{} {:.2}", name, b);
    }

    best("insert_one_c1_2000", || async {
        for i in 0..2000 {
            col.insert_one(mk(i)).await.unwrap();
        }
    })
    .await;
    best("insert_one_c32_6400", || async {
        let mut hs = vec![];
        for t in 0..32i64 {
            let c = col.clone();
            hs.push(tokio::spawn(async move {
                for i in 0..200 {
                    c.insert_one(mk(t * 200 + i)).await.unwrap();
                }
            }));
        }
        for h in hs {
            h.await.unwrap();
        }
    })
    .await;
    col.drop().await.unwrap();
    let prebuilt: Vec<Document> = if want("insert_many_10k") { (0..10000).map(mk).collect() } else { vec![] };
    best("insert_many_10k", || async {
        col.insert_many(&prebuilt).await.unwrap();
        col.drop().await.unwrap();
    })
    .await;
    let mut ids: Vec<Bson> = vec![];
    if need_seed() {
        let docs: Vec<Document> = (0..10000).map(mk).collect();
        let res = col.insert_many(docs).await.unwrap();
        for i in 0..res.inserted_ids.len() {
            ids.push(res.inserted_ids[&i].clone());
        }
    }
    let ucol = db.collection::<User>("c");
    best("find_one_by_id_c1_3000", || async {
        for i in 0..3000usize {
            let _u = ucol.find_one(doc! {"_id": ids[(i * 7) % ids.len()].clone()}).await.unwrap().unwrap();
        }
    })
    .await;
    best("find_10k_struct", || async {
        let v: Vec<User> = ucol.find(doc! {}).await.unwrap().try_collect().await.unwrap();
        assert_eq!(v.len(), 10000);
    })
    .await;
    let fcol = db.collection::<Flat>("c");
    best("find_10k_flat", || async {
        let v: Vec<Flat> = fcol.find(doc! {}).await.unwrap().try_collect().await.unwrap();
        assert_eq!(v.len(), 10000);
    })
    .await;
    best("find_10k_doc", || async {
        let v: Vec<Document> = col.find(doc! {}).await.unwrap().try_collect().await.unwrap();
        assert_eq!(v.len(), 10000);
    })
    .await;
    db.drop().await.unwrap();
}
