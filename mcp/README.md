<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-mcp-dark.svg?v=5">
  <img alt="Suraes + the Model Context Protocol" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/banner-mcp-light.svg?v=5" width="100%">
</picture>
</p>

<p align="center">
  <a href="CHANGELOG.md"><img alt="version 0.3.3" src="https://img.shields.io/badge/mcp-v0.3.3-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="spec" src="https://img.shields.io/badge/MCP-2026--07--28%20%C2%B7%202025--11--25%20%C2%B7%20older-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

<h3 align="center">An MCP server in a dozen lines, and the client to call it.</h3>

<p align="center">
  Both eras of the protocol (2026-07-28 and 2025-11-25 down to 2024-11-05) on both sides,<br>
  over stdio and Streamable HTTP. Your <code>@tool</code> functions become MCP tools as they are.
</p>

<p align="center">
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#what-it-does">Features</a> ·
  <a href="#guides">Guides</a> ·
  <a href="#limits">Limits</a> ·
  <a href="bench/">Run the benchmarks</a>
</p>

## Benchmarks

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/bench-mcp-dark.svg?v=5">
  <img alt="pkg.mcp against the fastest official SDK in each workload, macOS" src="https://raw.githubusercontent.com/ilhamelmujib/suraes-packages/main/assets/bench-mcp-light.svg?v=5" width="100%">
</picture>
</p>

The same three tools (`echo`, `add`, `big`: 10 KB of text) in a server written with the official
SDK of Rust (`rmcp` 3.16.0), Go (`go-sdk` 1.9.1), TypeScript (2.6.0, node 24) and Python (`mcp` 2.3.0)
and with this package, all driven by one program that speaks raw JSON-RPC. Median of 5 runs,
tool calls a second, higher is better. Apple M5, macOS. [bench/](bench/) has the programs and the method.

Protocol 2026-07-28:

| | Suraes | Rust<br><sub>rmcp</sub> | Go<br><sub>go-sdk</sub> | TypeScript | Python |
|---|---:|---:|---:|---:|---:|
| stdio, one call at a time | **44,806** | 31,060 | 26,646 | 34,103 | 2,378 |
| stdio, 32 in flight | **132,818** | 37,289 | 59,655 | 73,319 | 3,432 |
| stdio, 16 in flight, 10 KB results | **83,146** | 34,268 | 35,446 | 42,786 | 3,316 |
| HTTP, one call at a time | **23,581** | 13,982 | 12,630 | 5,967 | 2,456 |
| HTTP, 16 connections | **96,277** | 62,687 | 24,554 | 9,528 | 3,834 |
| HTTP, 16 connections, 10 KB results | **38,667** | 35,271 | 15,137 | 7,573 | 3,781 |
| start to the first answer, ms | **2.0** | 2.2 | 4.1 | 69.6 | 226.9 |
| peak memory, stdio, 32 in flight, MB | **3.3** | 5.4 | 21.5 | 229.9 | 73.8 |

With the legacy revision (2025-11-25, `initialize` first) Suraes is ahead in the same six rows
(for example 174,483 calls a second on stdio with 32 in flight against 112,208 for TypeScript,
the next best, and 100,369 on HTTP with 16 connections against 61,576 for Go) and in start-up time
(1.9 ms against 2.2 ms for Rust); its peak memory there, 5.4 MB, is a tie with Rust's 5.4 MB (a
legacy stdio session grows by about 120 bytes a request: a request line is made by the task that
reads the input and freed by the task that serves it, and the runtime puts a freed small block on the
free list of the thread that freed it, so it is not reused by the reader). The whole table is in
[bench/RESULTS.md](bench/RESULTS.md).

The Go server had to be run stateless over HTTP: with the SDK's default options it refuses the
modern revision. These are one machine's numbers for one small workload (a tool that does nothing),
so they measure the protocol and the transport, not your tools; Linux was not measured.


## Install

```sh
suraes add mcp
```

mcp 0.2 needs Suraes 0.4. With Suraes 0.3, use mcp 0.1.0:
`suraes add mcp --git https://github.com/ilhamelmujib/suraes-packages.git --tag mcp-v0.1.0 --dir mcp`.

```suraes
import pkg.mcp
```

## Quick start

A server for a client such as Claude Code. `@tool` on a function makes `weatherTool()`, a
`std.ai` tool whose description is the function's `///` comment and whose schema comes
from its parameters; `server.tools` takes it as it is.

