// Writes src/data.sur from the lists of zxcvbn 4.4.2 and zxcvbn-ts (language-id, language-es-es 3.0.2), all MIT.
//   npm pack zxcvbn@4.4.2 @zxcvbn-ts/language-id@3.0.2 @zxcvbn-ts/language-es-es@3.0.2, unpacked in DIR
//   node tools/lists.mjs DIR/zxcvbn DIR/id DIR/es
import { writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { resolve } from 'node:path'
const require = createRequire(import.meta.url)
const [z, id, es] = process.argv.slice(2).map(d => resolve(d))
const old = require(`${z}/lib/frequency_lists.js`)
const of = (d, n) => { const m = require(`${d}/dist/${n}.json.js`); return m.default || m }
// (written for this package: names, and what people there take as a password)
const NAMES = 'budi andi siti dewi agus sri eko rina putri putra dian ayu wati joko bambang yudi hendra rudi dedi indra rizki rizky fajar bayu adi arif arief wahyu yusuf ahmad muhammad fitri nur nurul lestari sari ratna yanti maya nia tuti lina novi ilham reza dimas galih gilang surya wawan iwan deni doni toni tono asep ujang cecep dadang nanang slamet sutrisno suryadi setiawan gunawan kurniawan hidayat santoso wibowo susanto pratama saputra nugroho wijaya kusuma permana ramadhan firmansyah maulana hakim rahman rahmat anwar syahrul zainal farhan fikri hafiz hanif irfan taufik lukman yoga aditya angga anggi citra bunga intan mega melati mawar puspita rahayu handayani wulandari anggraini oktaviani amelia nabila salsabila aisyah khadijah zahra laila hasanah kartika kartini megawati widodo'.split(' ')
const LOCAL = 'sayang sayangku cintaku akucintakamu akusayangkamu cintakamu akucintaindonesia bismillah alhamdulillah allahuakbar assalamualaikum subhanallah masyaallah insyaallah indonesia merdeka pancasila garuda jakarta bandung surabaya yogyakarta persib persija arema persebaya rahasia katasandi sandi123 passwordku ganteng cantik kucing anjing kampret bajingan goblok sukses sehat selalu bahagia semangat keluarga mamaku papaku ibuku ayahku anakku teamo tequiero tequieromucho teamomucho miamor mivida micorazon contraseña contrasena clave123 hola123 holahola holamundo barcelona realmadrid colombia argentina venezuela guatemala jesusteama diosesamor diosteama bonita hermosa princesa estrella mariposa'.split(' ')
const lists = {
  password: [old.passwords.slice(0, 30000), LOCAL],
  word: [old.english_wikipedia.slice(0, 16000), of(id, 'wikipedia').slice(0, 9000), of(es, 'wikipedia').slice(0, 9000)],
  name: [old.female_names, old.male_names, old.surnames.slice(0, 5000), of(es, 'firstnames'), of(es, 'lastnames').slice(0, 2000), NAMES],
}
const best = new Map()
const all = Object.entries(lists).flatMap(([kind, ls]) => ls.map((l, k) => [`${kind}${k}`, kind, l]))
for (const [key, , l] of all) l.forEach((w, i) => {
  w = w.toLowerCase()
  // (one that is found sooner by trying all letters teaches nothing)
  if (i + 1 >= 10 ** w.length || /[\s"\\{}]/.test(w)) return
  if (!best.has(w) || best.get(w)[1] > i) best.set(w, [key, i])
})
let out = `//! The words that guessing begins with, the most used first. Written by tools/lists.mjs: do not edit.
//!
//! From zxcvbn, Copyright (c) 2012-2016 Dan Wheeler and Dropbox, Inc., and zxcvbn-ts, Copyright (c) 2021 MrWook, both under the
//! MIT License (LICENSE-zxcvbn.txt).

/// Kind and words. A word stands only where it comes first.
static let LISTS: [(String, String)] = [\n`
const plain = {}
for (const [key, kind, l] of all) {
  const seen = new Set()
  const w = l.map(x => x.toLowerCase()).filter(x => best.get(x)?.[0] === key && !seen.has(x) && seen.add(x))
  plain[key] = w
  out += `    ("${kind}", "${w.join(' ')}"),\n`
}
out += `]\n\n/// The keys beside each key, by keyboard: from the left around it, each without and with shift.\nstatic let KEYS: [(String, String)] = [\n`
const g = require(`${z}/lib/adjacency_graphs.js`)
for (const [n, keys] of Object.entries(g))
  out += `    ("${n}", """\n${Object.entries(keys).map(([k, a]) => [k, ...a.map(x => x ?? '')].join('\t').replaceAll('\\', '\\\\').replaceAll('{', '\\{').replaceAll('}', '\\}')).join('\n')}\n"""),\n`
out += ']\n\npublic fun lists() -> [(String, String)] = LISTS\n\npublic fun keyboards() -> [(String, String)] = KEYS\n'
writeFileSync('src/data.sur', out)
// for the comparison with zxcvbn itself
if (process.env.PLAIN) writeFileSync(process.env.PLAIN, 'module.exports=' + JSON.stringify(plain))
