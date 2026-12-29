# anthropic

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.1" src="https://img.shields.io/badge/anthropic-v0.1.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="TLS" src="https://img.shields.io/badge/TLS-1.3%20%C2%B7%201.2-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for the Claude API.** It covers Messages with streaming, tools, structured output,
adaptive thinking, prompt caching, citations and server-side fallbacks. It also has a
tool-calling loop, token counting, models and message batches. Retries follow
`x-should-retry` and `retry-after`, and tasks share a pool of keep-alive connections. It is
pure Suraes over `std.net` and `std.tls`: no libcurl, no OpenSSL, no SDK. It pairs with the
[`mcp`](../mcp/) package, whose tools can become tools of a model.

## Benchmarks

The same workloads in Suraes and in Anthropic's official SDKs for Go, Rust, Python and
TypeScript (Node), against one mock Claude API server on the same machine (Apple M5, macOS,
loopback, best of the runs, each client in a process of its own). The mock answers from
memory, so what is measured is the client. [bench/](bench/) has the programs and how to run
them; [bench/RESULTS.md](bench/RESULTS.md) has every table, with CPU time per request.

| Workload | Suraes | Go | Rust | Python (sync) | TypeScript |
|---|---:|---:|---:|---:|---:|
| message request, 1 at a time (requests/s) | **32,751** | 18,429 | 27,358 | 2,937 | 7,231 |
| message request, 64 at a time (requests/s) | 122,050 | 42,989 | **122,504** | 2,788 | 12,490 |
| p99 of a message request, 1 at a time (µs, lower is better) | **42** | 144 | 58 | 373 | 641 |
| time to first text delta (µs, lower is better) | **35** | 74 | 52 | 326 | 206 |
| stream of 100,000 text deltas (events/s) | 992,162 | 318,851 | **2,698,109** | 147,800 | 1,148,053 |
| streamed tool call, 100,000 input fragments (events/s) | 969,012 | 680,772 | **2,418,779** | 52,087 | 658,575 |
| batch results, 50,000 lines (lines/s) | 443,105 | 130,044 | **1,176,415** | 64,218 | 476,804 |
| start to the first message (ms, lower is better) | **3.1** | 5.4 | 6.0 | 582 | 83.5 |
| peak memory, 64 requests at a time (MB) | **6** | 27 | 16 | 113 | 336 |

Where it is behind: the Rust SDK parses streams 2.7× faster, joins streamed tool input 2.5×
faster and reads batch results 2.7× faster, with less CPU per event. The TypeScript SDK is
also 16% faster on the text stream and 8% faster on batch results. With 64 requests at a
time the Rust SDK is level (0.4% more requests/s) and has a lower p99 (1.46 ms against 1.70).
Suraes is ahead on single requests, their p99, the time to the first token, start-up and
memory, and ahead of the Go and Python SDKs everywhere.

## Install

```sh
suraes add anthropic               # or anthropic@0.1.1
```

anthropic 0.1 needs Suraes 0.6.

To get credentials, sign in with `ant auth login` (the `ant` CLI), or create an API key in the
Claude Console and set `ANTHROPIC_API_KEY`. This version does not read the profiles that
`ant auth login` stores. Pass the profile's token instead:
`ANTHROPIC_AUTH_TOKEN=$(ant auth print-credentials --access-token)`.

## Quick start

```suraes
import pkg.anthropic
import pkg.anthropic.types.{Request}

fun main() -> Result[(), Error] {
    let c = anthropic.fromEnv()?          // ANTHROPIC_API_KEY or ANTHROPIC_AUTH_TOKEN
    let m = c.message(Request(model="claude-opus-5-5", messages=[anthropic.user("Why is the sky blue?")], maxTokens=16000, fallbacks="default"))?
    if m.refused() {
        print("declined: {m.stopDetails?.category ?? ""}")
        return ok(())
    }
    print(m.text())
    print("{m.usage.inputTokens} in, {m.usage.outputTokens} out, request {m.requestId}")
    ok(())
}
```

`fallbacks="default"` turns on server-side fallbacks, and the client adds their beta header.
If the model declines for a safety reason, the API runs the request again on a model it picks,
in the same call. Leave it out to get the refusal itself (`stopReason == "refusal"`).

Streaming, with the final message built at the end:

