# docs-qa

Question answering over your own documents (RAG, retrieval-augmented generation), streamed over SSE, with an eval set, and a fake model so it runs offline without an API key.

The service finds the passages of the documents that are relevant to a question, then a language model writes the answer from those passages only. The answer is streamed to the browser word by word. A question the documents cannot answer is refused, not guessed. The sample documents are the help center of an online store: shipping, returns, payments, and accounts.

Packages used: [`web`](../../web), [`llm`](../../llm), and [`postgres`](../../postgres) with pgvector.

- Needs **Suraes 0.4 or newer**.
- **Runs offline without an API key.** The default mode uses a fake model and an in-memory store.
- For learning and demos, **not** for production data: there is no authentication, and anyone can add documents.

## What it shows

- Hybrid search: pgvector nearest-neighbour (HNSW) plus keyword search (`tsvector`, GIN), merged with reciprocal rank fusion.
- Refusing instead of guessing: a similarity threshold stops the model from being called at all.
- Server-sent events with `web.events`: sources first, then the answer piece by piece.
- Two parts that can be exchanged (the model: fake or real; `PassageRepository`: memory or Postgres).
- An eval set that fails the build when retrieval gets worse.
- Migrations with `pgvector` types, embedded in the store.

## Quick start

```sh
suraes run          # fake model, in-memory store
```

Open http://127.0.0.1:8080 and ask *"How many days do I have to return?"*. Or with curl:

```sh
curl -X POST localhost:8080/api/ask -d '{"question": "Are 0% installments available?"}'
curl -N "localhost:8080/api/ask/stream?q=When%20does%20the%20refund%20arrive%3F"
curl -X POST localhost:8080/api/documents -d '{"name": "hours.md", "text": "# Opening hours\n\nEvery day 09.00–21.00."}'
```

With a real model and PostgreSQL:

```sh
docker compose -f ../compose.yaml up -d postgres    # image pgvector/pgvector:pg17
DOCSQA_LLM='openai:gpt-4o-mini?embed=text-embedding-3-small' OPENAI_API_KEY=sk-… \
DOCSQA_DATABASE_URL=postgres://postgres@127.0.0.1:5432/postgres \
suraes run
```

Any model of [`llm`](../../llm) works, such as `ollama:qwen3?embed=embeddinggemma`, or a server that speaks the OpenAI API: `openai:<model>?embed=<model>&at=http://127.0.0.1:8080/v1`. The embedding model must support `dimensions=256`. If it does not, change `DIM` and `vector(256)` in the migration.

## Project structure

```
docs-qa/
├── docs/                    # sample documents (Markdown): account, payments, shipping, returns
├── eval/questions.tsv       # eval set
├── migrations/              # pgvector: documents, chunks (vector(256), tsvector)
├── src/
│   ├── main.sur             # picks model and store from env, loads docs/, serves
│   ├── app.sur              # routes, SSE, page
│   ├── rag.sur              # chunk → embed → hybrid search → refuse or write
│   ├── writer.sur           # vectors and answers from the model, through pkg.llm; the fake
│   ├── repository.sur       # protocol PassageRepository + MemoryPassages
│   ├── postgres_repository.sur # the same on PostgreSQL + pgvector
│   └── chunk.sur, words.sur, vectors.sur
├── tests/
└── smoke.sh                 # runs the built binary and checks it with curl
```

## API

| Method | Path | Response |
|---|---|---|
| `GET` | `/` | The question page |
| `GET` | `/api/documents` | `[{name, chunks}]` |
| `POST` | `/api/documents` | `{name, text}` (Markdown) → `201 {name, chunks}`; a document with the same name is replaced |
| `POST` | `/api/ask` | `{question}` → `{text, answered, sources}` |
| `GET` | `/api/ask/stream?q=…` | Server-sent events: `sources`, then several `piece` (JSON string), then `done` (`true`/`false`) |

## How it works

1. **Chunk.** Each document is cut at its `##` sections (`chunk.sur`). Every passage starts with the document title and the section heading, so it still makes sense when found alone.
2. **Embed.** Each passage becomes a vector of 256 numbers. Two texts with similar meaning have vectors that point the same way.
3. **Search (hybrid).** A question is searched in two ways:
   - nearest vectors (pgvector `<=>`, HNSW index), which finds paraphrases;
   - keywords (`tsvector`, GIN index), which finds names, numbers, and codes that a vector blurs.

   The two rankings are merged with reciprocal rank fusion (`rag.sur`).
4. **Refuse when far.** If the nearest passage is less similar than `DOCSQA_MIN_SCORE`, the answer is "could not find it" and the model is not called at all.
5. **Write.** The model receives the passages with the instruction to answer only from the documents and name its sources. The answer is streamed over SSE.

`protocol` appears only where there really are two implementations: the passages (`PassageRepository`: memory or Postgres). The model is an `Ai` of [`llm`](../../llm), whichever it is. Everything else is plain functions.

### The fake model

The fake (`writer.sur`, with `llm.fake`) builds vectors from the words of a text. Each word lands on one of the 256 numbers, so texts that share words are near each other. Its answer is the sentence from the passages that shares the most words with the question. It finds documents **by words, not by meaning**, so a paraphrase with no shared word will not be found. A real model can. Even so, the fake model is enough for tests, CI, and demos without a network, and its results are always the same.

### Eval set

`eval/questions.tsv` has 16 questions: 13 whose answer is in the documents and 3 whose answer is not. `tests/eval_test.sur` checks two things: every answerable question finds its document, and every other question is refused. The `0.15` threshold was chosen from this. With the fake model, the unanswerable questions score at most 0.11 and the answerable ones at least 0.18. **Measure again with your own model and documents before trusting any number.** Add a question to the file every time you find a wrong answer.

## Tests

```sh
suraes test                                                  # no network, no server
PG_URL=postgres://user:pass@127.0.0.1:5432/db suraes test    # + the repository contract on pgvector
sh smoke.sh                                                  # run it, then check with curl
```

| File | What it tests |
|---|---|
| `tests/eval_test.sur` | The eval set: retrieval and refusal |
| `tests/repository_test.sur` | **One contract** for every `PassageRepository`: memory, and Postgres when `PG_URL` is set |
| `tests/openai_test.sur` | The model through OpenAI's API, against the mock server of `pkg.openai` (embeddings and stream) |
| `tests/api_test.sur` | Routes through `app.handle`, without a socket |
| `tests/parts_test.sur` | Words, vectors, document chunking |

## Configuration

| Env | Default | |
|---|---|---|
| `DOCSQA_ADDR` | `127.0.0.1:8080` | |
| `DOCSQA_LLM` | `fake` | `fake`, or the address of a model: `openai:gpt-4o-mini?embed=text-embedding-3-small` with `OPENAI_API_KEY` |
| `DOCSQA_DATABASE_URL` | empty: memory | `postgres://…` (needs pgvector) |
| `DOCSQA_MIN_SCORE` | `0.15` (fake), `0.3` (a real model) | Minimum similarity for a question to count as answerable |
| `DOCSQA_DOCS` | `docs` | Loaded at start when the store is empty |

## Next steps

- Add authentication before accepting documents from anyone.
- Re-measure `DOCSQA_MIN_SCORE` with your embedding model and documents.
- Add a re-ranking step, or more questions to the eval set, when answers are wrong.
