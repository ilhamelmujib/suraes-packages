# Changelog

## 0.1.1

- `size()`, how many tokens there are, could not be called: a private method had its name.

## 0.1.0

The first version.

- `open` and `read`: the `tokenizer.json` of a model, with byte pairs, WordPiece or Unigram.
- `openAI`: the vocabularies of OpenAI, fetched once and checked.
- `count`, `encode`, `decode`, `pieces`; tokens such as `<|im_end|>` are read only when asked for.
- `fits`, `cut` (the start, the end, or both) and `split`, which never give more than was asked.
- `guess`: an estimate for models that keep their tokenizer to themselves.