```suraes
import std.io

let s = c.stream(Request(model="claude-opus-5-5", messages=[anthropic.user("Write a haiku.")], maxTokens=16000))?
while let some(t) = s.nextText()? {
    io.write(t)
    io.flush()
}
print("\n{s.message().usage.outputTokens} output tokens")
```

[examples/](examples/) has a message, a stream with summarized thinking, a tool loop, structured
output, prompt caching, a batch, and one that runs against the package's own mock server
without a network.

## What it does

| | |
|---|---|
| Connect | `anthropic.connect(apiKey, baseUrl=, timeout=, maxRetries=)`; `anthropic.fromEnv()`; `client.newClient(Config(…))` with `authToken`, `version`, `betas`, `headers`, `connectTimeout`, `readTimeout`, `totalTimeout`, `retryInitialDelay`, `retryMaxDelay`, `caFile`, `insecure`, `maxIdleConnections`, `userAgent`; `c.close()` |
| Messages | `c.message(Request)` → `Message` (`text()`, `thinkingText()`, `toolUses()`, `refused()`, `stopReason`, `stopDetails`, `usage`, `content`, `requestId`, `rateLimit`); `c.ask(model, prompt, system=)` |
| Request | `model`, `messages`, `maxTokens`, `system` / `systemBlocks`, `tools`, `toolChoice`, `disableParallelToolUse`, `thinking` (`Thinking.adaptive("summarized")`, `.betweenTools`, `.disabled`, `.budget(n)` for older models), `effort`, `outputSchema`, `stopSequences`, `userId`, `cache`, `serviceTier`, `speed`, `inferenceGeo`, `fallbacks`, `betas`, `extra` |
| Content | `anthropic.user` `assistant` `userBlocks([…])` `types.assistantOf(message)`; blocks `text(s, cache=)` `imageBytes` `imageUrl` `imageFile` `pdfBytes` `pdfUrl` `textDocument` `fileDocument` (with `citations`) `toolResult` `toolResultBlocks` |
| Streaming | `c.stream(req)` → `MessageStream`: `next()` (a `StreamEvent`: `kind`, `index`, `deltaKind`, `delta`, `block`, `message`, `usage`) `nextText()` `collect()` `message()` `completed()` `cancel()` `canceller()` `close()`; `Accumulator` |
| Structured output | `c.messageJson[T](req)` → `Parsed[T]` (`value`, `message`); `Request.outputSchema` for a schema of your own |
| Tools | `Tool(name=, description=, inputSchema=, strict=, eagerInputStreaming=)`, `types.webSearch()`, `types.serverTool(json)`; `ToolSet` (`add`, `addTyped[A]`) and `c.runTools(req, tools, maxSteps=)` → `ToolRun` |
| Tokens, models | `c.countTokens(req)`; `c.models(limit=, afterId=)` `c.allModels()` `c.model(id)` → `ModelInfo` (`maxInputTokens`, `maxTokens`, `supports("thinking.types.adaptive")`) |
| Batches | `c.createBatch([BatchRequest(customId=, params=)])` `c.batch(id)` `c.batches()` `c.cancelBatch(id)` `c.deleteBatch(id)` `c.waitBatch(id, every=)` `c.batchResults(id)` → `BatchResults` (`next()`, `all()`) |
| Any other endpoint | `c.post(path, jsonText, betas=)` `c.get(path)`, which send the key, the headers and the retries |
| Errors | `AnthropicError`: `.network` `.timeout` `.api(ApiError)` `.invalid` `.decode` `.cancelled` `.toolLoop`; `e.status()` `e.kind()` `e.apiError()` `e.isRateLimit()` `e.isOverloaded()` |
| Tests | `pkg.anthropic.mockserver.withMock(key, { m -> … })`: a server shaped like the Claude API on the loopback |

The types live in modules: `import pkg.anthropic.types.{Request, Block, Tool, …}`,
`import pkg.anthropic.client.{Client, Config, newClient}`,
`import pkg.anthropic.errors.{AnthropicError}`, `import pkg.anthropic.tools.{ToolSet}`.

## Guides

### Retries, timeouts, rate limits

