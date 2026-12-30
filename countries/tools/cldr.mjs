// Writes src/data.sur: the countries of ISO 3166 with their codes, currencies and names, from CLDR.
//
//   for f in codeMappings currencyData likelySubtags; do curl -LO https://cdn.jsdelivr.net/npm/cldr-core@48.0.0/supplemental/$f.json; done
//   curl -LO https://raw.githubusercontent.com/google/libphonenumber/v9.0.45/resources/PhoneNumberMetadata.xml
//   node tools/cldr.mjs FOLDER
//
// The names are those of the CLDR that is in Node, in the order of each language.
import fs from 'fs'
const at = process.argv[2] ?? '.'
const read = f => JSON.parse(fs.readFileSync(`${at}/${f}.json`)).supplemental
const languages = 'en id ms fil vi th ko ja zh zh-Hant hi bn ur ar fa tr es pt fr de it nl pl uk ru sv'.split(' ')
const maps = read('codeMappings').codeMappings, region = read('currencyData').currencyData.region, likely = read('likelySubtags').likelySubtags
const phone = Object.fromEntries([...fs.readFileSync(`${at}/PhoneNumberMetadata.xml`, 'utf8').matchAll(/<territory\s+id="([A-Z]{2})"[^>]*?countryCode="(\d+)"/g)].map(m => [m[1], m[2]]))
// (those that ISO 3166-1 gives out, and Kosovo, which people need; not the ones only reserved)
const no = 'AC CP CQ DG EA IC TA EU EZ UN AN BU CS DD FX NT SU TP YD YU ZR UK QO XA XB'.split(' ')
const codes = Object.keys(maps).filter(c => /^[A-Z]{2}$/.test(c) && !no.includes(c) && maps[c]._alpha3 && (c === 'XK' || !/^(Q[M-Z]|X[A-Z]|AA|ZZ)$/.test(c))).sort()
const today = '2026-12-30'
const currency = c => {
  const now = (region[c] ?? []).map(o => Object.entries(o)[0]).filter(([, v]) => v._tender !== 'false' && !(v._to && v._to < today) && v._from <= today)
  // the newest: what came last is what people use, but not a second one beside it
  return now.sort((a, b) => a[1]._from < b[1]._from ? 1 : -1).map(x => x[0])
}
const chosen = { PA: 'PAB', HT: 'HTG', LS: 'LSL', NA: 'NAD', BT: 'BTN', SV: 'USD', PS: 'ILS', CU: 'CUP', UY: 'UYU', BO: 'BOB', CL: 'CLP', CO: 'COP', MX: 'MXN', CH: 'CHF', LI: 'CHF' }
const esc = s => s.replace(/[\\"{}]/g, c => '\\' + c).replace(/[\u00a0\u061c\u200e\u200f\u202f\u200b-\u200d]/g, c => `\\u\{${c.codePointAt(0).toString(16)}\}`)
const rows = codes.map(c => {
  const all = currency(c)
  if (all.length > 1 && !chosen[c]) console.log('several currencies:', c, all.join(' '))
  return [c, maps[c]._alpha3, maps[c]._numeric ?? '', chosen[c] ?? all[0] ?? '', phone[c] ?? ''].join(' ')
})
const names = languages.map(l => {
  const long = new Intl.DisplayNames([l], { type: 'region' }), short = new Intl.DisplayNames([l], { type: 'region', style: 'short' })
  const name = c => ['PS', 'HK', 'MO'].includes(c) ? short.of(c) : long.of(c)
  return `    "${l}": "${codes.slice().sort((a, b) => new Intl.Collator(l).compare(name(a), name(b))).map(c => c + esc(name(c))).join('|')}",\n`
})
const home = {}
for (const [k, v] of Object.entries(likely)) if (/^[a-z]{2,3}(-[A-Z][a-z]{3})?$/.test(k)) { const r = v.split('-').pop(); if (codes.includes(r) && new Intl.DisplayNames(['en'], { type: 'language', fallback: 'none' }).of(k.split('-')[0])) home[k] = r }
let out = `//! The countries of ISO 3166, by CLDR ${process.versions.cldr}. Written by tools/cldr.mjs: do not edit.\n\n`
out += '/// Code | code of three letters | number | currency | calling code.\nstatic let ROWS: [String] = [\n' + rows.map(r => `    "${r}",\n`).join('') + ']\n\n'
out += '/// For each language, code and name of all, in the order of its alphabet.\nstatic let NAMES: [String: String] = [\n' + names.join('') + ']\n\n'
out += '/// Where a language is spoken most, for one that comes without a country.\nconst HOMES = "' + Object.entries(home).map(([k, v]) => `${k}:${v}`).join(' ') + '"\n\n'
out += 'internal fun rows() -> [String] = ROWS\n\ninternal fun namesOf(language: String) -> String? = NAMES.get(language)\n\ninternal fun languages() -> [String] = NAMES.keys()\n\ninternal fun homes() -> String = HOMES\n'
fs.writeFileSync('src/data.sur', out)
console.log(codes.length, 'countries', languages.length, 'languages', out.length, 'bytes; without calling code:', codes.filter(c => !phone[c]).join(' '), '; without currency:', rows.filter(r => r.split(' ')[3] === '').join(','))
