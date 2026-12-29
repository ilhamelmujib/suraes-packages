# openai

<p>
  <a href="CHANGELOG.md"><img alt="version 0.2.4" src="https://img.shields.io/badge/openai-v0.2.4-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="TLS" src="https://img.shields.io/badge/TLS-1.3%20%C2%B7%201.2-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for OpenAI-compatible APIs**: OpenAI, and the servers that speak its protocol
(vLLM, llama.cpp, Ollama, LM Studio, Groq, OpenRouter, Together, Azure OpenAI, and
`suraes serve`). Pure Suraes over `std.net` and `std.tls`: no libcurl, no OpenSSL, no SDK.
Chat completions with streaming, tool calls and structured output, a tool-calling loop,
embeddings, models, moderations, legacy completions and the Responses API basics, retries that
follow `Retry-After`, and a pool of keep-alive connections that tasks share. It pairs with the
[`mcp`](../mcp/) package: tools of a server become tools of a model.

## Benchmarks

The same workloads in Suraes and in the official SDKs for Go, Python and Node and in
async-openai (Rust), against one mock OpenAI server on the same machine (Apple M5, macOS,
loopback, best of the runs, each client in a process of its own). The mock answers from
memory, so what is measured is the client. [bench/](bench/) has the programs and how to run
them; [bench/RESULTS.md](bench/RESULTS.md) has every table, with CPU time per request.

| Workload | Suraes | openai-go | async-openai (Rust) | openai-python (sync) | openai-node |
|---|---:|---:|---:|---:|---:|
| chat request, 1 at a time (requests/s) | 30,092 | 18,458 | **31,246** | 2,410 | 8,146 |
| chat request, 64 at a time (requests/s) | 132,166 | 48,839 | **149,762** | 2,271 | 14,000 |
| stream of 100,000 events (tokens/s) | **796,465** | 285,879 | 663,266 | 34,686 | 395,613 |
| time to first token (µs, lower is better) | **38** | 61 | 53 | 556 | 231 |
| p99 of a chat request, 1 at a time (µs, lower is better) | **43** | 139 | 46 | 464 | 562 |
| embeddings 2048×1536 as floats (ms per answer, lower is better) | 93.3 | 454 | **53.0** | 2,576 | 81.3 |
| embeddings 2048×1536 as base64 (ms per answer, lower is better) | 18.7 | 26.7 | **10.4** | 71.8 | 28.5 |
| peak memory, 64 chats at a time (MB) | **7** | 34 | 13 | 76 | 325 |

Where it is behind: async-openai answers chat requests 4% to 13% faster and decodes
embeddings faster (and openai-node decodes the float embeddings faster too). Suraes is ahead
on streams, on the time to the first token, on the p99 of single requests and on memory.

## Install

```sh
suraes add openai                  # or openai@0.2.4
```

openai 0.2 needs Suraes 0.4. With Suraes 0.3, use openai 0.1.0:
`suraes add openai --git https://github.com/ilhamelmujib/suraes-packages.git --tag openai-v0.1.0 --dir openai`.

## Quick start

```suraes
import pkg.openai
import pkg.openai.types.{ChatRequest}

fun main() -> Result[(), Error] {
    // OPENAI_API_KEY, and OPENAI_BASE_URL for a server that is not OpenAI's
    let c = openai.fromEnv()?
    let answer = c.chat(ChatRequest(model="gpt-4o-mini", messages=[openai.system("Be brief."), openai.user("Why is the sky blue?")]))?
    print(answer.text())
    print("{answer.usage?.total_tokens ?? 0} tokens, request {answer.requestId}")
    ok(())
}
```

Streaming, with the pieces put back together at the end:

```suraes
import std.io

let s = c.chatStream(ChatRequest(model="gpt-4o-mini", messages=[openai.user("Write a haiku.")]))?
loop {
    let chunk = s.next()?
    if chunk == nil { break }
    for choice in (chunk?.choices ?? []) {
        io.write(choice.delta.content ?? "")
    }
}
print(s.completion().usage?.total_tokens ?? 0)
```

[examples/](examples/) has a chat, a stream, a tool-calling loop, embeddings, structured output,
and one that runs against the package's own mock server without a network.

## Servers

One client reaches every server that speaks the protocol:

| Server | `baseUrl` |
|---|---|
| OpenAI | `https://api.openai.com/v1` (the default) |
| `suraes serve` | `http://127.0.0.1:8080/v1` |
| llama.cpp `llama-server` | `http://127.0.0.1:8080/v1` |
| Ollama | `http://127.0.0.1:11434/v1` |
| vLLM | `http://127.0.0.1:8000/v1` |
| LM Studio | `http://127.0.0.1:1234/v1` |
| Groq, OpenRouter, Together | `https://api.groq.com/openai/v1`, `https://openrouter.ai/api/v1`, `https://api.together.xyz/v1` |
| Azure OpenAI | `https://<resource>.openai.azure.com/openai/deployments/<deployment>` with `azureStyle=true` and `query=["api-version": "…"]` |

