# gemini

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/gemini-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Google's Gemini models:** questions with pictures and documents, conversations, answers as structs, your functions as tools, streams, pictures, speech
and embeddings. It speaks the [Interactions API](https://ai.google.dev/gemini-api/docs/interactions-overview).

```sh
suraes add gemini            # or gemini@0.1.0
```

Needs Suraes 0.7, and a key from [Google AI Studio](https://aistudio.google.com/apikey) in `GEMINI_API_KEY`.

```suraes
import pkg.gemini

fun main() -> Result[(), Error] {
    let ai = gemini.connect(model: "gemini-helium")?
    let a = ai.ask("Name three rivers of Borneo.")?
    print(a.text())
    let b = ai.ask("Which is the longest?", after: a)?
    print(b.text())
    ok(())
}
```

`after:` goes on from an answer. The names of the models are on [Google's list](https://ai.google.dev/gemini-api/docs/models), or in `ai.models()?`.

## Pictures and documents

```suraes
let bill = ai.ask("What does this cost in total?", parts: [Part.document(fs.readBytes("bill.pdf")?, "application/pdf")])?

let film = ai.upload("talk.mp4", "video/mp4")?          // large files: Google keeps them for 48 hours
let talk = ai.ask("Sum this up in five points.", parts: [film.part()])?
```

## Answers as structs

```suraes
@derive(Json)
struct Recipe {
    name: String
    /// How long it takes, in minutes
    minutes: Int
    ingredients: [String]
}

let r: Recipe = ai.askAs("A recipe for nasi goreng for two.")?
```

The comments with `///` go to the model, so that it knows what a field means.

## Your functions

```suraes
@derive(Json)
struct Place {
    /// The city, in English
    city: String
}

let tools = gemini.Tools()
tools.add("weather", "The weather in a city now") { p: Place -> ok("rain in {p.city}") }
let a = ai.run("Do I need an umbrella in Bandung?", tools)?
```

`run` calls what the model asks for and goes on until it has its answer. The error of a function goes to the model, which can try again.

## While it is written

```suraes
let a = ai.stream(Request(text: "Tell me a story.")) { e ->
    if let .text(t) = e {
        io.write(t)
    }
}?
print(a.usage.total)
```

The events are `text`, `thought`, `audio`, and `step` for everything that is finished. `call:` takes an `http.Call`, with which another task cancels.

## Everything else that goes with a question

```suraes
let a = ai.send(Request(
    text: "Who won the last World Cup?",
    system: "Answer in one sentence.",
    thinking: .low,
    maxTokens: 2000,
    builtin: ["google_search"],
    more: ["service_tier": "\"flex\""],
))?
for s in a.sources() {
    print("{s.title}: {s.url}")
}
```

| | |
|---|---|
| `thinking`, `thoughts` | how much it thinks, and whether you get summaries |
| `format` | `.json(schema)`, `.image("16:9", "2K")`, `.speech("Kore")` |
| `builtin` | tools of Google: `google_search`, `url_context`, `code_execution`, `google_maps` |
| `keep: false` | Google keeps nothing for later turns; `after:` then sends the whole conversation again |
| `agent`, `background` | long work, such as `deep-research-preview-04-2026`; `ai.wait(a)?` gets the answer |
| `more` | any other field of the API, as JSON |

`a.images()?` and `a.audio()?` are what it made. Speech in a stream comes as plain samples; `gemini.wav(samples)` makes a file of them.

Besides: `embed` for vectors, `countTokens`, `models`, `get`, `cancel` and `delete` for kept answers, `deleteFile`, and `call` for any other method.

## Good to know

- **Google keeps questions and answers by default**, for `after:`. `keep: false` switches that off, and `ai.delete(a.id)?` removes one.
- `system`, `tools` and the other settings count for one question. Say them again in the next.
- An overloaded service, too many requests and a failed connection are tried again, four times in all, with growing pauses (`tries:`). A used-up quota is
  not. A question may be billed twice if the connection broke after it arrived.
- A stream that broke after it began is an error, never a silent end.
- `a.isCut()`: the answer ends in the middle because of `maxTokens`, in which the thoughts count too.
- An answer that Google held back is an error with `isBlocked()`.
- Share one client among all tasks.

## Limits

- No Live API (talking in both directions), no Vertex AI, no batches and no types of its own for videos and music: `more` and `call` reach what goes over HTTP.
- `run` does not stream.

## How it was checked

Each question, and each answer of the test server, was compared with the specification that Google publishes for this API: names, types, required and unknown
fields. Files, vectors and models follow Google's guides. One name differs between Google's texts, that of the voice; the guide for speech has the one used here. Streams came in pieces of 37 bytes, broke in
the middle, and failed after they began.

**Not tried: Google itself**, with a real key. Its speed was not measured.

## Trademarks

This is an independent client for [Gemini](https://ai.google.dev/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Google. Gemini is a trademark of Google LLC.
