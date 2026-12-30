# Changelog

## Unreleased

- `ToolInfo.isReadOnly`: what a server says about a tool that changes nothing.
- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.

## 0.3.2

- Runs on Suraes 0.7 too.

## 0.3.1

- **Fixed: calls sent right after `initialize` on stdio.** `serveStdio` gave `initialize`
  to a worker like any request, so the calls read after it could reach other workers first
  and be refused as "not initialized". A client that does not wait for the answer can do
  that, and so can a server slow to start, which finds every line already in the pipe.
  `initialize` is now served in order, before anything read after it.

## 0.3.0

Needs Suraes 0.5.

- `Mcp-Session-Id` is now a UUID (`std.uuid.v4()`, `8-4-4-4-12`) instead of 32 hex digits,
  as the specification suggests. Clients treat it as opaque, so nothing else changes.

## 0.2.0

Needs Suraes 0.4.

- `b64.sur` now runs on `std.base64` (its encoders and the decoder's core); the lenient decoder is kept as a thin wrapper, so both alphabets and missing padding are still accepted. Needs Suraes 0.4. One difference: base64 whose last character carries nonzero spare bits is now rejected (it used to be taken).

## 0.1.0

The first release: a Model Context Protocol server and client, in pure Suraes.

- **Both eras, on both sides.** The modern revision of 2026-07-28 (no handshake: every
  request carries its protocol version, client info and capabilities in `_meta`;
  `server/discover`; `resultType`; cache hints `ttlMs` and `cacheScope`) and the legacy
  ones (2025-11-25, 2025-06-18, 2025-03-26, 2024-11-05, with `initialize`, `ping`,
  `logging/setLevel`, `Mcp-Session-Id`). A server answers each request by what it carries;
  a client sends `server/discover` first and falls back to `initialize` on anything that
  is not a modern error.
- **Server**: stdio and Streamable HTTP (own HTTP/1.1 server on `std.net`: a task for each
  connection, keep-alive, server-sent events); tools (from `std.ai` `@tool` functions, from
  typed handlers over `@derive(Json)` structs, with output schemas and `structuredContent`,
  failures as `isError`), resources, resource templates, prompts, pagination, cache hints,
  progress, log messages, cancellation (a request cancelled by `notifications/cancelled` or
  by closing its stream stops and gets no answer), `subscriptions/listen`, and server
  requests to the client (sampling, elicitation, roots) as multi round-trip requests with
  an HMAC-sealed `requestState` bound to the request and its lifetime, or as real requests
  in a legacy session.
- **Client**: a program over stdio (started on a socket pair, stopped by closing its
  input, then SIGTERM, then SIGKILL) and HTTP and HTTPS (`std.tls`); list and call tools,
  read resources, get prompts; concurrent calls; a timeout on every call; progress;
  handlers for sampling, elicitation and roots in both eras; `asTools()` gives a
  server's tools as `std.ai` tools for a `Chat`.
- **Tested against** the official TypeScript SDK 2.6.0 (modern and 2025 eras) and 1.32.3,
  the Python SDK `mcp` 2.3.0, and the MCP Inspector CLI, in both directions, over stdio
  and HTTP; and measured against those SDKs and the Go (1.9.1) and Rust (`rmcp` 3.16.0)
  ones: see [bench/RESULTS.md](bench/RESULTS.md).