```suraes
import pkg.mcp

/// Returns the weather in a city.
/// @param city the city's name in English.
@tool
fun weather(city: String) -> String = if city == "Paris" { "sunny, 21 °C" } else { "rain, 12 °C" }

fun main() -> Result[(), Error] {
    var server = mcp.Server(name="weather", version="0.1.0")
    server.tools([weatherTool()])
    server.serveStdio()
}
```

```sh
suraes build examples/weather.sur -o weather
claude mcp add weather -- ./weather
```

The same server over HTTP is `server.serveHttp("127.0.0.1:8080")`, and a program that
calls a server (any server, in either era) is:

```suraes
import pkg.mcp

fun main() -> Result[(), Error] {
    let client = mcp.connectStdio("./weather", [])?            // or mcp.connectHttp("http://127.0.0.1:8080/mcp")?
    for t in client.listTools()? {
        print(t.name, t.description)
    }
    let r = client.callTool("weather", "{{\"city\": \"Paris\"}}")?
    print(r.text())                                             // sunny, 21 °C
    client.close()
    ok(())
}
```

`client.asTools()` gives a server's tools as `std.ai` tools, for a `Chat` (or any code that
runs them): `Chat(model=model, tools=client.asTools()?)`.

## What it does

| | |
|---|---|
| **Eras** | The modern revision, 2026-07-28 (no handshake; `_meta` on every request; `server/discover`; `resultType`; `ttlMs` and `cacheScope`; `subscriptions/listen`; multi round-trip requests) and the legacy ones, 2025-11-25, 2025-06-18, 2025-03-26 and 2024-11-05 (`initialize`, `ping`, `logging/setLevel`, `Mcp-Session-Id`, requests from the server). A server serves each request by what it carries; a client sends `server/discover` first and falls back to `initialize` on any answer that is not a modern error. `era="modern"` or `"legacy"` pins one. |
| **Server transports** | stdio (requests served concurrently by a pool of tasks; the output carries only MCP messages), and Streamable HTTP on `std.net`: a task for each connection, keep-alive, JSON or server-sent events for each response, `Origin` checked, the `MCP-Protocol-Version`, `Mcp-Method` and `Mcp-Name` headers checked against the body (400 with `-32020`), unknown versions refused with `-32022` and the versions served, notifications answered with 202. In memory (`server.connection()`) for tests and other transports. |
| **Tools** | From `@tool` functions (`server.tools([…])`), from a handler over a `@derive(Json)` struct (`server.tool`: the struct's JSON Schema is the input schema, the `///` comments of its fields the descriptions), with an output schema and `structuredContent` (`server.toolAs`), or with the request's `Context` (`server.toolWith`). A tool that fails is an `isError` result the model can read, as the specification asks; an unknown tool or a bad cursor is a protocol error. |
| **Resources and prompts** | Resources, resource templates (`{name}` and `{+path}`), `resources/read`, prompts with arguments, pagination with cursors (`pageSize`), cache hints (`ttlMs`, `cacheScope`). |
| **Progress, logs, cancellation** | `ctx.progress(…)`, `ctx.log(…)` (when the client asked), `ctx.cancelled()` and `ctx.sleep(…)`. A request cancelled by `notifications/cancelled` (stdio), or whose stream the client closed (HTTP), stops being served and gets no answer. |
| **Asking the client** | `ctx.elicit(…)`, `ctx.sample(…)`, `ctx.roots(…)`: in the modern era they end the round with an `input_required` result whose `requestState` is sealed with HMAC-SHA-256, bound to the method and parameters of the request, and valid for `stateTtl` seconds; the client retries with the answers. In a legacy session they are real requests to the client, on the response stream of the request. The same handler code does both. |
| **Change notifications** | `hub.toolsChanged()`, `hub.promptsChanged()`, `hub.resourcesChanged()`, `hub.resourceUpdated(uri)`, to clients on `subscriptions/listen` (modern) and to legacy sessions (stdio, and the GET stream of an HTTP session). |
| **Client** | stdio (a program started on a socket pair, stopped by closing its input, then SIGTERM, then SIGKILL), HTTP and HTTPS (`std.tls`) with keep-alive; `listTools`, `callTool`, `listResources`, `readResource`, `listResourceTemplates`, `listPrompts`, `getPrompt`, with all the pages of a list and its `ttlMs` kept; concurrent calls from several tasks; a timeout on every call (a call that times out is cancelled on the server); `onProgress`; `Handlers` for sampling, elicitation, roots, log messages and notifications. |
| **Written in** | Suraes, on `std` only: no C library, no OpenSSL. |

## Guides

**Typed tools.** The arguments are a struct; the schema and the decoding come from it.

```suraes
@derive(Json)
struct SearchArgs {
    /// The text to look for.
    query: String
    /// The most results to return.
    limit: Int = 10
}

server.tool("search", "Searches the notes.", readOnly=true) { a: SearchArgs ->
    ok(notes.search(a.query, a.limit).join("\n"))
}
```

**Progress, cancellation and asking.** `toolWith` gives the handler its `Context`. This one
works in steps, stops when the client goes away, and asks for confirmation first, in
whichever era the client speaks:

```suraes
server.toolWith("deploy", "Deploys after a confirmation.") { a: DeployArgs, ctx: mcp.Context ->
    let schema = json.decode[json.Value]("{{\"type\":\"object\",\"properties\":{{\"yes\":{{\"type\":\"boolean\"}}}}}}")?
    let answer = ctx.elicit("confirm", "Deploy to {a.env}?", schema)?      // `?` passes "input required" on
    if answer.action != "accept" {
        return ok(mcp.ToolResult.ofText("not deployed"))
    }
    for step in 1..=5 {
        if !ctx.sleep(0.5) {                                              // false: the client cancelled
            return ok(mcp.ToolResult.ofText("stopped at step {step}"))
        }
        ctx.progress(Double(step), total=some(5.0))
    }
    ok(mcp.ToolResult.ofText("deployed"))
}
```

**A client that answers the server.** Give `Handlers` to `connectStdio` or `connectHttp`:
`mcp.Handlers(elicitation={ params -> ok(answer) }, sampling={ params -> ok(completion) }, roots={ ["file:///work"] })`.
Each declares the capability to the server.

**Several instances behind one address.** `requestState` is sealed with a key made when
the server starts; give every instance the same `stateKey` so any of them can take the
retry of a request another one began.

**Change notifications.** Keep the hub: `let hub = server.hub`, then `hub.toolsChanged()`
from any task when the list changes.

## Limits

- **No HTTPS server**: `std.tls` is a client. Put a proxy that does TLS (and authentication:
  the authorization framework of MCP is not implemented) in front of `serveHttp`; it listens
  on `127.0.0.1` by default, and refuses an `Origin` that is not this machine's unless it is
  in `allowedOrigins`.
- **The old HTTP+SSE transport** of 2024-11-05 is not spoken (Streamable HTTP of 2025-03-26
  and later is, with sessions for the legacy era).
- **A legacy HTTP client receives requests of the server only on the response stream of the
  request they belong to**: the client does not open the standalone GET stream, so a legacy
  server's unprompted notifications are not seen. (A legacy session of our server offers that
  stream, and the modern era has `subscriptions/listen`.)
