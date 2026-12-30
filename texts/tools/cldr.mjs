// Writes src/data.sur: how numbers, money, dates and times are written in each language, from CLDR as it is in Node.
// Usage: node tools/cldr.mjs
import fs from 'fs'
const tags = `en en-GB en-AU en-CA en-IN en-IE en-NZ en-SG en-ZA id ms jv su fil vi th ko ja zh zh-Hant zh-HK km lo my hi bn ta te mr ur
ar ar-EG ar-AE ar-MA ar-DZ ar-TN ar-SA ar-KW ar-QA ar-BH ar-OM ar-IQ ar-JO ar-LB fa he tr es es-MX es-AR es-CL es-CO es-US pt pt-PT fr fr-CA fr-CH de de-AT de-CH it nl nl-BE
sv da nb nn fi is et lv lt pl cs sk sl hr sr bs mk bg ro hu el sq uk ru be kk uz az ka hy ca eu gl ga cy af sw am mn ne si`.split(/\s+/)
const money = `USD EUR GBP JPY CNY KRW INR IDR MYR SGD THB VND PHP TWD HKD AUD NZD CAD MXN BRL ARS CLP COP PEN CHF SEK NOK DKK ISK
PLN CZK HUF RON BGN RSD UAH RUB KZT TRY ILS AED SAR EGP MAD QAR KWD BHD PKR BDT LKR NPR NGN KES ZAR`.split(/\s+/)
const cal = t => t + '-u-ca-' + (t === 'th' ? 'buddhist' : 'gregory')
const dates = [new Date(Date.UTC(2026, 11, 31)), new Date(Date.UTC(2026, 2, 5))]
const plainDigits = (s, zero) => [...s].map(c => { const n = c.codePointAt(0) - zero; return n >= 0 && n < 10 ? n : c }).join('')

