# Changelog

## 0.1.0

The first version.

- `load` takes a model from the Hugging Face Hub, `open` one from a folder: BERT, RoBERTa and
  XLM-RoBERTa with the pooling and the length that sentence-transformers keeps beside them.
- `embed`, `query` and `passages`, with the prefixes that E5 and BGE want, and `similarity`.
- The tokenizers of these models (WordPiece, and SentencePiece's unigram model with its table of
  characters), read from `tokenizer.json`.
- Weights in 8, 16 or 32 bits, in one file that is mapped: after the first time a model is open
  in some hundredths of a second.
- Texts of different lengths go through together without being filled up.
