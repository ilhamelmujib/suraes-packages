# tokens

How many tokens a text is, counted as the model counts them, and a text cut so that it fits.

```sh
suraes add tokens               # writes tokens = "0.1" in suraes.toml
```

```suraes
import pkg.tokens

let t = tokens.openAI("gpt-4o")?                // or tokens.open("tokenizer.json")
t.count("How many tokens is this?")             // 6
t.fits(article, 8000)
t.cut(article, to: 8000)                        // the start, cut between words
t.cut(log, to: 500, keep: .ends)                // the start and the end, with … between
t.split(book, of: 400, shared: 40)              // parts for a search
```

## Which models

- **A model from the Hugging Face Hub** has a `tokenizer.json` beside it: `tokens.open(path)`. The package [`hf`](../hf/) fetches it:
  `hub.download("Qwen/Qwen3-0.6B", "tokenizer.json")`.
- **A model of OpenAI**: `tokens.openAI("gpt-5")`. Its vocabulary (1.7 or 3.6 MB) comes from OpenAI once, is checked, and is kept in
  `~/.cache/suraes-tokens`. For a machine without the internet, put `o200k_base.tiktoken` into a folder and name it with `folder:`.
- **Claude, Gemini and others keep their tokenizer to themselves.** `tokens.guess(text)` is an estimate, and the service tells the true
  number.

The numbers are those of Hugging Face's `tokenizers` and OpenAI's `tiktoken`, compared token by token on 1,537 texts in many scripts:
GPT-2 to GPT-4o and gpt-oss, Llama 3 and 4, Qwen 3 and 3.5, Mistral 7B and Nemo, Gemma 3 and 4, DeepSeek V3, GLM 4.5, Phi 3.5 and 4,
MiniMax M2, Falcon 3, Granite 3.3, SmolLM 2, TinyLlama, RoBERTa, ModernBERT, MiniLM, nomic-embed, multilingual E5 and BGE-M3. T5 cut one
of the texts in another order, into as many tokens. A file that asks for a step this package does not know is refused with its name: a
wrong count is worse than none.

## What a count leaves out

- **What stands around a message.** A service adds a few tokens for who speaks and where a message ends (Qwen 3: 12 for one question).
  `t.around()` has those a model puts around every text.
- **`<|im_end|>` and its like are plain text**, so that nobody can end the talk by writing it. For a text you made yourself:
  `t.count(text, marks: true)`.

## Cutting

`cut` and `split` never give more tokens than you ask for. `split` ends a part with a paragraph where it can, else with a line, a
sentence, or a word; `shared` puts the end of a part at the start of the next one again.

## The estimate

`tokens.guess` was fitted to articles in 25 languages and to code, and leans to too many. Against eight tokenizers of the last years it
gave, for 100 real tokens:

| | |
|---|---|
| English | 107 to 127 |
| Suraes and Python code, Markdown | 94 to 122 |
| German, French, Spanish, Indonesian | 67 to 130 |
| Chinese, Japanese, Korean | 89 to 182 |
| Russian, Arabic | 86 to 235 |
| Hindi, Bengali, Tamil | 92 to 444 |

The wide ranges are the models' own: one writes a Tamil word with a few tokens, another with twenty. It knows nothing of the
tokenizers of Claude and Gemini themselves. Do not send a bill by it.

[`examples/talk.sur`](examples/talk.sur) keeps the newest messages of a talk that fit.
