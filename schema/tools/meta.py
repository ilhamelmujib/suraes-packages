"""Writes src/meta.sur: the schemas that say what a JSON Schema is, from https://json-schema.org.
Usage: python3 tools/meta.py FOLDER, with each file named as its address, `/` as `_`."""
import json, os, sys
out = "//! Made by tools/meta.py from https://json-schema.org: do not edit.\n\n"
out += "/// The schemas that say what a schema of each dialect is, by their addresses.\nstatic let ALL: [String: String] = [\n"
for f in sorted(os.listdir(sys.argv[1])):
    s = json.load(open(os.path.join(sys.argv[1], f)))
    name = (s.get("$id") or s["id"]).removesuffix("#")
    text = json.dumps(s, separators=(",", ":"), ensure_ascii=False)
    text = text.replace("\\", "\\\\").replace('"', '\\"').replace("{", "\\{").replace("}", "\\}")
    out += f'    "{name}": "{text}",\n'
out += "]\n\ninternal fun metaSchema(address: String) -> String? = ALL.get(address)\n"
open("src/meta.sur", "w").write(out)
