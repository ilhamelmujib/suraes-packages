# bench MCP server (Go)
Official Go SDK `github.com/modelcontextprotocol/go-sdk` v1.9.1. Tools: echo, add, big.
Build: `cd bench/go && go build -o ../../build/bench/go-server .`
Run: `go-server` (stdio) or `go-server --http PORT` (Streamable HTTP at 127.0.0.1:PORT/mcp).
HTTP uses `StreamableHTTPOptions{Stateless: true}`, required by the SDK to accept the 2026-07-28 era; legacy initialize still works (no session id).
