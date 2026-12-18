# bench MCP server (Rust)
Official Rust SDK crate `rmcp` 3.16.0 (tokio, axum). Tools: echo, add, big.
Build: `cd bench/rust && cargo build --release` -> `target/release/bench-server`
Run: `bench-server` (stdio) or `bench-server --http PORT` (Streamable HTTP at 127.0.0.1:PORT/mcp).
Default SDK config: legacy sessions via Mcp-Session-Id, 2026-07-28 requests served statelessly.
