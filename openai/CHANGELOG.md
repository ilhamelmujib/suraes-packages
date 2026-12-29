# Changelog

## Unreleased

- Embeddings as JSON numbers are read about 20% faster: the digits of a number are found and added up a word at a time, with no branch on the number of digits.

## 0.2.4

- Embeddings in the base64 form are right with Suraes builds that keep a `[Float]` in 4 bytes per number. With such a
  build, 0.2.3 and older write past the end of the list: update.

## 0.2.3

- Runs on Suraes 0.7 too.
- Embeddings answers are read faster (numbers as text about 30%): fewer checks for each digit,
  and a 32-bit float of the base64 form becomes a number in line.
- Embeddings in the base64 form are read through `std.base64` and, on arm64 with Suraes
  0.7, a NEON kernel of the compiler for the floats: an answer of 2,048 embeddings in about
  60% of the time, ahead of async-openai (Rust) on the same machine.

## 0.2.2

- Works with Suraes 0.6 too (`suraes = ">=0.4, <0.7"`). No change in the code.

## 0.2.1

- Works with Suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.2.0

Needs Suraes 0.4.

- `b64.sur` encoders and decoders now run on `std.base64` (strict decoder first, with the old lenient forms kept as a fallback); the embedding float helpers stay. Needs Suraes 0.4. No behaviour difference for valid input.

## 0.1.0

First release.

- **Client**: `openai.connect(baseUrl, apiKey, organization, project, …)`,
  `openai.fromEnv()` (`OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_ORG_ID`,
  `OPENAI_PROJECT_ID`) and `client.newClient(Config(…))` for OpenAI and every server that
  speaks its API: vLLM, llama.cpp's server, Ollama, LM Studio, Groq, OpenRouter, Together,
  Azure OpenAI (`api-key` header and query parameters) and `suraes serve`. Extra headers,
  timeouts for the connect, for each read and for the whole request, TLS with the system's
  roots or your own (`caFile`), keep-alive connections in a pool that tasks share.
- **Retries**: connection errors, timeouts, 408, 409, 429 and 5xx are tried again
  (twice by default) with exponential backoff and jitter; `Retry-After`,
  `retry-after-ms` and the reset time of a limit that ran out (`x-ratelimit-reset-*`) say
  how long to wait; a kept connection that the server closed is replaced without an error.
- **Chat completions**: every request field of the API (`temperature`, `top_p`, `n`,
  `stop`, `max_tokens`, `max_completion_tokens`, `seed`, `logprobs`, penalties,
  `reasoning_effort`, …, and `extra` for the fields of other servers); `system`,
  `developer`, `user`, `assistant` and `tool` messages, text and image parts (URL or bytes);
  `response_format` (`json_object`, `json_schema`) and `chatJson[T]`, which makes the
  schema from a `@derive(Json)` struct and decodes the answer into it; tools, `tool_choice`
  and parallel tool calls; usage, finish reasons, request ids and rate limit headers.
- **Streaming**: server-sent events parsed as they arrive (any split of the bytes, comments,
  keep-alives, several `data:` lines, `[DONE]`, a stream that just ends), chunks and an
  accumulator that puts the text and the tool calls (their arguments arrive in
  fragments) together, `stream_options.include_usage`, cancelling from the reading task
  or from another one.
- **Tool loop**: `ToolSet` (Suraes functions with a name, a description and a JSON Schema,
  made from a struct with `addTyped`) and `chatWithTools`, which asks, runs the calls,
  sends the results and asks again, up to `maxSteps`.
- **Embeddings** (floats or base64, batches, `dimensions`), **models** (list, retrieve),
  **moderations**, legacy **completions** (also streamed; llama.cpp's server) and the
  basics of the **Responses API** (text and function calls in, text and calls out).
- **Errors**: `OpenAIError` (`network`, `timeout`, `api`, `invalid`, `decode`, `cancelled`,
  `toolLoop`); an API error has the status, `type`, `code`, `param`, message, request id and
  the rate limit headers.
- **A mock server** in the package (`pkg.openai.mockserver`) for the tests of programs that
  use it.
- Answers are read by readers that know the shapes of chat completions, chunks and
  embeddings and fall back to `json.decode` for anything else.
- No C library, no libcurl, no OpenSSL.

Not in 0.1: audio, images, files, fine-tuning, batches, the Assistants API, streaming of
the Responses API, multipart uploads, redirects.