```suraes
let local = openai.connect(baseUrl="http://127.0.0.1:11434/v1")?           // no key
let groq = openai.connect(baseUrl="https://api.groq.com/openai/v1", apiKey=key)?
let azure = newClient(Config(baseUrl=url, apiKey=key, azureStyle=true, query=["api-version": "2024-10-21"]))?
```

Fields that only some servers know (`top_k`, `min_p`, `chat_template_kwargs`, …) go in
`ChatRequest.extra` as JSON text: `extra=["top_k": "40"]`. Servers that only have the old
`/completions` (some llama.cpp builds) use `c.complete(CompletionRequest(…))`.

## What it does

| | |
|---|---|
| Connect | `openai.connect(baseUrl=, apiKey=, organization=, project=, timeout=, maxRetries=)`; `openai.fromEnv()`; `client.newClient(Config(…))` with `headers`, `query`, `azureStyle`, `connectTimeout`, `readTimeout`, `totalTimeout`, `retryInitialDelay`, `retryMaxDelay`, `caFile`, `insecure`, `maxIdleConnections`, `userAgent`; `c.close()` |
| Chat | `c.chat(ChatRequest)` → `ChatCompletion` (`text()`, `toolCalls()`, `finishReason()`, `usage`, `choices`, `requestId`, `rateLimit`); `c.ask(model, prompt, system=)` |
| Messages | `openai.system` `developer` `user` `assistant` `toolResult` `userParts([textPart, imageUrl, imageBytes])`; `Message(role=, content=, parts=, name=, toolCalls=, toolCallId=)` |
| Streaming | `c.chatStream(req)` → `ChatStream`: `next()` `collect()` `completion()` `cancel()` `canceller()` `completed()` `requestId()` `rateLimit()` `close()`; `c.completeStream` |
| Structured output | `c.chatJson[T](req, name=, strict=)` → `Parsed[T]` (`value`, `completion`); `ResponseFormat.jsonObject` / `.jsonSchema(name, schema, strict)`; `json.schema[T]()` |
| Tools | `Tool(name=, description=, parameters=)` in `req.tools`, `ToolChoice`, `parallelToolCalls`; `ToolSet` (`add`, `addTyped[A]`) and `c.chatWithTools(req, tools, maxSteps=)` → `ToolRun` |
| Embeddings | `c.embed(EmbeddingRequest(model=, input=[…], dimensions=, encodingFormat="float"/"base64"))` → vectors as `[Float]` |
| Models, moderations | `c.models()` `c.model(id)` `c.moderate([…], model=)` |
| Legacy completions | `c.complete(CompletionRequest)` `c.completeStream(…)` |
| Responses API | `c.respond(ResponsesRequest(model=, input=, instructions=, tools=, previousResponseId=))` → `ModelResponse` (`text`, `calls`, `inputTokens`, `outputTokens`, `raw`) |
| Any other endpoint | `c.post(path, jsonText)` `c.get(path)`: with the key, the headers and the retries |
| Errors | `OpenAIError`: `.network` `.timeout` `.api(ApiError)` `.invalid` `.decode` `.cancelled` `.toolLoop`; `e.status()` `e.apiError()` `e.isRateLimit()` |
| Tests | `pkg.openai.mockserver.withMock(key, { m -> … })`: an OpenAI-shaped server on the loopback |

The types are in modules: `import pkg.openai.types.{ChatRequest, Message, Tool, …}`,
`import pkg.openai.client.{Client, Config, newClient}`, `import pkg.openai.errors.{OpenAIError}`,
`import pkg.openai.tools.{ToolSet}`. What comes back has the API's own field names
(`finish_reason`, `prompt_tokens`, `tool_calls`), so a struct is filled straight from the JSON and
unknown fields are ignored; what you build and call is lowerCamelCase.

## Guides

### Retries, timeouts, rate limits

A request is tried again, up to `maxRetries` (2) times, after a connection error, a timeout,
or a 408, 409, 429 or 5xx answer. The wait is what the server asks for (`retry-after-ms`,
`Retry-After`, or the reset time of the limit that ran out in `x-ratelimit-reset-requests` /
`-tokens`, when it is at most a minute), or else 0.5 s, 1 s, 2 s… up to 8 s, each reduced by a random up to
25%. Other errors (400, 401, 403, 404, 422) come back at once, as `OpenAIError.api` with the
status, `kind` (`invalid_request_error`), `code` (`model_not_found`), `param`, message,
`requestId` and `rateLimit`. Every answer carries `requestId` and `rateLimit`
(`remainingRequests`, `remainingTokens`, `resetRequests`, …; `nil` fields when the server says nothing).

Three timeouts: `connectTimeout` (10 s), `readTimeout` (600 s: the longest quiet time of an
answer, so a stream that stalls ends) and `totalTimeout` (0: none; when set it covers the retries
too). A kept connection that the server closed while idle is replaced without an error and
without counting as a retry.

### Streaming

