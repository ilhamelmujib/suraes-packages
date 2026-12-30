# llm

One way to ask a language model, whoever made it: OpenAI, Anthropic, Google, a model on your own computer, or a function
of yours in a test. Like the AI SDK of Vercel.

```sh
suraes add llm                  # writes llm = "0.1" in suraes.toml
```

```suraes
import pkg.llm

let ai = llm.open("ollama:qwen3")?
print((ai.ask("Name three rivers of Borneo.")?).text)
```

The model stands in an address, so it can come from the settings, and the program stays the same:

| Address | Key |
|---|---|
| `openai:<model>` | `OPENAI_API_KEY` |
| `openai:<model>?at=http://127.0.0.1:8080/v1` | a server with OpenAI's API: `suraes serve`, llama.cpp, vLLM, many services |
| `anthropic:<model>` | `ANTHROPIC_API_KEY` |
| `gemini:<model>` | `GEMINI_API_KEY` |
| `ollama:<model>` | none; `?at=` for another computer |

`llm.open(address, key:)` takes a key from somewhere else.

## What can be asked

```suraes
let a = ai.ask("Who wrote Max Havelaar?", system: "Answer in one sentence.")?
let b = ai.ask("When?", after: a.talk)?                    // goes on

ai.stream("Tell me a story") { piece ->                    // as it is written
    io.write(piece)
    true                                                   // false stops the model
}?

let order: Order = ai.askAs("Two bags of rice for Ana")?   // a struct with @derive(Json)

let tools = llm.Tools()                                    // functions that the model may call
tools.add("order_status", "Tells where an order is") { o: OrderNumber -> shop.status(o.number) }
let c = ai.run("Where is order 7?", tools)?

let v = ai.embed(["returns", "shipping"], size: 256)?      // for a search by meaning
```

`ai.step(q)` asks once and says in `calls` what the model wants called, without calling it: for a program that wants to look first.
[`agent`](../agent) does that, with limits and with a person who is asked.

- The `///` comments of a struct's fields tell the model what they mean.
- `a.talk` is the conversation as plain values. Keep it as JSON in your database and go on tomorrow, also with another
  model.
- `embed` needs its own model in the address: `openai:<model>?embed=<model for vectors>`. Anthropic has none.
- An answer that ends in the middle says so: `isCut`. `input` and `output` are the tokens.
- An error is one of five: `.offline`, `.busy`, `.declined`, `.invalid`, `.answer`. `e.mayPass()` says whether it is
  worth trying later. Each maker's client has already tried again by then.
- With Gemini, `store` is off: the conversation is not kept at Google to go on from.

`askAs` holds OpenAI, Anthropic, Gemini and Ollama to the form of the struct. Another server with OpenAI's API may not
know how; there the form is also said in words, and a small model can get it wrong. An answer that does not fit is asked for once more, with what was wrong; when that
does not fit either, the error is `.answer`.

## In tests

```suraes
let ai = llm.fake { q -> if q.text.contains("refund") { "Within 7 days." } else { "I do not know." } }
```

It needs no network and no key, and streams its answer in words. Its vectors go by the words of a text, not by its
meaning. `llm.over(model)` takes a model of your own (`Model`).

## What it does not do

- With `run`, the answer comes in one piece at the end; ten rounds at most.
- Of calls of functions with `run`, and of pictures, only the texts stay in `talk`.
- What only one maker has (thinking, caching, sound, batches) is in that maker's package: [`openai`](../openai),
  [`anthropic`](../anthropic), [`gemini`](../gemini), [`ollama`](../ollama).
- Prices are not here; they go out of date.

[examples/shop.sur](examples/shop.sur) does all four. [docs-qa](../examples/docs-qa) and [helpdesk](../examples/helpdesk)
answer questions with this package.