function pattern(t, zero, opts) {
  const f = new Intl.DateTimeFormat(cal(t), { timeZone: 'UTC', ...opts })
  const [a, b] = dates.map(d => f.formatToParts(d))
  return b.map((p, i) => {
    const v = plainDigits(p.value, zero)
    if (p.type === 'day') return v === '05' ? '{dd}' : '{d}'
    if (p.type === 'month') return opts.month === 'long' ? '{MMMM}' : v === '03' ? '{MM}' : '{M}'
    if (p.type === 'year') return '{y}'
    return p.value
  }).join('')
}
function months(t) {
  const f = new Intl.DateTimeFormat(cal(t), { timeZone: 'UTC', year: 'numeric', month: 'long', day: 'numeric' })
  return [...Array(12).keys()].map(m => f.formatToParts(new Date(Date.UTC(2026, m, 1))).find(p => p.type === 'month').value)
}
function time(t, zero) {
  const f = new Intl.DateTimeFormat(t, { timeZone: 'UTC', timeStyle: 'short' })
  const at = h => f.formatToParts(new Date(Date.UTC(2026, 0, 1, h, 5)))
  let am = '', pm = at(15).find(p => p.type === 'dayPeriod')?.value ?? ''
  const p = at(3).map(p => {
    if (p.type === 'dayPeriod') { am = p.value; return '{a}' }
    if (p.type === 'hour') return plainDigits(p.value, zero) === '03' ? '{hh}' : '{h}'
    return p.type === 'minute' ? '{mm}' : p.value
  }).join('')
  // (ICU has a word for each part of the day here; these are the two of CLDR)
  if (t === 'zh-Hant' || t === 'zh-HK') [am, pm] = ['上午', '下午']
  return [p, am, pm]
}
const symbols = {}
const rows = tags.map(t => {
  const nf = new Intl.NumberFormat(t), zero = nf.format(0).codePointAt(0)
  const parts = nf.formatToParts(-1234567.5), g = parts.filter(p => p.type === 'group'), dec = parts.find(p => p.type === 'decimal').value
  const less = parts.map(p => ['integer', 'group', 'decimal', 'fraction'].includes(p.type) ? '0' : p.value).join('').replace(/0+/, '0')
  const isIndian = parts.filter(p => p.type === 'integer').length === 3 && [...parts.filter(p => p.type === 'integer')[1].value].length === 2
  const min = nf.format(1234).length > 4 && nf.formatToParts(1234).some(p => p.type === 'group') ? 1 : 2
  const cf = c => new Intl.NumberFormat(t, { style: 'currency', currency: c })
  const shape = (c, v) => cf(c).formatToParts(v).map(p => p.type === 'currency' ? '¤' : ['integer', 'group', 'decimal', 'fraction'].includes(p.type) ? '0' : p.value).join('').replace(/0+/, '0')
  const sign = c => {
    const l = cf(c).formatToParts(1), i = l.findIndex(p => p.type === 'currency')
    // (a mark for the direction of writing behind the sign belongs to it)
    return l[i].value + (i === l.length - 2 && l[i + 1].value === '\u200f' ? '\u200f' : '')
  }
  const mp = cf('USD').formatToParts(1234567.5), mi = mp.filter(p => p.type === 'integer')
  const moneyDec = mp.find(p => p.type === 'decimal').value, moneyGroup = mp.find(p => p.type === 'group')?.value ?? ''
  const moneyIndian = mi.length === 3 && [...mi[1].value].length === 2
  // a sign that is no letter may stand closer than a code of letters
  const near = money.find(c => /^\p{S}$/u.test(sign(c))) ?? 'XTS'
  symbols[t] = Object.fromEntries(money.map(c => [c, sign(c)]))
  return { t, zero, moneyDec, moneyGroup, moneyIndian, dec, group: g[0]?.value ?? '', min, isIndian, less, far: shape('XTS', 1), farLess: shape('XTS', -1), near: shape(near, 1), nearLess: shape(near, -1), months: months(t),
    long: pattern(t, zero, { year: 'numeric', month: 'long', day: 'numeric' }), short: pattern(t, zero, { year: 'numeric', month: 'numeric', day: 'numeric' }), time: time(t, zero) }
})
const common = Object.fromEntries(money.map(c => {
  const n = {}; for (const t of tags) n[symbols[t][c]] = (n[symbols[t][c]] ?? 0) + 1
  return [c, Object.entries(n).sort((a, b) => b[1] - a[1])[0][0]]
}))
const esc = s => s.replace(/[\\"{}]/g, c => '\\' + c).replace(/[\u00a0\u061c\u200e\u200f\u202f\u2009\u2007]/g, c => `\\u\{${c.codePointAt(0).toString(16)}\}`)
let out = `//! Made by tools/cldr.mjs from CLDR ${process.versions.cldr}: do not edit.\n\n`
out += '/// For each language: decimal mark | group mark | digits before the first group mark | groups of two | first digit | below zero |\n'
out += '/// money, and below zero | money whose sign is no letter, and below zero | a long date | a short date | time | am | pm | months | signs of money |\n/// decimal mark, group mark and groups of two in money.\n'
out += 'static let WAYS: [String: String] = [\n'
for (const r of rows) {
  const own = money.filter(c => symbols[r.t][c] !== common[c]).map(c => c + symbols[r.t][c]).join(';')
  const f = [r.dec, r.group, r.min, r.isIndian ? 1 : 0, r.zero, r.less, r.far, r.farLess, r.near, r.nearLess, r.long, r.short, ...r.time, r.months.join(';'), own,
    r.moneyDec, r.moneyGroup, r.moneyIndian ? 1 : 0]
  if (f.some(x => String(x).includes('|'))) throw r.t
  out += `    "${r.t}": "${f.map(x => esc(String(x))).join('|')}",\n`
}
out += ']\n\nstatic let SIGNS: [String: String] = [\n' + money.filter(c => common[c] !== c).map(c => `    "${c}": "${esc(common[c])}",\n`).join('') + ']\n\n'
out += 'static let DIGITS: [String: Int] = [\n' + money.map(c => [c, c === 'IDR' ? 0 : new Intl.NumberFormat('en', { style: 'currency', currency: c }).resolvedOptions().maximumFractionDigits]).filter(x => x[1] !== 2).map(([c, n]) => `    "${c}": ${n},\n`).join('') + ']\n\n'
out += '/// How many digits behind the mark a price has. (None for the rupiah, as prices are written.)\ninternal fun digitsOf(currency: String) -> Int = DIGITS.get(currency) ?? 2\n\ninternal fun tags() -> [String] = WAYS.keys()\n\ninternal fun wayOf(tag: String) -> String? = WAYS.get(tag)\n\ninternal fun signOf(currency: String) -> String? = SIGNS.get(currency)\n'
fs.writeFileSync('src/data.sur', out)
console.log(rows.length, out.length)
