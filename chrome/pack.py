# Writes page.js into src/script.sur, as a text.
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
js = open("page.js").read()
for a, b in (("\\", "\\\\"), ("{", "{{"), ("}", "}}")):
    js = js.replace(a, b)
assert '"""' not in js
open("src/script.sur", "w").write('//! page.js as a text, made by pack.py.\n\ninternal const SCRIPT = """\n' + js + '"""\n')
