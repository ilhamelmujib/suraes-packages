"""Writes the two tiny models of the tests, with random weights, and what they must give:
    python3 tools/tiny.py tests/models            (needs numpy and tokenizers 0.22)
The vectors come from the plain NumPy encoder below, the tokens from Hugging Face's tokenizers."""
import json, math, os, struct, sys
import numpy as np
from tokenizers import Tokenizer

out = sys.argv[1]
np.seterr(all="ignore")  # (macOS raises false alarms in matmul)
rng = np.random.default_rng(5)
D, H, L, F = 32, 4, 2, 64
TEXTS = ["the cat sat on the mat", "The CAT, the mat!", "un chat dort", "kucing tidur di tikar", "", "  two   spaces ",
         "caf\u00e9 na\u00efve", "\u4e2d\u6587 cat", "cat </s> mat", "[SEP] cat", "xyzzy \u2603", "the " * 40, "cat <pad> on the mat"]

def wordpiece():
    words = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "the", "cat", "mat", "sat", "on", "cafe", "naive", "chat", "un", ",", "!", ".", "[", "]", "/", "<", ">", "\u4e2d", "\u6587"]
    words += [c for c in "abcdefghijklmnopqrstuvwxyz"] + ["##" + c for c in "abcdefghijklmnopqrstuvwxyz"] + ["##at", "##ing", "sp", "##ace"]
    special = [{"id": i, "content": words[i], "single_word": False, "lstrip": False, "rstrip": False, "normalized": False, "special": True} for i in range(4)]
    return {"version": "1.0", "truncation": None, "padding": None, "added_tokens": special,
            "normalizer": {"type": "BertNormalizer", "clean_text": True, "handle_chinese_chars": True, "strip_accents": None, "lowercase": True},
            "pre_tokenizer": {"type": "BertPreTokenizer"},
            "post_processor": {"type": "TemplateProcessing", "single": [{"SpecialToken": {"id": "[CLS]", "type_id": 0}}, {"Sequence": {"id": "A", "type_id": 0}}, {"SpecialToken": {"id": "[SEP]", "type_id": 0}}],
                               "pair": [{"Sequence": {"id": "A", "type_id": 0}}, {"Sequence": {"id": "B", "type_id": 1}}],
                               "special_tokens": {"[CLS]": {"id": "[CLS]", "ids": [2], "tokens": ["[CLS]"]}, "[SEP]": {"id": "[SEP]", "ids": [3], "tokens": ["[SEP]"]}}},
            "decoder": None,
            "model": {"type": "WordPiece", "unk_token": "[UNK]", "continuing_subword_prefix": "##", "max_input_chars_per_word": 100, "vocab": {w: i for i, w in enumerate(words)}}}, len(words)

def unigram():
    b = "\u2581"
    vocab = [["<s>", 0.0], ["<pad>", 0.0], ["</s>", 0.0], ["<unk>", 0.0], [b, -3.0], [b + "the", -3.5], [b + "cat", -7.0], [b + "c", -6.0], ["at", -5.0], [b + "mat", -8.0], [b + "sat", -8.0], [b + "on", -4.5], ["ing", -5.5], [b + "di", -5.0], [b + "tidur", -9.0], [b + "tik", -9.5], ["ar", -5.2], [b + "un", -5.1], [b + "chat", -8.5], ["\u4e2d", -9.0], ["\u4e2d\u6587", -9.5], ["\u00e9", -7.7], [",", -3.4], ["!", -5.0]]
    vocab += [[c, -6.0 - i * 0.07] for i, c in enumerate("abcdefghijklmnopqrstuvwxyz")]
    special = [{"id": i, "content": vocab[i][0], "single_word": False, "lstrip": False, "rstrip": False, "normalized": False, "special": True} for i in range(4)]
    return {"version": "1.0", "truncation": None, "padding": None, "added_tokens": special,
            "normalizer": {"type": "Sequence", "normalizers": [{"type": "Replace", "pattern": {"Regex": " {2,}"}, "content": " "}]},
            "pre_tokenizer": {"type": "Metaspace", "replacement": b, "prepend_scheme": "always", "split": True},
            "post_processor": {"type": "TemplateProcessing", "single": [{"SpecialToken": {"id": "<s>", "type_id": 0}}, {"Sequence": {"id": "A", "type_id": 0}}, {"SpecialToken": {"id": "</s>", "type_id": 0}}],
                               "pair": [{"Sequence": {"id": "A", "type_id": 0}}, {"Sequence": {"id": "B", "type_id": 1}}],
                               "special_tokens": {"<s>": {"id": "<s>", "ids": [0], "tokens": ["<s>"]}, "</s>": {"id": "</s>", "ids": [2], "tokens": ["</s>"]}}},
            "decoder": None, "model": {"type": "Unigram", "unk_id": 3, "vocab": vocab}}, len(vocab)

def norm(x, w, b, eps):
    m = x.mean(-1, keepdims=True); v = ((x - m) ** 2).mean(-1, keepdims=True)
    return (x - m) / np.sqrt(v + eps) * w + b

