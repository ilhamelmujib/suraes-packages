# embed

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/embed-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-no%20Python%2C%20no%20ONNX%20Runtime-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Vectors for sentences, made in your own program:** texts that mean the same lie close together,
also when they are in different languages. For search by meaning, topics, duplicates and
suggestions. No service is asked, and no text leaves the machine.

```sh
suraes add embed            # or embed@0.1.0
```

Needs Suraes 0.7.

## Quick start

```suraes
import pkg.embed

let m = embed.load("intfloat/multilingual-e5-small")?      // downloaded once

let q = m.query("how do I look after a cat?")
for v in m.passages(["Kucing perlu air bersih.", "The stock market fell."]) {
    print(embed.similarity(q, v))
}
```

[examples/search.sur](examples/search.sur) finds notes in several languages, and
[examples/topics.sur](examples/topics.sur) gives texts their topics without training. Opening the
model and answering the first takes about 0.2 seconds and 70 MB of memory. To search
among many vectors, keep them in PostgreSQL with [pgvector](../pgvector/).

## Which models

BERT, RoBERTa and XLM-RoBERTa models from the [Hugging Face Hub](https://huggingface.co/models?library=sentence-transformers)
that have `model.safetensors` and `tokenizer.json`. Each of these was compared with ONNX Runtime:

| Model | Languages | Numbers | Download | Kept (8 bits) |
|---|---|---|---|---|
| `intfloat/multilingual-e5-small` | about 100 | 384 | 471 MB | 134 MB |
| `intfloat/multilingual-e5-base` | about 100 | 768 | 1.1 GB | 305 MB |
| `sentence-transformers/all-MiniLM-L6-v2` | English | 384 | 91 MB | 25 MB |
| `BAAI/bge-small-en-v1.5` | English | 384 | 133 MB | 37 MB |

A model that has a step this package does not know (another pooling, a dense layer at the end,
relative positions) is refused with an error that names it. Look at a model's license before you
use it.

## What it does

| | |
|---|---|
| `embed.load(name, precision: , revision: , cache: , refresh: )` | a model from the Hub |
| `embed.open(dir, precision: , file: )` | a model in a folder |
| `m.query(text)`, `m.passages(texts)` | vectors with the prefixes E5 and BGE were trained with |
| `m.embed(texts)` | vectors of the texts as they are |
| `embed.similarity(a, b)` | how close two vectors are |
| `m.size`, `m.most`, `m.tokens(text)` | the length of a vector, the most tokens that are read, and those of a text |
| `m.tokenizer.encode(text)` | the tokens themselves |

- **Compare the numbers with each other, not with a fixed limit.** With E5 even texts that have
  nothing in common are at about 0.7 to 0.8.
- **Long texts lose their end** after `m.most` tokens (512 for E5, 256 for MiniLM). Cut them into
  parts and make a vector of each.
- **Vectors of two models do not go together**, nor do those of two versions of one. Give `load`
  the commit as `revision` when you store vectors.

### What is kept where

The download goes into the cache that Python uses too (`HF_HOME`). From it one file is made that
is ready to use, in `SURAES_EMBED_CACHE` or beside that cache; this takes some seconds, once. That
file is mapped, so several programs share it in memory.

From then on `load` opens that file and asks nobody: the program starts without a network, the
model does not change under your stored vectors, and the download may be deleted.
`load(…, refresh: true)` asks the Hub for a newer one.

### Precision

| `precision=` | Closeness to the original | |
|---|---|---|
| `Precision.eight` (as a rule) | cosine at least 0.998, above 0.999 in the mean | a quarter of the size |
| `Precision.half` | that of the weights in 16 bits | half of the size |
| `Precision.full` | cosine above 0.99999999 | |

Measured against ONNX Runtime on 200 texts in many scripts (120 for the English models and e5-base), on a Mac
and, but for e5-base, on Linux (ARM). In 8 bits the same text can give slightly different numbers on another kind of
processor, and on a Mac also beside other texts: most round what goes into a layer too, Apple's from
the M4 on only the weights. Take `Precision.half` where that matters.

## Speed

A first look, on an Apple M5 that was busy with other work: 200 short texts through
`multilingual-e5-small` took 1.0 s, and 1.1 s with ONNX Runtime 1.19 (32 bits, sorted batches of
32), each the best of three in turns. Not yet measured: a quiet machine, Linux, long texts, the
newest ONNX Runtime with its 8-bit models, text-embeddings-inference. It runs on the processor
only.

## Checked

The tokens equal those of Hugging Face's `tokenizers` 0.22 on 1,539 texts made to be hard (every
script, emoji, control characters, accents one by one, tokens written in the text), for E5 and
MiniLM. The vectors were compared as above. The tests in this repository use two tiny models whose
vectors come from an encoder in NumPy ([tools/tiny.py](tools/tiny.py)).

```sh
suraes test                     # without a download
EMBED_LIVE=1 suraes test        # with multilingual-e5-small
```

**Not done:** the GPU; tokenizers of the kind BPE (as RoBERTa's own); models that rank pairs of
texts; training.
