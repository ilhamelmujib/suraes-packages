use axum::{body::Bytes, extract::Path, http::{header, StatusCode}, response::IntoResponse, routing::{get, post}, Router};
use serde::{Deserialize, Serialize};

#[derive(Serialize, Deserialize)]
struct User {
    id: i64,
    name: String,
}

const JSON: [(header::HeaderName, &str); 1] = [(header::CONTENT_TYPE, "application/json")];

async fn plaintext() -> impl IntoResponse {
    ([(header::CONTENT_TYPE, "text/plain; charset=utf-8")], "Hello, World!")
}
async fn json() -> impl IntoResponse {
    (JSON, "{\"message\":\"Hello, World!\"}")
}
async fn user(Path(id): Path<String>) -> impl IntoResponse {
    let u = User { id: id.parse().unwrap_or(0), name: "user".into() };
    (JSON, serde_json::to_vec(&u).unwrap())
}
async fn echo(body: Bytes) -> impl IntoResponse {
    match serde_json::from_slice::<User>(&body) {
        Ok(u) => (StatusCode::OK, JSON, serde_json::to_vec(&u).unwrap()).into_response(),
        Err(_) => StatusCode::BAD_REQUEST.into_response(),
    }
}

#[tokio::main]
async fn main() {
    let addr = std::env::var("ADDR").unwrap_or("127.0.0.1:8080".into());
    let app = Router::new()
        .route("/plaintext", get(plaintext))
        .route("/json", get(json))
        .route("/users/{id}", get(user))
        .route("/echo", post(echo));
    let l = tokio::net::TcpListener::bind(addr).await.unwrap();
    axum::serve(l, app).await.unwrap();
}
