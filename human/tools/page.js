// Solves a small puzzle while somebody fills in a form. Written out into src/script.sur by tools/script.py.
(() => {
  // SHA-256 of `front` + number, over and over. (The browser's own is only there over TLS, and slower for so little.)
  const solve = ({ challenge, salt, maxnumber }) => {
    const K = new Uint32Array(64), H = new Uint32Array(8), w = new Uint32Array(64)
    for (let n = 2, i = 0; i < 64; n++) {
      let isPrime = true
      for (let d = 2; d * d <= n; d++) if (n % d === 0) { isPrime = false; break }
      if (!isPrime) continue
      if (i < 8) H[i] = (Math.sqrt(n) % 1) * 2 ** 32
      K[i++] = (Math.cbrt(n) % 1) * 2 ** 32
    }
    const block = (h, m) => {
      for (let i = 0; i < 16; i++) w[i] = m[4 * i] << 24 | m[4 * i + 1] << 16 | m[4 * i + 2] << 8 | m[4 * i + 3]
      for (let i = 16; i < 64; i++) {
        const a = w[i - 15], b = w[i - 2]
        w[i] = w[i - 16] + w[i - 7] + ((a >>> 7 | a << 25) ^ (a >>> 18 | a << 14) ^ a >>> 3) + ((b >>> 17 | b << 15) ^ (b >>> 19 | b << 13) ^ b >>> 10)
      }
      let [a, b, c, d, e, f, g, i] = h
      for (let r = 0; r < 64; r++) {
        const x = i + ((e >>> 6 | e << 26) ^ (e >>> 11 | e << 21) ^ (e >>> 25 | e << 7)) + (e & f ^ ~e & g) + K[r] + w[r] | 0
        const y = ((a >>> 2 | a << 30) ^ (a >>> 13 | a << 19) ^ (a >>> 22 | a << 10)) + (a & b ^ a & c ^ b & c) | 0
        i = g; g = f; f = e; e = d + x | 0; d = c; c = b; b = a; a = x + y | 0
      }
      h[0] += a; h[1] += b; h[2] += c; h[3] += d; h[4] += e; h[5] += f; h[6] += g; h[7] += i
    }
    const want = Array.from({ length: 8 }, (_, i) => parseInt(challenge.slice(8 * i, 8 * i + 8), 16) >>> 0)
    const front = new TextEncoder().encode(salt)
    const whole = front.length - front.length % 64
    const start = Uint32Array.from(H)
    for (let i = 0; i < whole; i += 64) block(start, front.subarray(i, i + 64))
    const rest = front.subarray(whole)
    const h = new Uint32Array(8)
    for (let n = 0; n <= maxnumber; n++) {
      const digits = String(n), size = rest.length + digits.length
      const m = new Uint8Array(size < 56 ? 64 : 128)
      m.set(rest)
      for (let i = 0; i < digits.length; i++) m[rest.length + i] = digits.charCodeAt(i)
      m[size] = 128
      new DataView(m.buffer).setUint32(m.length - 4, (whole + size) * 8)
      h.set(start)
      for (let i = 0; i < m.length; i += 64) block(h, m.subarray(i, i + 64))
      if (h[0] === want[0] && h.every((x, i) => x === want[i])) return n
    }
    return null
  }

  if (typeof document === 'undefined') {
    onmessage = e => postMessage(solve(e.data))
    return
  }

  const me = document.currentScript.src
  const prepare = field => {
    const form = field.form
    if (!form || field.dataset.humanReady) return
    field.dataset.humanReady = 'yes'
    let running = null, until = 0
    const start = () => running ??= (async () => {
      field.value = ''
      form.dataset.human = 'working'
      try {
        const answer = await fetch(field.dataset.human, { cache: 'no-store' })
        if (!answer.ok) throw answer.status
        const puzzle = await answer.json()
        const worker = new Worker(me)
        const number = await new Promise((done, failed) => {
          worker.onmessage = e => done(e.data)
          worker.onerror = failed
          worker.postMessage(puzzle)
        })
        worker.terminate()
        until = Date.now() + field.dataset.humanLasts * 1000
        field.value = btoa(JSON.stringify({ algorithm: puzzle.algorithm, challenge: puzzle.challenge, number, salt: puzzle.salt, signature: puzzle.signature }))
        form.dataset.human = 'done'
      } catch {
        // (the server says what is missing)
        form.dataset.human = 'failed'
      }
    })()
    const again = () => { running = null; field.value = ''; delete form.dataset.human }
    form.addEventListener('focusin', start)
    form.addEventListener('input', start)
    // (a field that had the cursor before this ran)
    if (form.contains(document.activeElement)) start()
    addEventListener('pageshow', e => { if (e.persisted) again() })
    form.addEventListener('submit', e => {
      if (form.dataset.human === 'done' && Date.now() < until) {
        // (each counts once: a page that stays needs a new one for the next time)
        until = 0
        return
      }
      e.preventDefault()
      e.stopImmediatePropagation()
      if (form.dataset.human !== 'working') again()
      const by = e.submitter
      start().then(() => {
        if (form.dataset.human === 'failed') { form.submit(); return }
        form.requestSubmit(by)
      })
    }, true)
  }
  const all = () => document.querySelectorAll('input[data-human]').forEach(prepare)
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', all)
  else all()
})()
