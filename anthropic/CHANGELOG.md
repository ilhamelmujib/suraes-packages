# Changelog

## Unreleased

- Batch results are read about 20% faster (a block, a message and a result are filled in place, not copied on the way out; common words such as `assistant` and `succeeded` are not made into strings again), and `Message.text()` gives a single text block as it is.
- Streams use less CPU and memory: the SSE parser no longer makes a list for each field name, and moves what is left of an event to the front of its buffer, so the buffer does not grow.

## 0.1.1

- Runs on Suraes 0.7 too.
- Streams are read about twice as fast (text deltas, the input of a streamed tool call) and
  batch results about 20% faster: an event's data is read in place without making its name
  and id into strings, and a line of batch results is read where it lies when it is whole.
  No change in the API.

## 0.1.0

First release. Needs Suraes 0.6.

- **Client**: `anthropic.connect(apiKey, …)`, `anthropic.fromEnv()` (`ANTHROPIC_API_KEY`,
  `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL`) and `client.newClient(Config(…))`: an API key
  (`x-api-key`) or an OAuth token (`Authorization: Bearer`), `anthropic-version: 2026-10-21`,
  beta features for the client and per request (`anthropic-beta`), extra headers, timeouts for
  the connect, for each read and for the whole request, TLS with the system's roots or your
  own, keep-alive connections in a pool that tasks share.
- **Retries**: connection errors, timeouts, 408, 409, 429, 5xx and 529 are tried again (twice by
  default) with exponential backoff and jitter; `x-should-retry`, `retry-after-ms` and
  `retry-after` are followed; a kept connection that the server closed is replaced without an
  error.
- **Messages**: text, images (bytes, URL, file id), PDFs and text documents (with citations),
  tool use and tool results, a system prompt as text or blocks, prompt caching
  (`cache_control` on blocks, tools, the system prompt and the whole request, 5 minutes or 1
  hour), adaptive thinking with summarized display, `effort`, stop sequences, `service_tier`,
  `speed`, `inference_geo`, server-side fallbacks (`fallbacks="default"` adds the beta
  header), and `extra` for fields this version does not name. Answers keep blocks of kinds it
  does not know as raw JSON, so they go back to the API unchanged.
- **Streaming**: every event of the Messages stream (`message_start`, the content block
  events, `message_delta`, `message_stop`, `ping`, `error`) and every delta (`text_delta`,
  `input_json_delta`, `thinking_delta`, `signature_delta`, `citations_delta`); an accumulator
  that builds the final message; cancelling from the reading task or from another one.
- **Structured output**: `messageJson[T]` sends `output_config.format` with the schema of a
  `@derive(Json)` type (closed with `additionalProperties: false`) and decodes the answer.
- **Tool loop**: `ToolSet` (`add`, `addTyped[A]`) and `runTools`, which runs every call of a
  turn, sends the results back, resends after `pause_turn`, and stops after `maxSteps`.
- **Token counting**, **models** (list, all pages, retrieve, `supports(capability)`) and
  **message batches** (create, retrieve, list, cancel, delete, results read line by line,
  `waitBatch`).
- **Errors**: `AnthropicError` (`network`, `timeout`, `api`, `invalid`, `decode`, `cancelled`,
  `toolLoop`); an API error has the status, `type`, `error_code`, message, request id and the
  rate limit headers.
- **A mock server** in the package (`pkg.anthropic.mockserver`) for the tests of programs that
  use it.
- No C library, no libcurl, no OpenSSL.

Not in 0.1: the Files API, Skills, Managed Agents, message threads, compaction, the beta
tool runner's per-turn hooks, Amazon Bedrock / Vertex AI / Foundry endpoints and their
authentication, and the credential profiles of `ant auth login`.
