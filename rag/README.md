# rag

Answers questions from your own texts, with their sources, and says so when the answer is not in them. The part of
LlamaIndex and LangChain that most apps need.

```sh
suraes add rag                  # writes rag = "0.1" in suraes.toml
```

```suraes
import pkg.llm
import pkg.rag

let ai = llm.open("openai:gpt-4o-mini?embed=text-embedding-3-small")?
let shelf = rag.open(ai)

shelf.put("returns.md", fs.readText("docs/returns.md")?)?
let a = shelf.ask("How many days do I have to return shoes?")?
print(a.text)                                  // … within 7 days [1].
for s in a.sources {
    print("{s.name}: {s.text}")                // [1] is the first
}
```

Any model of [`llm`](../llm) will do that has a model for vectors beside it (`?embed=…`), also one on your own computer.

## The shelf

```suraes
shelf.put(name, text, title: "Returns", link: "/help/returns")?     // in place of an older one of that name
shelf.remove(name)?
shelf.names()?                                                      // [Kept(name, pieces)]

let found = shelf.find(question)?                                   // only the search: hits, nearest, isNear
shelf.stream(question) { piece -> … }?                              // the answer as it is written
shelf.write(question, found) { piece -> … }?                        // the same, after you have shown the sources

let mine = shelf.within("customer 7")                               // sees only what was put within it
```

- **A piece keeps its heading.** Markdown is cut at its headings, and each piece begins with those it stands under:
  `Returns — Deadline: Within 7 days.` Plain text is cut at its paragraphs.
- **A piece has 800 characters at most.** Models for vectors read a set number of tokens and drop the rest without a word; 800
  characters of Japanese are more than the 512 that many of them take. With [`tokens`](../tokens/) a piece is as long as the model
  allows: `rag.open(ai, cut: { text, title -> rag.cut(text, title: title, most: 400, size: { s -> t.count(s) }) })`.
- **The search goes by meaning and by words together**, so it finds "send it back" for "return", and also `SKU-4471`.
- **"Not in here" is an answer.** When nothing is near enough, the model is not asked. When the model reads the pieces
  and does not find it, it says so. Both times `a.isFound` is false and `a.text` is your `notFound`.
- `rag.open` takes `system` (who the model is, and its language), `notFound`, `enough`, `most` and `words`.

**Try `enough` with your own model and texts.** It is how near the best piece has to be, 0.3 unless you say so, and each
model for vectors has its own scale. Write down some questions with and without an answer, and look at `found.nearest`.

## In PostgreSQL

```suraes
let store = rag.inPostgres(pool, size: 1536)?        // how many numbers a vector of your model has
let shelf = rag.open(ai, store: store)
```

It needs [pgvector](https://github.com/pgvector/pgvector) 0.8 or newer, and makes one table, `rag_pieces`. To make it
in your own migrations, take the SQL of `rag.schema(size: 1536)` and say `makes: false`. Without a store the texts are in
memory, and gone after a restart.

After a change of the model for vectors, put every text again: numbers of two models cannot be compared.

## With tables of your own

`rag.Reader` does everything but keep the pieces:

```suraes
let reader = rag.Reader(ai: ai, size: 256)
for p in reader.pieces(article.body, title: article.title)? { … }   // p.text, p.vector, p.words: keep them

let w = reader.wanted(question)?                                    // w.vector, w.words, w.most: look for them
let found = reader.found(near, worded)                              // your two lists become one
let a = reader.write(question, found) { piece -> … }?
```

[helpdesk](../examples/helpdesk) does this, because an article and its pieces are written in one transaction and the
database itself keeps customers apart. Or write a `rag.Store` for another database, and give it to `rag.open`.

## In tests

`rag.fake()` is a model without a network: it answers with the sentence that shares the most words with the question. It
finds texts by their words and not by their meaning; use `enough: 0.15` with it.

## What it does not do

- It reads text. For PDF, Word and web pages take the text out first: [`pdf`](../pdf), [`docx`](../docx),
  [`html`](../html).
- Each question stands alone: "and for shoes?" is not understood from the question before it.
- The small words it leaves out, and the plural it takes off, are those of English. For another language give your own
  `words`. A language written without spaces needs that, or only the search by meaning works.
- No second model that puts the hits in a better order (a reranker).
- In memory every piece is looked at for each question: good for some thousands.

[examples/shop.sur](examples/shop.sur) runs without a key. [docs-qa](../examples/docs-qa) is a whole service.
