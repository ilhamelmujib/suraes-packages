"""Makes src/data.sur: the emoji of Unicode 17, and their names and keywords in the languages of `ui`.

    python3 tools/make.py FOLDER

FOLDER has emoji-test.txt (unicode.org/Public/17.0.0/emoji) and, of release 48 of github.com/unicode-org/cldr, for each
language `xx` common/annotations/xx.xml as annotations-xx.xml and common/annotationsDerived/xx.xml as annotationsDerived-xx.xml.
"""
import base64, re, sys, unicodedata, zlib
import xml.etree.ElementTree as E

S = sys.argv[1]
LANGUAGES = ["en", "id", "ms", "ar", "es", "fr", "de", "pt", "ja", "zh", "ko"]
# which groups of Unicode make one here; those that are not named are left out
GROUPS = {'Smileys & Emotion': 0, 'People & Body': 1, 'Animals & Nature': 2, 'Food & Drink': 3, 'Activities': 4, 'Travel & Places': 5, 'Objects': 6, 'Symbols': 7}
LIGHT, TONES = '\U0001f3fb', [chr(c) for c in range(0x1f3fb, 0x1f400)]


def fold(text):
    """As `folded` in src/lib.sur does it."""
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD', text.lower()) if not unicodedata.combining(c)).replace('|', ' ').split())


rows, group = [], None
for line in open(S + '/emoji-test.txt', encoding='utf8'):
    if line.startswith('# group:'):
        group = line.split(':')[1].strip()
    m = re.match(r'([0-9A-F ]+?)\s*; fully-qualified\s*# (\S+) E(\S+) (.*)', line)
    if m and group in GROUPS:
        rows.append((GROUPS[group], m[2], m[3], m[4]))
bare = lambda s: re.sub('[\U0001f3fb-\U0001f3ff\ufe0f]', '', s)
toned = {bare(s): s for _, s, _, _ in rows if LIGHT in s and not any(t in s for t in TONES[1:])}
list_, base = [], []
for g, s, v, name in rows:
    if any(t in s for t in TONES):
        continue
    base.append((s, name))
    # where the tone of the skin goes is marked with \x01
    list_.append('\t'.join([str(g), v, s, toned.get(bare(s), '').replace(LIGHT, '\x01')]))


def packed(lines):
    return base64.b64encode(zlib.compress('\n'.join(lines).encode(), 9)).decode()


out = ['//! The emoji of Unicode 17, in its order, and their names and keywords out of CLDR 48. Made by tools/make.py: do not edit.',
       '//! Copyright Unicode, Inc., Unicode License v3, see LICENSE-UNICODE.txt.', '',
       '/// A line for each: group, version, emoji, the same with a place for the tone. Packed with zlib, as base64.',
       f'internal const LIST = "{packed(list_)}"', '', 'internal const LANGUAGES = [' + ', '.join(f'"{l}"' for l in LANGUAGES) + ']', '']
for l in LANGUAGES:
    said = {}
    for k in ('annotations', 'annotationsDerived'):
        for a in E.parse(f'{S}/{k}-{l}.xml').iter('annotation'):
            if a.text and '↑' not in a.text:
                said.setdefault(a.get('cp'), {})[a.get('type') or 'words'] = a.text
    lines = []
    for s, name in base:
        a = said.get(s.replace('\ufe0f', '')) or said.get(s) or {}
        name = a.get('tts', name if l == 'en' else '')
        known, words = set(fold(name).split()), []
        for w in fold(a.get('words', '')).split():
            if w not in known:
                known.add(w)
                words.append(w)
        lines.append(name + '\t' + ' '.join(words))
    out += [f'/// A line for each: name, other words.', f'internal const WORDS_{l.upper()} = "{packed(lines)}"', '']
open('src/data.sur', 'w', encoding='utf8').write('\n'.join(out))
print(len(list_), 'emoji,', sum(map(len, out)), 'letters')
