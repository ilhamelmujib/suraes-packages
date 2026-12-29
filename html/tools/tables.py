"""Writes src/tables.sur: the character references of HTML and the single-byte encodings.

    python3 tools/tables.py entities.json encodings.json indexes.json > src/tables.sur

The files are https://html.spec.whatwg.org/entities.json, and encodings.json and indexes.json of
https://encoding.spec.whatwg.org.
"""
import json
import sys

def lines(xs, width=118):
    out, line = [], "   "
    for x in xs:
        if len(line) + len(x) + 2 > width:
            out.append(line)
            line = "   "
        line += " " + x + ","
    out.append(line)
    return "\n".join(out)


def main():
    ents = {k[1:]: v["codepoints"] for k, v in json.load(open(sys.argv[1])).items()}
    names = sorted(ents, key=lambda s: s.encode())
    print("//! Made by tools/tables.py: the character references of HTML and the encodings with one byte per letter.\n")
    print("/// The names after `&`, in the order of their bytes, one after the other.")
    text = "".join(names)
    print("internal const NAMES: [String] = [")
    for i in range(0, len(text), 110):
        print('    "' + text[i:i + 110] + '",')
    print("]\n")
    print("/// For each name: where it begins in the text of `NAMES`, shifted left by 42, its first letter << 21, its second.")
    vals, at = [], 0
    for n in names:
        c = ents[n]
        vals.append(str(at << 42 | c[0] << 21 | (c[1] if len(c) > 1 else 0)))
        at += len(n)
    vals.append(str(at << 42))
    print("internal const REFS: [Int] = [")
    print(lines(vals))
    print("]\n")
    print("/// Which of the names is the first with each letter, from A to z.")
    print("internal const LETTERS: [Int] = [")
    print(lines([str(sum(1 for n in names if n[0] < chr(c))) for c in range(65, 124)]))
    print("]\n")
    groups = json.load(open(sys.argv[2]))
    indexes = json.load(open(sys.argv[3]))
    print("/// The upper 128 letters of each encoding; U+FFFD where there is none.")
    print("internal const PAGES: [(String, String)] = [")
    for g in groups:
        for e in g["encodings"]:
            letters = indexes.get(e["name"].lower())
            if "single-byte" in g["heading"] and letters and len(letters) == 128:
                print('    ("%s", "%s"),' % (e["name"], "".join("\\u{%x}" % (0xFFFD if c is None else c) for c in letters)))
    print("]\n")
    print("/// The labels of each encoding, with a space around each.")
    print("internal const LABELS: [(String, String)] = [")
    for g in groups:
        for e in g["encodings"]:
            if e["name"] not in ("replacement", "x-user-defined"):
                print('    ("%s", " %s "),' % (e["name"], " ".join(e["labels"])))
    print("]")


main()