erf = np.vectorize(math.erf)

def places(ids, first):
    # as transformers: RoBERTa's kind does not count a <pad> (whose id is first - 1)
    if first == 0: return np.arange(len(ids))
    real = np.array(ids) != first - 1
    return np.where(real, np.cumsum(real) + first - 1, first - 1)

def encode(t, ids, first, eps, cls):
    n = len(ids); g = lambda k: t[k].astype(np.float64)
    x = g("embeddings.word_embeddings.weight")[ids] + g("embeddings.position_embeddings.weight")[places(ids, first)] + g("embeddings.token_type_embeddings.weight")[0]
    x = norm(x, g("embeddings.LayerNorm.weight"), g("embeddings.LayerNorm.bias"), eps)
    lin = lambda x, k: x @ g(k + ".weight").T + g(k + ".bias")
    for i in range(L):
        p = f"encoder.layer.{i}."
        q, k, v = (lin(x, p + "attention.self." + s).reshape(n, H, -1).transpose(1, 0, 2) for s in ("query", "key", "value"))
        a = q @ k.transpose(0, 2, 1) / math.sqrt(D // H); a = np.exp(a - a.max(-1, keepdims=True)); a /= a.sum(-1, keepdims=True)
        o = (a @ v).transpose(1, 0, 2).reshape(n, D)
        x = norm(x + lin(o, p + "attention.output.dense"), g(p + "attention.output.LayerNorm.weight"), g(p + "attention.output.LayerNorm.bias"), eps)
        h = lin(x, p + "intermediate.dense"); h = h * 0.5 * (1 + erf(h / math.sqrt(2)))
        x = norm(x + lin(h, p + "output.dense"), g(p + "output.LayerNorm.weight"), g(p + "output.LayerNorm.bias"), eps)
    v = x[0] if cls else x.mean(0)
    return v / np.linalg.norm(v)

for name, (tok, vocab), kind, cls in [("bert", wordpiece(), "bert", True), ("xlmr", unigram(), "xlm-roberta", False)]:
    d = f"{out}/{name}"; os.makedirs(d + "/1_Pooling", exist_ok=True)
    first, eps, most = (0, 1e-12, 24) if kind == "bert" else (2, 1e-5, 24)
    cfg = {"model_type": kind, "hidden_act": "gelu", "hidden_size": D, "num_hidden_layers": L, "num_attention_heads": H, "intermediate_size": F, "layer_norm_eps": eps,
           "max_position_embeddings": most + first, "pad_token_id": 0 if kind == "bert" else 1, "vocab_size": vocab, "type_vocab_size": 2 if kind == "bert" else 1}
    json.dump(cfg, open(d + "/config.json", "w"), indent=1)
    json.dump(tok, open(d + "/tokenizer.json", "w"), ensure_ascii=False)
    json.dump({"pooling_mode_cls_token": cls, "pooling_mode_mean_tokens": not cls}, open(d + "/1_Pooling/config.json", "w"))
    t = {}
    def add(k, *s, m=0.0, by=0.3): t[k] = (rng.normal(m, by, s)).astype(np.float32)
    add("embeddings.word_embeddings.weight", vocab, D); add("embeddings.position_embeddings.weight", most + first, D); add("embeddings.token_type_embeddings.weight", cfg["type_vocab_size"], D)
    def ln(k): add(k + ".weight", D, m=1.0, by=0.1); add(k + ".bias", D, by=0.1)
    ln("embeddings.LayerNorm")
    for i in range(L):
        p = f"encoder.layer.{i}."
        for k, (o, n) in {"attention.self.query": (D, D), "attention.self.key": (D, D), "attention.self.value": (D, D), "attention.output.dense": (D, D), "intermediate.dense": (F, D), "output.dense": (D, F)}.items():
            add(p + k + ".weight", o, n); add(p + k + ".bias", o, by=0.1)
        ln(p + "attention.output.LayerNorm"); ln(p + "output.LayerNorm")
    head, at = {"__metadata__": {"format": "pt"}}, 0
    pre = "" if kind == "bert" else "roberta."
    for k, a in t.items():
        head[pre + k] = {"dtype": "F32", "shape": list(a.shape), "data_offsets": [at, at + a.nbytes]}; at += a.nbytes
    h = json.dumps(head).encode(); h += b" " * (-len(h) % 8)
    with open(d + "/model.safetensors", "wb") as f:
        f.write(struct.pack("<Q", len(h)) + h + b"".join(a.tobytes() for a in t.values()))
    tk = Tokenizer.from_file(d + "/tokenizer.json"); tk.enable_truncation(most)
    ids = [tk.encode(x).ids for x in TEXTS]
    json.dump({"texts": TEXTS, "ids": ids, "vectors": [[round(float(v), 8) for v in encode(t, i, first, eps, cls)] for i in ids]}, open(d + "/want.json", "w"), ensure_ascii=False)