`chatStream` returns after the head of the answer; `next()` gives one decoded chunk at a time
(comments and keep-alive lines of the server are skipped) and `nil` at `data: [DONE]` or at the
end of the body. The stream keeps the pieces put together: `s.completion()` is the completion
as far as it came (text, tool calls with their argument fragments joined, finish reason,
usage), `s.collect()` reads the rest and gives it. `stream_options.include_usage` is on
(`includeUsage=false` turns it off for servers that refuse it).

To stop: `s.cancel()` (from the reading task) closes the connection; from another task
use the handle, which can be shared: `let stop = s.canceller()` … `stop.cancel()`. The task
that waits in `next()` gets `OpenAIError.cancelled`. A stream is for one task; a client is for all.

### Tools

```suraes
@derive(Json)
struct WeatherArgs {
    /// The city.
    city: String
}

let tools = ToolSet()
tools.addTyped[WeatherArgs]("get_weather", "The weather of a city", { a -> ok("{a.city}: 21 degrees") })
let run = c.chatWithTools(ChatRequest(model=m, messages=[openai.user("Warm in Lisbon?")]), tools, maxSteps=5)?
print(run.completion.text())      // run.messages is the whole conversation, run.usage the tokens of all steps
```

The schema of `WeatherArgs` (with the `///` comments as descriptions) is the tool's
`parameters`. A tool returns `ok(text)` or `err(reason)`; the model is told either way, and
so it is when it calls a tool that does not exist or arguments that do not fit. The loop asks at
most `maxSteps` times (10) and then gives `OpenAIError.toolLoop`. `ToolSet.add(name, description,
schemaJson, { argsJson -> … })` takes the arguments as the JSON text the model wrote. To run the loop yourself,
`ChatCompletion.toolCalls()`, `types.assistantOf(message)` and `openai.toolResult(id, text)` are its parts.

### Structured output

`c.chatJson[T](req)` asks for `response_format: json_schema` with the schema of `T` (a
`@derive(Json)` struct, enum or list: `json.schema[T]()`), and decodes the text of the answer
into a `T`; an answer that does not fit is `OpenAIError.decode`. `strict=true` asks OpenAI to
follow the schema exactly; it then wants every field required, so a type for it has no defaults and no optionals.
For servers that only know `json_object` use `ResponseFormat.jsonObject` and `json.decode` yourself.

### Embeddings

```suraes
let r = c.embed(EmbeddingRequest(model="text-embedding-3-small", input=texts, dimensions=some(256), encodingFormat="base64"))?
for e in r.data { print("{e.index}: {e.embedding.count}") }
```

`encodingFormat="base64"` sends a third fewer bytes and is decoded straight into the vectors; both
forms give `[Float]`, and a server that answers in the form you did not ask for is understood.

### Many tasks, one client

```suraes
scope {
    for q in questions {
        spawn {
            let _ = c.chat(ChatRequest(model=m, messages=[openai.user(q)]))
        }
    }
}
```

Each request takes an idle connection of the pool (or opens one) and gives it back when its
answer was read. `maxIdleConnections` (64) is how many are kept; idle ones are dropped after 30 s.

### TLS

`https://` uses `std.tls` (TLS 1.3 and 1.2) and checks the certificate against the system's
roots; `caFile` names a PEM file to trust instead (a company proxy, a private CA), and
`insecure=true` skips the check for a test server of your own.

### Testing your program

```suraes
import pkg.openai.mockserver.{withMock}

withMock("", { m ->
    let c = newClient(Config(baseUrl=m.base()))?
    // a chat answers "echo: …", a message with "weather" and tools calls the first tool,
    // m.fail("/v1/chat", 429, times=2, retryAfter="1") scripts failures, m.requests() shows what was sent
    ok(())
})
```

## Not supported

Audio, images, files, fine-tuning, batches, the Assistants API and its threads, the realtime API,
streaming of the Responses API, and anything that is a multipart upload. Redirects are not followed.
`logprobs` come back as `json.Value`. HTTP/2 is not used (an HTTP/1.1 connection per request in flight).
`Float` vectors: Suraes 0.3's `Float` is stored as a double, so a vector from base64 holds the exact 32-bit values.

## Tests

```sh
suraes test                      # unit tests, and the client against a mock server in the package: no network
OPENAI_BASE_URL=http://127.0.0.1:8080/v1 OPENAI_MODEL=my-model suraes test tests/live_test.sur   # and a real server
```

The unit tests check the request JSON byte for byte, the SSE parser (every split of a stream,
`[DONE]`, comments, several data lines, CR and CRLF), the assembly of tool-call fragments, the retry
policy, and the fast readers against `json.decode`. The mock-server tests cover chat,
streams (and cancelling them), retries with `Retry-After`, timeouts, kept connections, tasks sharing a client,
the tool loop, structured output, embeddings, models, moderations, legacy completions and the Responses API.
The live tests do nothing unless `OPENAI_BASE_URL` is set, and they never call api.openai.com
unless `OPENAI_LIVE=1` says that money may be spent.

## Trademarks

This is an independent client for [the OpenAI API](https://openai.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by OpenAI. OpenAI and GPT are trademarks of OpenAI.