- **No resumable streams** (`Last-Event-ID`), as the modern revision has none.
- **A request is cancelled where the handler looks**: `ctx.cancelled()`, `ctx.sleep(…)`, or
  a progress report. A handler that computes without looking is not interrupted.
- **Tasks and memory**: a finished task keeps its stack until its `scope` ends (Suraes
  0.4), so the server serves stdio requests and HTTP connections with pools of tasks that
  live as long as it does; a request that finds the pool busy (128 requests in flight on
  stdio, 256 connections on HTTP) gets a task of its own, and those are what grow memory under a
  burst of that size.
- **Not tested on Linux**: the package is written for macOS and Linux (a program is
  started with `posix_spawnp`, and on Linux the environment is read from `/proc/self/environ`),
  but this release was tested, and measured, on macOS (Apple silicon).
- Not implemented: `completion/complete` (answers with no completions), tasks, extensions
  (`x-mcp-header` is not mirrored into headers by the client), `roots/list_changed`.

## Tests

`suraes test` runs the unit tests (the protocol with no process or socket), our client
against our server over stdio and HTTP, in both eras, and the fixture server as a real
process. `sh tests/interop/setup.sh` installs the official SDKs (node and python3 needed);
then `MCP_INTEROP=1 suraes test tests/interop_test.sur` runs our server against the
TypeScript SDK 2.6.0 and 1.32.3 and the Python SDK 2.3.0 as clients, and our client against them
as servers, in both eras, over stdio and HTTP.

## Trademarks

This is an independent client for [Model Context Protocol](https://modelcontextprotocol.io/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the Model Context Protocol project. Model Context Protocol® is a registered trademark of LF Projects, LLC.

## License

Apache 2.0 (`../LICENSE`).

<sub>The Model Context Protocol is a specification of Anthropic and its contributors. This
package is not made, endorsed or supported by them.</sub>
