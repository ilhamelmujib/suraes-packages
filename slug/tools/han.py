"""Writes src/han.sur: how Mandarin says the Chinese letters in use, without tones.

    curl -LO https://www.unicode.org/Public/17.0.0/ucd/Unihan.zip && unzip Unihan.zip Unihan_Readings.txt
    python3 tools/han.py Unihan_Readings.txt

The letters are those of GB 2312 and Big5, some 15,000: all that are common in either script.
"""
import sys, unicodedata, collections

used = set()
for cp in range(0x4E00, 0xA000):
    for codec in ('gb2312', 'big5'):
        try:
            chr(cp).encode(codec)
            used.add(cp)
        except UnicodeEncodeError:
            pass
by = collections.defaultdict(list)
for line in open(sys.argv[1], encoding='utf-8'):
    if '\tkMandarin\t' in line:
        code, _, said = line.rstrip('\n').split('\t')
        cp = int(code[2:], 16)
        if cp in used:
            # (ü as in passports: lü is lyu)
            s = said.split(' ')[0].replace('ü', 'yu').replace('ǖ', 'yu').replace('ǘ', 'yu').replace('ǚ', 'yu').replace('ǜ', 'yu')
            by[''.join(c for c in unicodedata.normalize('NFD', s) if c.isascii())].append(chr(cp))
rows = '|'.join(k + ''.join(v) for k, v in sorted(by.items()))
with open('src/han.sur', 'w', encoding='utf-8') as f:
    f.write('//! How Mandarin says the Chinese letters in use, without tones, from Unihan of Unicode 17. Written by tools/han.py: do not edit.\n\n')
    f.write('/// A syllable, and all letters that are said so.\ninternal const SAID = "' + rows + '"\n')
print(len(by), 'syllables', sum(map(len, by.values())), 'letters', len(rows.encode()), 'bytes; missing', len(used) - sum(map(len, by.values())))
