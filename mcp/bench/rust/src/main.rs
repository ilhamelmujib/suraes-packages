use std::sync::Arc;

use rmcp::{
    handler::server::{router::tool::ToolRouter, wrapper::Parameters},
    model::{Implementation, ServerCapabilities, ServerConfig},
    schemars, tool, tool_handler, tool_router,
    transport::streamable_http_server::{
        session::local::LocalSessionManager, StreamableHttpServerConfig, StreamableHttpService,
    },
    ServerHandler, ServiceExt,
};
use serde::Deserialize;

#[derive(Deserialize, schemars::JsonSchema)]
struct EchoIn {
    text: String,
}

#[derive(Deserialize, schemars::JsonSchema)]
struct AddIn {
    a: i64,
    b: i64,
}

fn default_bytes() -> i64 {
    10000
}

#[derive(Deserialize, schemars::JsonSchema)]
struct BigIn {
    #[serde(default = "default_bytes")]
    bytes: i64,
}

#[derive(Clone)]
struct Bench {
    tool_router: ToolRouter<Bench>,
}

#[tool_router]
impl Bench {
    fn new() -> Self {
        Self { tool_router: Self::tool_router() }
    }

    #[tool(description = "Echo text")]
    fn echo(&self, Parameters(EchoIn { text }): Parameters<EchoIn>) -> String {
        text
    }

    #[tool(description = "Add two integers")]
    fn add(&self, Parameters(AddIn { a, b }): Parameters<AddIn>) -> String {
        (a + b).to_string()
    }

    #[tool(description = "Return N ASCII bytes")]
    fn big(&self, Parameters(BigIn { bytes }): Parameters<BigIn>) -> String {
        const PAT: &str = "0123456789abcdef";
        let n = bytes.max(0) as usize;
        PAT.repeat(n / PAT.len() + 1)[..n].to_string()
    }
}

#[tool_handler]
impl ServerHandler for Bench {
    fn get_info(&self) -> ServerConfig {
        ServerConfig::new(ServerCapabilities::builder().enable_tools().build())
            .with_server_info(Implementation::new("bench", "0.1.0"))
    }
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<String> = std::env::args().collect();
    if args.len() >= 3 && args[1] == "--http" {
        let service = StreamableHttpService::new(
            || Ok(Bench::new()),
            Arc::new(LocalSessionManager::default()),
            StreamableHttpServerConfig::default(),
        );
        let router = axum::Router::new().nest_service("/mcp", service);
        let listener = tokio::net::TcpListener::bind(format!("127.0.0.1:{}", args[2])).await?;
        axum::serve(listener, router).await?;
    } else {
        let running = Bench::new().serve(rmcp::transport::stdio()).await?;
        running.waiting().await?;
    }
    Ok(())
}
