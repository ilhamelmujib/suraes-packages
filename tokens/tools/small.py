"""Writes tests/data: small tokenizers of each kind, trained on a few texts, and what Hugging
Face's `tokenizers` makes of the test texts with them:
    pip install tokenizers==0.22.2 && python3 tools/small.py"""
import json
from tokenizers import Tokenizer, Regex, models, normalizers as N, pre_tokenizers as P, trainers as R, processors, AddedToken

TEXTS = [
    "Hello, world! It's 12345 o'clock; WE'LL see.\n\n\tnext  line \n",
    "Kapal berlabuh di pelabuhan, dan mercusuarnya menyala.",
    "私は東京に住んでいます。漢字123と café, cafe\u0301 ＡＢＣ",
    "مرحبا بالعالم ١٢٣ नमस्ते दुनिया 👨‍👩‍👧 😀",
    "    def f(x):\n        return x ** 2  # iPhoneXS\r\n",
    "a <s>b</s> <|end|> c", "the lighthouse " * 30, "?" * 200, " ", "ſ'ſ x'S 'Re",
]
LEARN = TEXTS + [open("README.md", encoding="utf8").read(), open("../README.md", encoding="utf8").read()[:20000]]
END = r"|\s*[\r\n]+|\s+(?!\S)|\s+"
WORDS = r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}| ?[^\s\p{L}\p{N}]+[\r\n]*" + END
UP, LOW, TAIL = r"[\p{Lu}\p{Lt}\p{Lm}\p{Lo}\p{M}]", r"[\p{Ll}\p{Lm}\p{Lo}\p{M}]", "(?i:'s|'t|'re|'ve|'m|'ll|'d)?"
ANY = r"[^\r\n\p{L}\p{N}]?"
CASES = ANY + UP + "*" + LOW + "+" + TAIL + "|" + ANY + UP + "+" + LOW + "*" + TAIL + r"|\p{N}{1,3}| ?[^\s\p{L}\p{N}]+[\r\n/]*" + END

def bytewise(pattern, norm=None):
    t = Tokenizer(models.BPE())
    if norm: t.normalizer = norm
    t.pre_tokenizer = P.Sequence([P.Split(Regex(pattern), "isolated"), P.ByteLevel(add_prefix_space=False, use_regex=False)])
    t.train_from_iterator(LEARN, R.BpeTrainer(vocab_size=500, initial_alphabet=P.ByteLevel.alphabet(), show_progress=False))
    return t

out = {}
out["words"] = bytewise(WORDS, N.NFC())
out["cases"] = bytewise(CASES)
t = Tokenizer(models.BPE(unk_token="<unk>", fuse_unk=True, byte_fallback=True))
t.normalizer = N.Replace(" ", "▁")
t.train_from_iterator(LEARN, R.BpeTrainer(vocab_size=600, limit_alphabet=80, special_tokens=["<unk>", "<s>"] + [f"<0x{i:02X}>" for i in range(256)], show_progress=False))
out["lines"] = t
t = Tokenizer(models.WordPiece(unk_token="[UNK]"))
t.normalizer = N.BertNormalizer(); t.pre_tokenizer = P.BertPreTokenizer()
t.train_from_iterator(LEARN, R.WordPieceTrainer(vocab_size=500, special_tokens=["[UNK]", "[CLS]", "[SEP]"], show_progress=False))
t.post_processor = processors.BertProcessing(("[SEP]", 2), ("[CLS]", 1))
out["pieces"] = t
t = Tokenizer(models.Unigram())
t.normalizer = N.Replace(Regex(" {2,}"), " "); t.pre_tokenizer = P.Metaspace()
t.train_from_iterator(LEARN, R.UnigramTrainer(vocab_size=400, special_tokens=["<unk>"], unk_token="<unk>", show_progress=False))
out["unigram"] = t
want = {}
for name, t in out.items():
    if name != "pieces": t.add_special_tokens([AddedToken("<|end|>", normalized=False, special=True)])
    t.save(f"tests/data/{name}.json", pretty=False)
    t.encode_special_tokens = True
    plain = [t.encode(s, add_special_tokens=False).ids for s in TEXTS]
    t.encode_special_tokens = False
    want[name] = {"plain": plain, "marks": [t.encode(s, add_special_tokens=False).ids for s in TEXTS]}
json.dump({"texts": TEXTS, "want": want}, open("tests/data/want.json", "w"))
