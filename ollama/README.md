# ollama

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.1" src="https://img.shields.io/badge/ollama-v0.1.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for Ollama:** language models on your own computer, without a key, and without your texts going anywhere.

```sh
suraes add ollama             # or ollama@0.1.1
```

Needs Suraes 0.7, and [Ollama](https://ollama.com/download) running.

```suraes
import pkg.ollama

fun main() fails {
    let ai = ollama.connect("qwen3")?
    ai.ensure()?                                // gets the model the first time
    let a = ai.ask("Name three rivers of Borneo.")?
    print(a.text)
    print((ai.ask("Which is the longest?", after: a)?).text)
}
```

One client is enough for all tasks of a program.

## An answer as a struct

```suraes
@derive(Json)
struct Recipe {
    title: String
    /// For two people
    ingredients: [String]
    minutes: Int
}

let r: Recipe = ai.askAs("A recipe for nasi goreng.")?
```

Ollama lets the model write nothing that does not fit. Whether it is true is another matter: small models make mistakes.

## Nothing is forgotten silently

A model has room for a certain number of tokens, and Ollama's own choice can be small (4,096 on a computer with 16 GB). When a conversation outgrows it, Ollama normally
leaves out the beginning and says nothing. Here that is an error, with `isTooLong()`. Give it more room, or allow it:

```suraes
ai.send(Request(text: long, context: 32768))?       // needs more memory
ai.send(Request(text: long, mayForget: true))?
```

An answer that found no more room has `isCut`. `embed` likewise refuses a text that is too long, unless you say `mayCut: true`.

## While it writes

```suraes
import std.io

ai.stream(Request(text: "Tell me a story.")) { e ->
    if let .text(t) = e {
        io.write(t)
    }
}?
```

`.thought` is what the model thinks before; the whole of it is in `answer.thoughts`. `think: .off` makes it answer at once.

## Your functions

```suraes
@derive(Json)
struct Place {
    /// The city, in English
    city: String
}

let tools = ollama.Tools()
tools.add("weather", "The weather in a city now") { p: Place -> ok(lookUp(p.city)?) }
print((ai.run("Do I need an umbrella in Bandung?", tools)?).text)
```

The model gets what the function returns, or its error, and may try again.

## Search by meaning

```suraes
let vectors = ai.embed(texts, model: "embeddinggemma")?
```

They go into [qdrant](../qdrant/), [pgvector](../pgvector/) or [meilisearch](../meilisearch/). [embed](../embed/) makes such vectors in your own program, without Ollama.

## Everything a question can have

| `Request` | |
|---|---|
| `text`, `images`, `after`, `system` | the question, pictures for a model that sees, the answer it goes on from, who the model is |
| `model` | another one than in `connect` |
| `think` | `.off`, `.on`, `.low`, `.medium`, `.high` |
| `schema` | a JSON Schema for the answer |
| `context`, `mayForget`, `maxTokens` | how much room there is |
| `temperature`, `seed`, `stop`, `options` | how it chooses; `options` for all others |
| `stay` | how many seconds the model stays in memory; -1 for ever |

The answer has `text`, `thoughts`, `calls`, `isCut`, the tokens (`input`, `known`, `output`), tokens a second (`speed`), and the seconds with those for loading.

## Models

| | |
|---|---|
| `ensure` | gets the model if it is not here; works without internet when it is |
| `pull` | gets it or its newest version, with the progress. A download that breaks goes on where it was |
| `models`, `loaded`, `about` | what is here, what is in memory, what a model can do |
| `load`, `unload` | into the memory before it is needed, and out of it |
| `create`, `copy`, `delete` | one of your own out of another, a second name, away |
| `call` | any other request of the API |

A request is sent again when Ollama is busy or cannot be reached. `http.Call()` in `send` and `stream` cancels from another task; Ollama then stops working on it.

## Or the package openai?

[openai](../openai/) speaks to Ollama too, and to many other servers with the same code. This one has what only Ollama's own API has: the size of the context, models that
are fetched and unloaded, and the error when something would be forgotten.

## What it does not do

- It does not start Ollama.
- No functions for speech, pictures that a model makes, probabilities of tokens, web search, and models from files of your own.

## Tested

With Ollama 0.40.26 itself on a Mac, with `qwen3:0.6b` and `all-minilm`: all of the above but pictures. A server that is busy, hangs up, or breaks off a download was played by the
tests.

Not tried: a model that sees, `think` with levels, Windows and Linux, and the models that run at ollama.com. Its speed is not measured.

```sh
OLLAMA_TEST=http://127.0.0.1:11434 suraes test     # without it, only the tests that need no Ollama run
```

## Trademarks

This is an independent client for [Ollama](https://ollama.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Ollama. Ollama is a trademark of Ollama Inc.
