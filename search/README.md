# search

Search in your own notes, products or articles, without a server. It knows endings, beginnings of words and typing
mistakes, and gives the best first.

```sh
suraes add search               # writes search = "0.1" in suraes.toml
```

```suraes
import pkg.search

var notes = search.index(["title": 3.0, "text": 1.0])     // a word in the title counts three times as much
notes.put("n1", ["title": "Baking bread", "text": "Flour, water, salt …"])

for h in notes.find("baked bred") {
    print(h.id)                                           // n1
}
```

`put` with an `id` that is there already takes its place, and `remove(id)` takes it out.

## What finds what

- Capitals and accents make no difference: `zurich` finds "Zürich".
- `walking` finds "walked". With `languages: [.indonesian]`, `membaca` finds "dibaca". Both together also work.
- The last word may be the beginning of one, for a search at each letter. A space behind it ends that.
- All words have to be there, but for small ones such as "the" and "yang". With `needAll: false` one is enough.
- When nothing is found that way, one mistake is allowed in words of four letters or more, and two from eight letters on.
- Of Chinese and Japanese each character is a word.

## Showing it

```suraes
let e = search.excerpt(text, h)       // about 120 characters around the words
e.text                                // and e.marks: from and to of each
e.html()                              // made safe for a page, with <mark>
```

`search.mark(text, h)` does so for the whole text.

## Without an index

```suraes
search.among(files, "holliday") { f -> f.name }           // a short list, the best first

let q = search.query("budi lett", inside: true)           // for texts that come one at a time
q.fits("Letters to Budi.md")                              // true
q.mark(paragraph)
```

With `inside` a word is also found in the middle of another.

## In a file

`search.save(notes)` gives bytes and `search.load(bytes)` the index. A damaged file is an error: make the index anew.
The file holds the words, but not your texts.

## How fast

On an Apple laptop, `suraes run`, 20,000 texts of 100 words out of a vocabulary of 42,650: 2.1 s to take them in, 1 to
20 ms for a search, 0.3 s to load them from a file. A `Query` reads 1,000 notes of a kilobyte in 65 ms.

## What it does not do

- No "phrases in quotes": the words may stand anywhere in the text.
- Thai and other scripts without spaces, but for Chinese and Japanese, are not cut into words.
- Endings go by rules and not by a dictionary, so now and then two words that have nothing in common find each other. The
  rules are those of [Snowball](https://snowballstem.org), and give the same for all of its test words in English (but
  for 16 with an apostrophe, which were left out) and Indonesian.
- An index is a value: put it in a `Mutex` when several tasks change it.
- Millions of texts: that is for [`meilisearch`](../meilisearch) or [`elasticsearch`](../elasticsearch).
