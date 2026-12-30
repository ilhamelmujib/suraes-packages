#!/usr/bin/env python3
"""Writes tools/page.js into src/script.sur, without its comments: python3 tools/script.py"""
import re
lines = [re.sub(r"^\s*//.*$", "", l).strip() for l in open("tools/page.js")]
js = "\n".join(l for l in lines if l)
for a, b in [("\\", "\\\\"), ("{", "\\{"), ("}", "\\}"), ('"""', '\\"""')]:
    js = js.replace(a, b)
open("src/script.sur", "w").write('//! What a page loads. Written by tools/script.py from tools/page.js: do not edit.\n\npublic const SCRIPT = """\n' + js + '\n"""\n')
