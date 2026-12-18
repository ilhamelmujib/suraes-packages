use actix_web::{web, App, HttpResponse, HttpServer};
use serde::{Deserialize, Serialize};

#[derive(Serialize, Deserialize)]
struct User {
    id: i64,
    name: String,
}

async fn plaintext() -> HttpResponse {
    HttpResponse::Ok().content_type("text/plain; charset=utf-8").body("Hello, World!")
}
async fn json() -> HttpResponse {
    HttpResponse::Ok().content_type("application/json").body("{\"message\":\"Hello, World!\"}")
}
async fn user(id: web::Path<String>) -> HttpResponse {
    let u = User { id: id.parse().unwrap_or(0), name: "user".into() };
    HttpResponse::Ok().content_type("application/json").body(serde_json::to_vec(&u).unwrap())
}
async fn echo(body: web::Bytes) -> HttpResponse {
    match serde_json::from_slice::<User>(&body) {
        Ok(u) => HttpResponse::Ok().content_type("application/json").body(serde_json::to_vec(&u).unwrap()),
        Err(_) => HttpResponse::BadRequest().finish(),
    }
}

#[actix_web::main]
async fn main() -> std::io::Result<()> {
    let addr = std::env::var("ADDR").unwrap_or("127.0.0.1:8080".into());
    // default workers = number of cores
    HttpServer::new(|| {
        App::new()
            .route("/plaintext", web::get().to(plaintext))
            .route("/json", web::get().to(json))
            .route("/users/{id}", web::get().to(user))
            .route("/echo", web::post().to(echo))
    })
    .backlog(1024)
    .bind(addr)?
    .run()
    .await
}