A failed request is tried again up to `maxRetries` (2) times. That covers a connection
error, a timeout, a 408, 409 or 429, any 5xx (529 `overloaded_error` included), and any
answer with `x-should-retry: true`. An answer with `x-should-retry: false` is never tried
again. The wait is what the server asks for in `retry-after-ms` or `retry-after`, when that
is at most a minute. Otherwise it is 0.5 s, 1 s, 2 s and so on up to 8 s, each cut by a random
amount of up to 25%.

Other errors (400, 401, 402, 403, 404, 413) come back at once as `AnthropicError.api`. They
carry the status, `kind` (`invalid_request_error`), `code` (the `error_code` of the details),
the message, `requestId` and `rateLimit`. Every message carries `requestId` and `rateLimit`:
the `anthropic-ratelimit-*` limits, remaining amounts and reset times, with `nil` when the
server says nothing.

There are three timeouts. `connectTimeout` defaults to 10 s. `readTimeout` defaults to 600 s:
it is the longest quiet time of an answer, and a stream sends `ping` events while it is busy.
`totalTimeout` defaults to 0 (none); when set, it covers the retries too.

### Streaming

`c.stream` returns once the answer's head has arrived. `next()` gives one decoded event at a
time, skips `ping` events, and gives `nil` after `message_stop`. An `error` event in the
stream becomes `AnthropicError.api` with status 200, and it is not tried again (the stream
has already begun). Each event also goes into an accumulator. `s.message()` is the message
as far as it has come: text, thinking and its signature, tool inputs with their fragments
joined, citations, stop reason and usage. `s.collect()` reads the rest and gives the
message, or an error if the stream ended without `message_stop`.

To stop, call `s.cancel()` from the reading task. From another task, use a handle, which can
be shared: `let stop = s.canceller()`, then later `stop.cancel()`.

### Tools

```suraes
@derive(Json)
struct WeatherQuery {
    /// The city, such as "Paris".
    city: String
}

let tools = ToolSet()
tools.addTyped[WeatherQuery]("get_weather", "The current weather in a city.", { q -> ok("{q.city}: 21 C, sunny") })
let run = c.runTools(Request(model="claude-opus-5-5", messages=[anthropic.user("Umbrella in Paris?")], maxTokens=16000), tools, maxSteps=5)?
print(run.message.text())         // run.messages is the conversation; run.usage counts every step
```

The schema of `WeatherQuery`, with its `///` comments as descriptions, becomes the tool's
`input_schema`. A tool returns `ok(text)` or `err(reason)`, and the model sees either one.
It also sees an error result when it calls a tool that does not exist or gives input that
does not fit. The loop runs every call of a turn and sends all the results back in one
message. It sends the conversation again after `pause_turn` (a server tool that paused) and
gives `AnthropicError.toolLoop` after `maxSteps` (10). Server tools such as
`types.webSearch()` run on the API's side, and their blocks are kept as they came.

### Structured output

`c.messageJson[T](req)` sends `output_config.format` with the schema of `T`, a
`@derive(Json)` type. Every object in that schema is closed with
`additionalProperties: false`, as the API requires. The text of the answer is decoded into a
`T`. An answer that does not fit, or a refusal, is `AnthropicError.decode`.

### Thinking, effort, caching

`thinking=some(Thinking.adaptive("summarized"))` returns a readable summary of the model's
reasoning. Without `"summarized"`, current models stream thinking blocks with empty text.
`effort` (`low` … `max`) goes into `output_config.effort`. To keep thinking blocks valid, pass
a message back unchanged with `types.assistantOf(m)`. Blocks of kinds this version does not
know are kept as raw JSON and sent back as they came.

`cache="5m"` or `"1h"` on a block, a tool or the whole request (`Request.cache`) marks a cache
breakpoint. `usage.cacheCreationInputTokens` and `usage.cacheReadInputTokens` show whether
it worked.

## Tests

`suraes test` runs the unit tests and the tests against the mock server: retries, errors,
streams cut at any byte, tools, batches and the wire format of every block. The tests in
`tests/live_test.sur` call the real API, and only when `ANTHROPIC_LIVE=1` and a key are set
(`ANTHROPIC_MODEL` defaults to `claude-haiku-5-5`).

## Trademarks

This is an independent client for [the Claude API](https://www.anthropic.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Anthropic. Claude and Anthropic are trademarks of Anthropic PBC.
