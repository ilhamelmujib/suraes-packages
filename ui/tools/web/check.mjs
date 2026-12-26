// The web check: drives the built web app of examples/web-check.sur in real browsers (Playwright:
// a test tool only, never shipped) and compares what the canvas shows with the same tree painted
// natively by the same Ui and rasteriser (`suraes run examples/web-check.sur -- reference ...`).
//
//     node check.mjs SITE_FOLDER [--browsers chromium,firefox,webkit] [--ports N] [--out FOLDER]
//
// Playwright and pngjs are found from $PLAYWRIGHT_DIR (a folder with node_modules); check.sh makes it.
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve } from './serve.mjs';
import { netServer } from './netserver.mjs';
import { wsServer } from './wsserver.mjs';
import { a11y } from './a11y.mjs';
import { mediaScenes } from './media-check.mjs';
import { codeScenes } from './code-check.mjs';

const require = createRequire(path.join(process.env.PLAYWRIGHT_DIR || '.', 'x.js'));
const playwright = require('playwright');
const { PNG } = require('pngjs');

const here = path.dirname(fileURLToPath(import.meta.url));
const ui = path.resolve(here, '../..');
const args = process.argv.slice(2);
let root = path.resolve(args[0]);         // a folder with a site for each scene: check, api, storage, storage2, net
const flag = (name, dflt) => (args.includes(name) ? args[args.indexOf(name) + 1] : dflt);
// `--ports 100` moves the fixed ports of the example apps (8197, 8199, 8210, 8220) up by 100, so checks can
// run side by side: this run gets a copy of the sites whose wasm has the other numbers, as long as the old ones
const moved = +flag('--ports', '0');
const port = (n) => n + moved;
if (moved) {
  if (!(moved > 0 && moved < 1700)) throw new Error('--ports takes 1 to 1699: a port has to keep its four digits');
  const copy = `${root}-${moved}`;
  fs.rmSync(copy, { recursive: true, force: true });
  fs.cpSync(root, copy, { recursive: true });
  for (const name of fs.readdirSync(copy)) {
    const file = path.join(copy, name, 'app.wasm');
    if (!fs.existsSync(file)) continue;
    const wasm = fs.readFileSync(file);
    for (const n of [8197, 8199, 8210, 8220]) {
      const was = Buffer.from(`localhost:${n}`), now = Buffer.from(`localhost:${port(n)}`);
      for (let i = wasm.indexOf(was); i >= 0; i = wasm.indexOf(was, i + 1)) now.copy(wasm, i);
    }
    fs.writeFileSync(file, wasm);
  }
  root = copy;
}
const site = path.join(root, 'check');
const apiSite = path.join(root, 'api');
const has = (name) => fs.existsSync(path.join(root, name, 'app.wasm'));
const browsers = flag('--browsers', 'chromium,firefox,webkit').split(',');
// `--only a11y`, `--only media`, `--only code`: just those scenes (they need no fixed port, so they can run beside another check)
const only = flag('--only', '');
const out = path.resolve(flag('--out', path.join(here, 'out')));
fs.mkdirSync(out, { recursive: true });
// pictures of an earlier run are not this run's references
for (const f of fs.readdirSync(out)) if (f.startsWith('ref-')) fs.unlinkSync(path.join(out, f));

const SUR = process.env.SURAES || 'suraes';

// ---------- the reference: the same tree painted natively ----------
const refs = new Map();
function reference(w, h, scale, steps) {
  const key = [w, h, scale, ...steps].join('|');
  if (!refs.has(key)) {
    const file = path.join(out, `ref-${refs.size}.png`);
    for (let attempt = 0; attempt < 3 && !fs.existsSync(file); attempt++) {
      try {
        execFileSync(SUR, ['run', 'web-check.sur', '--', 'reference', w, h, scale, file, ...steps].map(String), {
          cwd: path.join(ui, 'examples'), env: { ...process.env, WEB_FONTS: path.join(site, 'fonts') }, stdio: ['ignore', 'pipe', 'pipe'],
        });
      } catch (e) { if (fs.existsSync(file)) break; if (attempt === 2) throw new Error(`the reference render failed: ${e.stderr || e.message}`); }
    }
    refs.set(key, file);
  }
  return refs.get(key);
}

// ---------- pixels ----------
const read = (file) => PNG.sync.read(fs.readFileSync(file));
function diff(a, b, crop) {
  if (a.width !== b.width || a.height !== b.height) return { size: `${a.width}x${a.height} against ${b.width}x${b.height}` };
  const [x0, y0, x1, y1] = crop || [0, 0, a.width, a.height];
  let n = 0, max = 0;
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    const i = (y * a.width + x) * 4;
    const d = Math.max(Math.abs(a.data[i] - b.data[i]), Math.abs(a.data[i + 1] - b.data[i + 1]), Math.abs(a.data[i + 2] - b.data[i + 2]));
    if (d) { n++; max = Math.max(max, d); }
  }
  return { n, max };
}

// ---------- the scenes ----------
// css coordinates in a 420x640 page
const PLUS = [383, 78], OPEN = [313, 78], FIELD = [200, 134], LIST = [200, 450];
const results = [];
const note = (browser, name, ok, detail = '') => {
  results.push({ browser, name, ok, detail });
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${browser.padEnd(8)} ${name}${detail ? '  ' + detail : ''}`);
};
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

const probe = `
  (() => {
    window.__t0 = performance.now(); window.__frames = []; window.__mem = null;
    const put = CanvasRenderingContext2D.prototype.putImageData;
    CanvasRenderingContext2D.prototype.putImageData = function (...a) { window.__frames.push(performance.now()); return put.apply(this, a); };
    const inst = WebAssembly.instantiate;
    WebAssembly.instantiate = async function (...a) { const r = await inst.apply(this, a); const i = r.instance || r; window.__mem = i.exports.memory; return r; };
  })();`;

async function open(browser, url, { width = 420, height = 640, dpr = 1, touch = false, dark = false, init = '' } = {}) {
  const ctx = await browser.newContext({
    viewport: { width, height }, deviceScaleFactor: dpr, hasTouch: touch, colorScheme: dark ? 'dark' : 'light',
    permissions: browser.browserType().name() === 'chromium' ? ['clipboard-read', 'clipboard-write'] : [],
  });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.addInitScript(probe);
  if (init) await page.addInitScript(init);
  await page.goto(url);
  await page.waitForFunction(() => window.__frames.length > 0, null, { timeout: 20000 });
  await wait(300);
  page.errors = errors;
  return { ctx, page };
}

async function shot(page, name) {
  const file = path.join(out, `${name}.png`);
  await page.screenshot({ path: file });
  return file;
}

async function compare(browserName, label, page, w, h, dpr, steps, crop) {
  const file = await shot(page, `${browserName}-${label}`);
  const ref = reference(w, h, dpr, steps);
  const a = read(file), b = read(ref);
  const c = crop && crop.map((v, i) => Math.round(v * dpr));
  const d = diff(a, b, c);
  note(browserName, label, d.size === undefined && d.n === 0, d.size ? d.size : `${d.n} pixels differ (max ${d.max})`);
}

// ---------- the device services (examples/web-services-check.sur: a button for each, its answer as a line of text) ----------
const sumOf = (b) => { let a = 1, s = 0; for (const x of b) { a = (a + x) % 65521; s = (s + a) % 65521; } return s * 65536 + a; };
const stubs = ({ share = true, save = false, permission = 'default', answer = 'granted' } = {}) => `(() => {
  window.__log = []; const L = (...a) => window.__log.push(a);
  Object.defineProperty(navigator, 'share', { value: ${share} ? async (d) => { L('share', d); } : undefined, configurable: true });
  class N { constructor(t, o) { L('notification', t, o); N.last = this; this.t = t; } close() { L('close', this.t); } static get permission() { return N.p; } static async requestPermission() { L('requestPermission'); N.p = ${JSON.stringify(answer)}; return N.p; } }
  N.p = ${JSON.stringify(permission)};
  Object.defineProperty(window, 'Notification', { value: N, configurable: true, writable: true });
  window.__locks = [];
  Object.defineProperty(navigator, 'wakeLock', { value: { request: async (t) => { L('wake', t); const s = { fire: [], addEventListener(n, f) { s.fire.push(f); }, release: async () => L('wakeRelease') }; window.__locks.push(s); return s; } }, configurable: true });
  navigator.setAppBadge = async (n) => L('badge', n); navigator.clearAppBadge = async () => L('badge', 0);
  ${save ? "window.showSaveFilePicker = async (o) => { L('picker', o.suggestedName); return { name: o.suggestedName, createWritable: async () => ({ write: async (b) => { window.__saved = Array.from(new Uint8Array(await new Blob([b]).arrayBuffer())); }, close: async () => {} }) }; };" : 'delete window.showSaveFilePicker;'}
})();`;

async function services(name, browser) {
  const server = await serve(root, port(8197));
  const base = `http://localhost:${port(8197)}`;
  const kind = browser.browserType().name();
  const ok = (label, pass, detail = '') => note(name, `services: ${label}`, pass, detail);
  const make = async (opts = {}, perms = []) => {
    const ctx = await browser.newContext({ viewport: { width: 420, height: 1500 }, permissions: perms, geolocation: opts.geolocation, acceptDownloads: true });
    await ctx.route('**/fake-provider/**', (r) => r.fulfill({ status: 200, contentType: 'text/html', body: `<script>location.replace('${base}/services/callback/?code=abc&state=s1')</script>` }));
    const page = await ctx.newPage();
    const errors = [];
    page.on('pageerror', (e) => errors.push(e.message));
    await page.addInitScript(stubs(opts));
    await page.addInitScript(probe);
    await page.goto(`${base}/services/`);
    await page.waitForFunction(() => window.__frames.length > 0, null, { timeout: 20000 });
    await page.getByRole('button', { name: 'Sign in', exact: true }).waitFor({ timeout: 10000 });
    await wait(800);
    page.errors = errors;
    return { ctx, page };
  };
  const shown = (page) => page.evaluate(() => [...document.querySelectorAll('#tree *')].map((e) => e.textContent).join('\n'));
  const until = async (page, re, ms = 6000) => { for (let t = 0; t < ms; t += 100) { const m = re.exec(await shown(page)); if (m) return m; await wait(100); } return null; };
  const tap = async (page, label) => { let b = null; for (let i = 0; i < 20 && !b; i++) { b = await page.getByRole('button', { name: label, exact: true }).boundingBox({ timeout: 1000 }).catch(() => null); if (!b) await wait(150); } if (!b) throw new Error('no button ' + label); await page.mouse.click(b.x + b.width / 2, b.y + b.height / 2); };
  const log = (page) => page.evaluate(() => window.__log);
  const text = Buffer.from('hello notes');
  const bin = Buffer.from(Array.from({ length: 300 }, (_, i) => (i * 7) % 256));
  try {
    {
      const { ctx, page } = await make();
      // 1. a file chosen after a tap arrives with its name, size and bytes
      let [chooser] = await Promise.all([page.waitForEvent('filechooser', { timeout: 5000 }).catch(() => null), tap(page, 'Pick file')]);
      if (chooser) await chooser.setFiles({ name: 'notes.txt', mimeType: 'text/plain', buffer: text });
      let m = chooser && await until(page, /picked: (\S+) (\d+) (\d+)/);
      ok('pickFile: the chooser opens from a tap; name, size and checksum arrive', !!m && m[1] === 'notes.txt' && +m[2] === text.length && +m[3] === sumOf(text), m ? m[0] : 'no chooser');
      // 2. a second pick (another file) does not touch the first
      [chooser] = await Promise.all([page.waitForEvent('filechooser', { timeout: 5000 }).catch(() => null), tap(page, 'Pick any')]);
      if (chooser) await chooser.setFiles({ name: 'b.bin', mimeType: 'application/octet-stream', buffer: bin });
      m = chooser && await until(page, /picked: b\.bin (\d+) (\d+)/);
      const first = await page.evaluate(() => [...files.keys()].filter((k) => k.startsWith('/tmp/picked/')).sort());
      ok('pickFile: a second file has its own place and the first stays', !!m && +m[1] === 300 && +m[2] === sumOf(bin) && first.length === 2, `${m ? m[0] : 'none'}; ${first.join(' ')}`);
      // 3. cancel
      [chooser] = await Promise.all([page.waitForEvent('filechooser', { timeout: 5000 }).catch(() => null), tap(page, 'Pick any')]);
      if (chooser) await chooser.setFiles([]);
      m = chooser && await until(page, /picked: none/, 4000);
      ok('pickFile: cancelling answers ""', !!m, m ? '' : 'the browser did not report the cancel to the page');
      // 4. a photo: a JPEG of the right size
      const png = new PNG({ width: 200, height: 100 });
      for (let i = 0; i < png.data.length; i += 4) { png.data[i] = 200; png.data[i + 1] = (i / 4) % 256; png.data[i + 2] = 50; png.data[i + 3] = 255; }
      [chooser] = await Promise.all([page.waitForEvent('filechooser', { timeout: 5000 }).catch(() => null), tap(page, 'Pick photo')]);
      if (chooser) await chooser.setFiles({ name: 'pic.png', mimeType: 'image/png', buffer: PNG.sync.write(png) });
      m = chooser && await until(page, /photo: (\S+) (\d+)/);
      const dims = m && await page.evaluate(async () => { const k = [...files.keys()].find((x) => x.endsWith('.jpg')); const b = files.get(k); const bmp = await createImageBitmap(new Blob([b], { type: 'image/jpeg' })); return [b[0], b[1], bmp.width, bmp.height]; });
      ok('pickPhoto: a JPEG whose longer side is at most maxSize (200x100 -> 64x32)', !!dims && dims[0] === 255 && dims[1] === 216 && dims[2] === 64 && dims[3] === 32, m ? `${m[1]} ${JSON.stringify(dims)}` : 'no chooser');
      // 5. save as a download
      const [dl] = await Promise.all([page.waitForEvent('download', { timeout: 5000 }).catch(() => null), tap(page, 'Save')]);
      const body = dl && fs.readFileSync(await dl.path(), 'utf8');
      ok('saveFile: a download named report.csv with the bytes the app gave', !!dl && dl.suggestedFilename() === 'report.csv' && body === 'a,b\n1,2\n', dl ? `${dl.suggestedFilename()} ${JSON.stringify(body)}` : 'no download');
      ok('saveFile: the app is told where it went', !!(await until(page, /saved: report\.csv/)));
      // 6. share with a stub: the text and subject, then clean fallback where there is none
      await tap(page, 'Share');
      const shared = await until(page, /share: true/);
      const sh = (await log(page)).filter((e) => e[0] === 'share');
      ok('share: navigator.share gets text and subject, the app is told true', sh.length === 1 && sh[0][1].text === 'hello' && sh[0][1].title === 'Hi' && !!shared, JSON.stringify(sh));
      // 7. the app's own device facts
      await tap(page, 'Device');
      m = await until(page, /device: web\|([^|]*)\|([^|]*)\|\|/);
      const want = { chromium: /Chrom|Google|Microsoft/, firefox: /Firefox/, webkit: /Safari/ }[kind];
      ok('deviceInfo: platform web, the browser and the system by name', !!m && want.test(m[1]) && /macOS|Linux|Windows|iOS|Android/.test(m[2]), m ? m[0] : 'none');
      await tap(page, 'Network');
      m = await until(page, /network: true (\w+)/);
      ok('network: online, the kind where the browser knows it ("other" elsewhere)', !!m, m ? m[0] : 'none');
      await tap(page, 'Battery');
      m = await until(page, /battery: (\S+) (true|false)/);
      ok(kind === 'chromium' ? 'battery: Chromium gives a level' : 'battery: Firefox and Safari have no Battery Status API: -1', !!m && (kind === 'chromium' ? +m[1] >= 0 : +m[1] === -1), m ? m[0] : 'none');
      await tap(page, 'Orientation');
      m = await until(page, /orientation: (true|false)/);
      ok('lockOrientation: answers true or false without a crash (a desktop browser refuses)', !!m, m ? m[0] : 'none');
      await tap(page, 'Authenticate');
      ok('canAuthenticate: false (WebAuthn is not a local owner check)', !!(await until(page, /authenticate: false/)));
      ok('no page error in the whole scene', page.errors.length === 0, page.errors.join('; ').slice(0, 200));
      await ctx.close();
    }
    {
      // the File System Access API where there is one: the app's bytes reach the file the user chose
      const { ctx, page } = await make({ save: true });
      await tap(page, 'Save');
      const m = await until(page, /saved: report\.csv/);
      const [saved, lg] = await Promise.all([page.evaluate(() => window.__saved), log(page)]);
      ok('saveFile: the Save dialog (showSaveFilePicker, stubbed) gets the suggested name and writes the bytes', !!m && lg.some((e) => e[0] === 'picker' && e[1] === 'report.csv') && saved && Buffer.from(saved).toString() === 'a,b\n1,2\n', JSON.stringify(lg));
      await ctx.close();
    }
    {
      // no tap, no dialog: said at once (the app gets "") instead of a chooser that never opens
      const { ctx, page } = await make();
      const live = await page.evaluate(() => !!navigator.userActivation && navigator.userActivation.isActive);
      await page.getByRole('button', { name: 'Pick any', exact: true }).dispatchEvent('click');
      const m = await until(page, /picked: none/, 4000);
      // (Playwright's Firefox starts a page with an activation, so there the page cannot tell it from a tap)
      ok('pickFile: without a tap the browser would refuse; the app gets "" at once', !!m || live, live ? 'this browser says the page is activated without a tap: not exercised' : '');
      await ctx.close();
    }
    {
      const { ctx, page } = await make({ share: false });
      await tap(page, 'Share');
      ok('share: where the browser has none the app is told false', !!(await until(page, /share: false/)));
      await ctx.close();
    }
    {
      // location: asked, then a fix
      const { ctx, page } = await make({ geolocation: { latitude: -6.2, longitude: 106.8, accuracy: 25 } }, ['geolocation']);
      await tap(page, 'Ask location');
      let m = await until(page, /permission location: (\w+)/);
      await tap(page, 'Locate');
      const f = await until(page, /location: (-?[\d.]+),(-?[\d.]+),([\d.]+)/);
      ok('permission + locate: granted, then the coordinates of the set position', !!m && m[1] === 'granted' && !!f && Math.abs(+f[1] + 6.2) < 1e-6 && Math.abs(+f[2] - 106.8) < 1e-6, `${m && m[0]}; ${f && f[0]}`);
      await ctx.close();
    }
    {
      const { ctx, page } = await make({});
      await tap(page, 'Ask location');
      const m = await until(page, /permission location: (\w+)/, 15000);
      await tap(page, 'Locate');
      const f = await until(page, /location: none/);
      ok('permission + locate: refused is "blocked" and locate gives none', !!m && m[1] === 'blocked' && !!f, `${m && m[0]}; ${f && f[0]}`);
      await ctx.close();
    }
    {
      // notifications: asked, shown, cancelled; a later one is not shown (no service worker); a badge
      const { ctx, page } = await make();
      await tap(page, 'Notify');
      ok('notify: before permission nothing is shown, the app gets ""', !!(await until(page, /notify: $/m)) && !(await log(page)).some((e) => e[0] === 'notification'));
      await tap(page, 'Ask notifications');
      const m = await until(page, /permission notifications: (\w+)/);
      await tap(page, 'Notify');
      await tap(page, 'Notify later');
      await tap(page, 'Badge');
      await tap(page, 'Cancel notification');
      await until(page, /notify: t1/);
      await wait(300);
      const lg = await log(page);
      const n = lg.filter((e) => e[0] === 'notification');
      ok('notify: after the permission a Notification is made with title, body and tag; a later one is not; cancel closes it', !!m && m[1] === 'granted' && n.length === 1 && n[0][1] === 'Hello' && n[0][2].body === 'World' && n[0][2].tag === 't1' && lg.some((e) => e[0] === 'close' && e[1] === 'Hello') && !!(await until(page, /notify later: $/m)), JSON.stringify(lg));
      ok('setBadge: the Badging API gets the number', lg.some((e) => e[0] === 'badge' && e[1] === 3), '');
      await ctx.close();
    }
    {
      const { ctx, page } = await make({ answer: 'denied' });
      await tap(page, 'Ask notifications');
      const m = await until(page, /permission notifications: (\w+)/);
      await tap(page, 'Notify');
      const k = await until(page, /notify: $/m);
      ok('notify: refused permission is "blocked" and nothing is shown', !!m && m[1] === 'blocked' && !!k && !(await log(page)).some((e) => e[0] === 'notification'), m ? m[0] : '');
      await ctx.close();
    }
    {
      // the screen kept awake, and taken again when the page is shown after the browser let it go
      const { ctx, page } = await make();
      await tap(page, 'Awake on');
      const m = await until(page, /awake: true/);
      await page.evaluate(() => { window.__locks[0].fire.forEach((f) => f()); Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true }); document.dispatchEvent(new Event('visibilitychange')); });
      await wait(300);
      await tap(page, 'Awake off');
      const k = await until(page, /asleep: true/);
      const lg = await log(page);
      ok('keepScreenOn: requests a screen wake lock, takes it again when the page is shown, releases it', !!m && !!k && lg.filter((e) => e[0] === 'wake').length === 2 && lg.some((e) => e[0] === 'wakeRelease'), JSON.stringify(lg));
      await ctx.close();
    }
    {
      // signing in: the popup goes to the provider, comes back to the callback, the app gets the whole address
      const { ctx, page } = await make();
      await tap(page, 'Sign in');
      const m = await until(page, /signin: (done|failed|cancelled)(.*)/, 10000);
      ok('browserSession: the sign-in window returns the callback address with its query to the app', !!m && m[0] === `signin: done ${base}/services/callback/?code=abc&state=s1`, m ? m[0] : 'no answer');
      await wait(600);
      ok('browserSession: the window is closed afterwards', ctx.pages().length === 1, `${ctx.pages().length} windows`);
      await ctx.close();
    }
    {
      // the window closed by the user is a cancel
      const { ctx, page } = await make();
      await ctx.route('**/fake-provider/**', (r) => r.fulfill({ status: 200, contentType: 'text/html', body: 'sign in' }));
      const [popup] = await Promise.all([page.waitForEvent('popup', { timeout: 8000 }).catch(() => null), tap(page, 'Sign in')]);
      if (popup) { await wait(500); await popup.close(); }
      const m = popup && await until(page, /signin: (done|failed|cancelled)/, 6000);
      ok('browserSession: closing the sign-in window is a cancel', !!m && m[1] === 'cancelled', m ? m[0] : 'no popup');
      await ctx.close();
    }
    {
      // a link in the address opens its screen (the phones' deep link): `?link=` with the app's link
      const ctx = await browser.newContext({ viewport: { width: 420, height: 640 } });
      const page = await ctx.newPage();
      await page.addInitScript(probe);
      await page.goto(`${base}/check/?link=${encodeURIComponent('helpdesk://detail/42')}`);
      await page.waitForFunction(() => window.__frames.length > 0, null, { timeout: 20000 });
      const m = await until(page, /Detail 42/);
      ok('deep link: ?link=helpdesk://detail/42 opens the Detail 42 screen', !!m);
      await ctx.close();
    }
  } finally {
    server.close();
  }
}

// no sound from any scene (WebKit has no such switch)
const SILENT = { chromium: { args: ['--mute-audio'] }, firefox: { firefoxUserPrefs: { 'media.volume_scale': '0.0' } } };

async function main() {
  const server = await serve(root);
  const base = `http://localhost:${server.address().port}`;
  const url = `${base}/check/`;
  for (const name of browsers) {
    const type = playwright[name];
    const browser = await type.launch(SILENT[name]);
    if (only === 'media') {
      try { await mediaScenes({ playwright, name, base, note }); } finally { await browser.close(); }
      continue;
    }
    if (only === 'code') {
      try { await codeScenes({ browser, name, open, url: `${base}/code/`, note }); } finally { await browser.close(); }
      continue;
    }
    if (only === 'a11y') {
      try { await a11y({ browser, name, note, wait, open, diff, read, shot, out, siteUrl: (s) => `${base}/${s}/` }); } finally { await browser.close(); }
      continue;
    }
    try {
      if (flag('--only', '') === 'services') { await services(name, browser); continue; }
      const sizes = [];
      // 1. the first frame, at four pixel densities
      for (const dpr of [1, 2, 1.5]) {
        const { ctx, page } = await open(browser, url, { dpr });
        await compare(name, `first frame, dpr ${dpr}`, page, 420, 640, dpr, []);
        if (dpr === 1) {
          const m = await page.evaluate(() => ({ first: window.__frames[0], mem: window.__mem && window.__mem.buffer.byteLength, errors: 0 }));
          sizes.push(`first frame ${Math.round(m.first)} ms after load, wasm memory ${(m.mem / 1048576).toFixed(1)} MB`);
          note(name, 'no page errors', page.errors.length === 0, page.errors.join(' | '));
        }
        await ctx.close();
      }
      {
        // a phone: touch, 3 pixels to the point
        const { ctx, page } = await open(browser, url, { width: 390, height: 844, dpr: 3, touch: name !== 'firefox' });
        await compare(name, 'phone 390x844, dpr 3', page, 390, 844, 3, []);
        await ctx.close();
      }
      // 2. a click twice on "+": painted again, only what changed
      {
        const { ctx, page } = await open(browser, url, { dpr: 2 });
        await page.mouse.click(...PLUS); await wait(150);
        await page.mouse.click(...PLUS); await wait(400);
        await compare(name, 'two clicks on +', page, 420, 640, 2, [`click:${PLUS}`, `click:${PLUS}`]);
        // idle: nothing is painted while nothing changes
        await page.evaluate(() => { window.__frames.length = 0; });
        await wait(1200);
        const idle = await page.evaluate(() => window.__frames.length);
        note(name, 'idle: no frames painted in 1.2 s', idle === 0, `${idle} frames`);
        await ctx.close();
      }
      // 3. typing: Latin, Arabic through the input method's commit, then Enter does nothing more
      {
        const { ctx, page } = await open(browser, url, { dpr: 2 });
        await page.mouse.click(...FIELD); await wait(200);
        await page.keyboard.type('Ani'); await wait(150);
        await page.keyboard.insertText(' سلام'); await wait(300);
        await compare(name, 'typing Latin and Arabic', page, 420, 640, 2, [`click:${FIELD}`, 'type:Ani', 'type: سلام'], [0, 160, 420, 60]);
        // the caret blinks at 2 Hz and the page stays idle between
        await page.evaluate(() => { window.__frames.length = 0; });
        await wait(2000);
        const blink = await page.evaluate(() => window.__frames.length);
        note(name, 'caret blink only: <= 6 frames in 2 s', blink <= 6, `${blink} frames`);
        // select all, copy, clear, paste
        const mod = process.platform === 'darwin' ? 'Meta' : 'Control';
        await page.keyboard.press(`${mod}+a`); await wait(100);
        await page.keyboard.press(`${mod}+c`); await wait(100);
        await page.keyboard.press('Backspace'); await wait(200);
        const emptied = (await shot(page, `${name}-cleared`));
        await page.keyboard.press(`${mod}+v`); await wait(300);
        const pasted = await shot(page, `${name}-pasted`);
        const d1 = diff(read(emptied), read(pasted), [0, 320, 840, 400]);
        note(name, 'copy, cut and paste in the field', d1.n > 0, `${d1.n} pixels changed on paste`);
        await ctx.close();
      }
      // 4. the wheel scrolls the list
      {
        const { ctx, page } = await open(browser, url, { dpr: 2 });
        await page.evaluate(() => addEventListener('wheel', (e) => { window.__wheel = e.deltaY * (e.deltaMode === 1 ? 16 : 1); }, true));
        await page.mouse.move(...LIST);
        const t = await page.evaluate(() => performance.now());
        await page.mouse.wheel(0, 300);
        await wait(700);
        const lat = await page.evaluate((t0) => window.__frames.find((f) => f > t0) - t0, t);
        const seen = await page.evaluate(() => window.__wheel);
        sizes.push(`scroll: first painted frame ${Math.round(lat)} ms after the wheel`);
        await compare(name, `wheel scroll (the page saw deltaY ${seen})`, page, 420, 640, 2, [`wheel:${LIST},${-seen}`]);
        await ctx.close();
      }
      // 5. resize
      {
        const { ctx, page } = await open(browser, url, { dpr: 2 });
        await page.setViewportSize({ width: 320, height: 480 }); await wait(500);
        await compare(name, 'resize to 320x480', page, 320, 480, 2, []);
        await ctx.close();
      }
      // 6. navigation: a screen opens with its own address; back and forward work
      {
        const { ctx, page } = await open(browser, url, { dpr: 1 });
        await page.mouse.click(...OPEN); await page.mouse.move(5, 600); await wait(600);
        const hash = await page.evaluate(() => location.hash);
        const first = await shot(page, `${name}-detail`);
        await page.goBack(); await page.mouse.move(6, 601); await wait(600);
        const back = await shot(page, `${name}-back`);
        await page.goForward(); await page.mouse.move(5, 600); await wait(600);
        const fwd = await shot(page, `${name}-forward`);
        const hashBack = await page.evaluate(() => location.hash);
        note(name, 'navigation: address, back, forward',
          hash === '#/detail/42' && hashBack === '#/detail/42' && diff(read(first), read(fwd)).n === 0 && diff(read(first), read(back)).n > 1000,
          `address ${hash}, back differs ${diff(read(first), read(back)).n}, forward same ${diff(read(first), read(fwd)).n === 0}`);
        // a deep link opens the screen at once
        const deep = await ctx.newPage();
        await deep.addInitScript(probe);
        await deep.goto(url + '#/detail/42');
        await deep.waitForFunction(() => window.__frames.length > 0);
        await wait(600);
        const deepShot = await shot(deep, `${name}-deep`);
        note(name, 'deep link #/detail/42', diff(read(deepShot), read(first)).n === 0, `${diff(read(deepShot), read(first)).n} pixels differ from the screen opened by tap`);
        await ctx.close();
      }
      // 7. appearance and the screen reader's tree
      {
        const { ctx, page } = await open(browser, url, { dpr: 1 });
        await page.emulateMedia({ colorScheme: 'dark' }); await wait(500);
        const dark = await shot(page, `${name}-dark`);
        const d2 = diff(read(dark), read(reference(420, 640, 1, ['dark:1'])));
        note(name, 'dark mode follows prefers-color-scheme (same as the native dark frame)', d2.n === 0, `${d2.n} pixels differ`);
        const back = [...read(dark).data.subarray(0, 3)]; // (the native frame may be wrong the same way)
        note(name, 'dark mode has a dark background', Math.max(...back) < 60, back.join(','));
        await page.emulateMedia({ colorScheme: 'light', reducedMotion: 'reduce' }); await wait(300);
        await wait(500);
        const tree = await page.evaluate(() => [...document.querySelectorAll('#tree *')].map((e) => `${e.getAttribute('role') || e.tagName.toLowerCase()}:${e.getAttribute('aria-label') || e.textContent}`));
        note(name, 'screen reader tree has the controls', ['button:+', 'button:Open', 'textbox:name'].every((s) => tree.some((t) => t.startsWith(s.split(':')[0]) && t.includes(s.split(':')[1]))), tree.slice(0, 6).join(', '));
        // activating the "+" element of the tree presses the button
        const before = await shot(page, `${name}-tree-before`);
        await page.locator('#tree button[aria-label="+"]').dispatchEvent('click'); await wait(500);
        const after = await shot(page, `${name}-tree-after`);
        note(name, 'activating a tree element presses the button', diff(read(before), read(after)).n > 50, `${diff(read(before), read(after)).n} pixels changed`);
        await ctx.close();
      }
      // 7b. hover and the pointer's shape
      {
        const { ctx, page } = await open(browser, url, { dpr: 1 });
        const shape = () => page.evaluate(() => getComputedStyle(document.getElementById('screen')).cursor);
        await page.mouse.move(...PLUS); await wait(300);
        const onButton = await shape();
        await page.mouse.move(...FIELD); await wait(300);
        const onField = await shape();
        await page.mouse.move(200, 600); await wait(300);
        const away = await shape();
        note(name, 'pointer shapes: hand on a button, I-beam on a field', onButton === 'pointer' && onField === 'text' && away === 'default', `${onButton}, ${onField}, ${away}`);
        await ctx.close();
      }
      // 7c. a finger drags the list and ui's own fling goes on after it lifts (Chromium: touch through the protocol)
      if (name === 'chromium') {
        const { ctx, page } = await open(browser, url, { dpr: 2, touch: true });
        const cdp = await ctx.newCDPSession(page);
        const touch = (type, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x: 200, y }] });
        await touch('touchStart', 560);
        for (let y = 560; y >= 330; y -= 23) { await touch('touchMove', y); await wait(16); }
        // the finger lifts at once: ui's fling takes the speed of the last 100 ms
        await page.evaluate(() => { window.__frames.length = 0; });
        await touch('touchEnd', 0);
        const lifted = await shot(page, 'chromium-touch-lifted');
        await wait(1200);
        const after = await shot(page, 'chromium-touch-after');
        const frames = await page.evaluate(() => window.__frames.length);
        note(name, 'touch drag, then the fling goes on after the finger lifts', frames >= 5 && diff(read(lifted), read(after)).n > 1000, `${frames} frames after lifting, ${diff(read(lifted), read(after)).n} pixels moved`);
        await ctx.close();
      }
      // 8. input method composition (Chromium: through the protocol)
      if (name === 'chromium') {
        const { ctx, page } = await open(browser, url, { dpr: 2 });
        await page.mouse.click(...FIELD); await wait(200);
        const cdp = await ctx.newCDPSession(page);
        await cdp.send('Input.imeSetComposition', { text: 'にほん', selectionStart: 3, selectionEnd: 3 }); await wait(300);
        const during = await shot(page, 'chromium-ime-composing');
        await cdp.send('Input.insertText', { text: '日本' }); await wait(300);
        const after = await shot(page, 'chromium-ime-committed');
        note(name, 'input method: composition then commit', diff(read(during), read(after)).n > 0, 'see chromium-ime-*.png');
        await ctx.close();
      }
      // 9. every platform call of the public API answers and none stops the app
      if (apiSite) {
        // a red square the app fetches as a picture from its URL
        const png = new PNG({ width: 64, height: 64 });
        for (let i = 0; i < 64 * 64; i++) png.data.set([255, 0, 0, 255], i * 4);
        fs.writeFileSync(path.join(apiSite, 'pic.png'), PNG.sync.write(png));
        const api = await serve(apiSite, port(8199));
        const { ctx, page } = await open(browser, `http://localhost:${port(8199)}/`, { dpr: 1 });
        await wait(2500);
        const img = read(await shot(page, `${name}-api`));
        let red = 0;
        for (let i = 0; i < img.data.length; i += 4) if (img.data[i] > 240 && img.data[i + 1] < 20 && img.data[i + 2] < 20) red++;
        note(name, 'a picture from a URL is fetched and shown', red > 3000, `${red} red pixels (of 4096)`);
        note(name, 'the page title is the one ui.window set', (await page.title()) === 'API', await page.title());
        const lines = await page.evaluate(() => [...document.querySelectorAll('#tree *')].map((e) => e.textContent));
        const want = ['copyText: true', 'haptic:', 'share:', 'deviceInfo: web', 'network: true', 'assetBytes: true', 'dataFolder: true', 'storage: v', 'secureStorage:', 'camera: made', 'notify: asked', 'pickers and location: asked'];
        const missing = want.filter((w) => !lines.some((l) => l.startsWith(w)));
        note(name, 'public API calls answer and none crashes', missing.length === 0 && page.errors.filter((e) => !/vibrate/.test(e)).length === 0, missing.length ? `missing: ${missing.join(', ')}` : `${lines.length} answers`);
        // the size class follows the browser window: one pane under 840 points, two from there
        const panes = () => page.evaluate(() => [...document.querySelectorAll('#tree *')].map((e) => e.textContent).filter((t) => /pane$/.test(t)).join('|'));
        const narrow = await panes();
        await page.setViewportSize({ width: 900, height: 640 }); await wait(800);
        const wide = await panes();
        note(name, 'twoPane: one pane at 420 wide, two at 900 (a browser resize)', narrow === 'First pane' && wide === 'First pane|Second pane', `${narrow} -> ${wide}`);
        await ctx.close();
        api.close();
      }
      // 11. storage that lasts: what an app writes is there after a reload and after the tab is closed
      if (has('storage')) {
        const text = (page) => page.evaluate(() => [...document.querySelectorAll('#tree *')].map((e) => e.textContent).filter((t) => /^(storage|file|big|cache|status|ticks):/.test(t)).join(' | '));
        const press = async (page, label) => { await page.getByRole('button', { name: label, exact: true }).dispatchEvent('click'); };
        const ctx = await browser.newContext({ viewport: { width: 420, height: 640 } });
        const page = await ctx.newPage();
        await page.addInitScript(probe);
        await page.goto(`${base}/storage/`); await wait(1500);
        const fresh = await text(page);
        await press(page, 'Save'); await wait(500);
        await press(page, 'Cache'); await wait(500);
        // a write of 5 MB: the frames around its flush to the database
        const t0 = await page.evaluate(() => performance.now());
        await press(page, 'Save 5 MB');
        await page.waitForFunction(() => /saved big/.test(document.querySelector('#tree').textContent), null, { timeout: 30000 });
        const made = await page.evaluate(() => performance.now());
        await page.evaluate(() => { window.__frames.length = 0; });
        await wait(2500); // the flush goes out as soon as the app waits for its next frame
        const gaps = await page.evaluate(() => { const f = window.__frames; let m = 0; for (let i = 1; i < f.length; i++) m = Math.max(m, f[i] - f[i - 1]); return [f.length, Math.round(m)]; });
        sizes.push(`5 MB write: the app made and wrote it in ${Math.round(made - t0)} ms; in the 2.5 s after, ${gaps[0]} frames, the longest gap ${gaps[1]} ms`);
        note(name, 'a 5 MB write does not stop the frames (no gap over 200 ms while it is flushed)', gaps[1] < 200 && gaps[0] > 20, `${gaps[0]} frames, longest gap ${gaps[1]} ms`);
        await page.reload();
        // the app shows what it kept once it has started and read it: wait for that, up to 10 s (a loaded
        // machine or a slow first frame is not a lost file; a lost file still fails here)
        let after = '';
        for (let w = 0; w < 10000; w += 250) { await wait(250); after = await text(page).catch(() => ''); if (/storage: hello/.test(after) && /big: 5242880/.test(after)) break; }
        note(name, 'storage, a file, a 5 MB file and a cache file are there after a reload', /storage: hello/.test(after) && /file: file-hello/.test(after) && /big: 5242880/.test(after) && /cache: 100000/.test(after), `${fresh.slice(0, 60)} -> ${after.slice(0, 90)}`);
        await page.close();
        const again = await ctx.newPage();
        await again.goto(`${base}/storage/`);
        // the app shows what it kept once it has started (see above: wait for the app, not for a clock)
        const shown = async (pg) => { let t = ''; for (let w = 0; w < 10000; w += 250) { await wait(250); t = await text(pg).catch(() => ''); if (/storage: /.test(t)) break; } return t; };
        note(name, 'and after the tab was closed and opened again', /storage: hello/.test(await shown(again)), '');
        // another app on the same origin has its own files
        const other = await ctx.newPage();
        await other.goto(`${base}/storage2/`);
        const seen = await shown(other);
        note(name, 'a second app on the same origin sees none of it', /storage: none/.test(seen) && /file: none/.test(seen) && /big: -1/.test(seen), seen.slice(0, 60));
        // storage that refuses (a private window, a full disk): the app runs and says the write failed
        const refused = await browser.newContext({ viewport: { width: 420, height: 640 } });
        const rp = await refused.newPage();
        await rp.addInitScript(() => { Object.defineProperty(window, 'indexedDB', { get() { throw new DOMException('refused', 'SecurityError'); } }); });
        await rp.goto(`${base}/storage/`); await wait(1500);
        await press(rp, 'Save'); await wait(800);
        const t1 = await text(rp);
        await wait(500);
        const t2 = await text(rp);
        const tick = (t) => +(/ticks: (\d+)/.exec(t) || [0, 0])[1];
        note(name, 'storage refused: the app keeps running and says the write failed', /status: failed/.test(t1) && tick(t2) > tick(t1), `${t1.slice(0, 120)}`);
        await refused.close();
        await ctx.close();
      }
      // 11b. how long the first frame takes with 0, 1 and 20 MB kept (everything is read before the app starts)
      if (has('storage')) {
        const firsts = [];
        for (const mb of [0, 1, 20]) {
          const ctx = await browser.newContext({ viewport: { width: 420, height: 640 } });
          const seed = await ctx.newPage();
          await seed.goto(`${base}/storage/`); await wait(1000);
          await seed.evaluate(async (mb) => {
            const db = await new Promise((ok) => { const r = indexedDB.open('suraes:storage@/storage/'); r.onsuccess = () => ok(r.result); });
            const tx = db.transaction(['meta', 'chunks'], 'readwrite');
            const p = '/home/.local/share/pad.bin', size = mb << 20, CH = 65536;
            if (mb) tx.objectStore('meta').put({ path: p, dir: false, size, t: Date.now() });
            for (let i = 0; mb && i * CH < size; i++) tx.objectStore('chunks').put(new Uint8Array(Math.min(CH, size - i * CH)), [p, i]);
            await new Promise((ok) => { tx.oncomplete = ok; });
            db.close();
          }, mb);
          await seed.close();
          const page = await ctx.newPage();
          await page.addInitScript(probe);
          await page.goto(`${base}/storage/`);
          await page.waitForFunction(() => window.__frames.length > 0, null, { timeout: 30000 });
          firsts.push(`${mb} MB: ${Math.round(await page.evaluate(() => window.__frames[0]))} ms`);
          await ctx.close();
        }
        sizes.push(`first frame with data kept: ${firsts.join(', ')}`);
      }
      // 12. the network from an app: the answers, an error, a stream, and frames while a request waits
      if (has('net') && process.env.WEB_NET !== '0') {
        const ns = await netServer(port(8210));
        const text = (page) => page.evaluate(() => [...document.querySelectorAll('#tree *')].map((e) => e.textContent).filter((t) => /^(status|line|ticks):/.test(t)).join(' | '));
        const press = async (page, label) => { await page.getByRole('button', { name: label, exact: true }).dispatchEvent('click'); };
        const { ctx, page } = await open(browser, `${base}/net/`, { dpr: 1, height: 760 });
        const status = async (label, wantRe, ms = 1200) => {
          await press(page, label); await wait(ms);
          const t = await text(page);
          const m = /status: (.*?) \| ticks/.exec(t);
          note(name, `network: ${label}`, !!m && wantRe.test(m[1]), m ? m[1].slice(0, 110) : t.slice(0, 110));
        };
        await status('Get', /^200 24 yes \{"hello":"world","n":42\}$/);
        await status('Post', /^200 .*"method":"POST".*"type":"application\/json".*"test":"yes".*"cookie":"".*"body":"\{\\"a\\":1\}"/);
        await status('Error status', /^503 false \{"error":"on purpose"\}$/);
        await status('Redirect', /^200 \{"hello":"world","n":42\}$/);
        await status('No CORS', new RegExp(`^error: GET http://localhost:${port(8210)}/nocors: network error .*CORS`));
        await status('Nothing there', /^error: GET http:\/\/localhost:9\/: network error/);
        // a stream: the lines of the event stream come one by one to the app's function
        await press(page, 'Stream'); await wait(2500);
        const streamed = await text(page);
        const nlines = (streamed.match(/line: /g) || []).length;
        note(name, 'network: an event stream is read piece by piece (6 lines)', /status: streamed/.test(streamed) && nlines === 6 && /\{"i":4\}/.test(streamed) && /DONE/.test(streamed), `${nlines} lines`);
        // a slow answer: the screen keeps moving while the app waits
        await press(page, 'Slow'); await wait(300);
        await page.evaluate(() => { window.__frames.length = 0; });
        await wait(1200);
        const during = await page.evaluate(() => window.__frames.length);
        const waiting = /status: waiting/.test(await text(page));
        await wait(1500);
        const done = /status: 200 \{"slow":true\}/.test(await text(page));
        sizes.push(`a slow request: ${during} frames in 1.2 s while it waited`);
        note(name, 'network: frames keep coming while a request waits (an animation moves), and the answer comes', waiting && during >= 12 && done, `${during} frames in 1.2 s`);
        // offline: a visible error
        await ctx.setOffline(true);
        await status('Get', new RegExp(`^error: GET http://localhost:${port(8210)}/json: network error`));
        await ctx.setOffline(false);
        note(name, 'network: the server saw no cookie and the requests it should have', ns.log.includes('POST /echo') && ns.log.filter((l) => l === 'GET /json').length >= 1, ns.log.length + ' requests');
        await ctx.close();
        ns.close();
      }
      // 14. WebSocket from an app: the websocket package's client over the page's own WebSocket
      if (has('ws') && process.env.WEB_NET !== '0') {
        const ns = await netServer(port(8210));
        const wss = await wsServer(port(8220));
        const { ctx, page } = await open(browser, `${base}/ws/`, { dpr: 1, height: 900 });
        const read = () => page.evaluate(() => [...document.querySelectorAll('#tree *')].map((e) => e.textContent).filter((t) => /^(status|ticks|a:|b:)/.test(t)).join(' | '));
        const press = async (label, ms = 600) => { await page.getByRole('button', { name: label, exact: true }).dispatchEvent('click'); await wait(ms); return read(); };
        const has = (t, re) => re.test(t);
        // presses and waits (the connection jobs run one after the other) until the page shows `re`
        const pressUntil = async (label, re, max = 12000) => { await page.getByRole('button', { name: label, exact: true }).dispatchEvent('click'); let r = await read(); for (let w = 0; w < max && !re.test(r); w += 200) { await wait(200); r = await read(); } return r; };
        let t = await press('Connect');
        note(name, 'websocket: connect', has(t, /status: connected a/), '');
        await press('Send text'); await press('Send emoji');
        t = await press('Send 1 MB', 1500);
        note(name, 'websocket: text, text with emoji and a 1 MB binary message come back whole', has(t, /a: hello/) && has(t, /a: héllo 😀 世界/) && has(t, /a: binary 1048576/), t.slice(0, 120));
        t = await press('Ping');
        note(name, 'websocket: a ping is refused with a clear text', has(t, /status: ping: websocket: protocol error: a browser cannot send a ping/), t.slice(0, 110));
        await press('Connect b'); await press('Send b'); t = await press('Send text');
        note(name, 'websocket: two sockets are open at once and each gets its own messages', has(t, /b: from b/) && (t.match(/a: hello/g) || []).length === 2, t.slice(0, 150));
        t = await press('Http', 900);
        const httpOk = has(t, /status: http: 200/);
        t = await press('Send b');
        note(name, 'websocket: an HTTP request while sockets are open, and they go on', httpOk && (t.match(/b: from b/g) || []).length === 2, `${httpOk}`);
        await page.evaluate(() => { window.__frames.length = 0; });
        await press('Stream', 900);
        const frames = await page.evaluate(() => window.__frames.length);
        t = await read();
        note(name, 'websocket: messages arrive while the screen moves (12 ticks, frames keep coming)', has(t, /a: tick 11/) && frames >= 12, `${frames} frames in 0.9 s`);
        t = await press('Server close', 900);
        note(name, 'websocket: the server closes with a code and a reason, the app shows them', has(t, /status: a closed 4001 bye/), t.slice(0, 80));
        await pressUntil('Connect', /status: connected a/); t = await pressUntil('Close', /status: a closed 1000/);
        note(name, 'websocket: the client closes with a code and a reason', has(t, /status: a closed 1000 done/), t.slice(0, 80));
        await pressUntil('Connect', /status: connected a/); t = await press('Bad close');
        note(name, 'websocket: a close code a browser cannot send is refused with a clear text', has(t, /status: close: websocket: protocol error: a browser sends only the close code 1000 or 3000 to 4999, not 1001/), t.slice(0, 120));
        t = await pressUntil('Refused', new RegExp(`status: error: websocket: cannot connect: localhost:${port(8220)}: `));
        note(name, 'websocket: a refused handshake is an error the app shows', has(t, new RegExp(`status: error: websocket: cannot connect: localhost:${port(8220)}: `)), t.slice(0, 120));
        t = await pressUntil('No server', /status: error: websocket: cannot connect: localhost:9: /);
        note(name, 'websocket: no server is an error the app shows', has(t, /status: error: websocket: cannot connect: localhost:9: /), t.slice(0, 120));
        t = await pressUntil('Headers', /a browser cannot set headers/);
        note(name, 'websocket: handshake headers are refused with a clear text', has(t, /a browser cannot set headers on a WebSocket handshake/), t.slice(0, 120));
        t = await pressUntil('Subprotocol', /status: subprotocol: chat/);
        note(name, 'websocket: a subprotocol is offered and chosen', has(t, /status: subprotocol: chat/) && wss.log.some((l) => l === '/sub chat'), t.slice(0, 60));
        t = await pressUntil('Live', /status: live: opened 1/);
        const liveOpen = has(t, /status: live: opened 1/);
        t = await pressUntil('Live send', /got over live/);
        note(name, 'websocket: a reconnecting connection (Live) opens in a task of its own and messages go both ways', liveOpen && has(t, /status: live: opened 1, got over live/), t.slice(0, 70));
        await page.evaluate(() => { window.__frames.length = 0; });
        t = await pressUntil('Live drop', /status: live: opened 2/);
        const liveFrames = await page.evaluate(() => window.__frames.length);
        note(name, 'websocket: Live connects again after the server drops it, frames coming meanwhile', has(t, /status: live: opened 2/) && liveFrames >= 5, `${t.slice(0, 40)}; ${liveFrames} frames`);
        t = await pressUntil('Live send', /opened 2, got over live/);
        note(name, 'websocket: Live sends and receives on the new connection', has(t, /status: live: opened 2, got over live/), t.slice(0, 70));
        t = await pressUntil('Live close', /status: live: closed after 2/);
        note(name, 'websocket: Live closes when asked', has(t, /status: live: closed after 2/), t.slice(0, 70));
        await ctx.close();
        wss.close(); ns.close();
        for (const s of wss.sockets) s.destroy();
      }
      // 13. a real client package (openai) reads a chat stream from the fake endpoint, the screen moving meanwhile
      if (has('ai') && process.env.WEB_NET !== '0') {
        const ns = await netServer(port(8210));
        const { ctx, page } = await open(browser, `${base}/ai/`, { dpr: 1, height: 300 });
        await page.getByRole('button', { name: 'Ask', exact: true }).dispatchEvent('click');
        await wait(300);
        await page.evaluate(() => { window.__frames.length = 0; });
        await wait(1500);
        const moving = await page.evaluate(() => window.__frames.length);
        const answer = await page.evaluate(() => [...document.querySelectorAll('#tree *')].map((e) => e.textContent).find((t) => /^answer:/.test(t)) || '');
        note(name, 'the openai package reads a streamed chat answer in the browser, frames moving meanwhile', /Hello from the fake model \(5 chunks\)/.test(answer) && moving >= 8, `${answer}; ${moving} frames in 1.5 s`);
        await ctx.close();
        ns.close();
      }
      // 14. the device services (ui/src/files.sur, geo.sur, notify.sur ... in a page): see services() below
      if (has('services')) await services(name, browser);
      // 9b. accessibility: the browser's own tree, axe-core, the keyboard, dialogs, live regions, a long list, preferences
      if (has('a11y')) {
        await a11y({ browser, name, note, wait, open, diff, read, shot, out, siteUrl: (s) => `${base}/${s}/` });
      }
      // media: sound, video, recording and the camera (media-check.mjs; its own browser, started with a fake microphone and camera)
      if (has('code')) await codeScenes({ browser, name, open, url: `${base}/code/`, note });
      if (has('media')) await mediaScenes({ playwright, name, base, note });
      // 15. SQLite in a page (the sqlite package, SQLite linked into the program): a database file in the data folder
      if (has('sqlite')) {
        const text = (page) => page.evaluate(() => [...document.querySelectorAll('#tree *')].map((e) => e.textContent).filter((t) => /^(opened|open failed|added|committed|tx failed|rows|latest|ticks|left open|big|queried|query failed|check|closed|add failed|idle)/.test(t)).join(' | '));
        const press = async (page, label) => { await page.getByRole('button', { name: label, exact: true }).dispatchEvent('click'); };
        const until = async (page, re, max = 15000) => { let t = ''; for (let w = 0; w < max; w += 200) { t = await text(page).catch(() => ''); if (re.test(t)) return t; await wait(200); } return t; };
        const ctx = await browser.newContext({ viewport: { width: 420, height: 760 } });
        const page = await ctx.newPage();
        const errors = [];
        page.on('pageerror', (e) => errors.push(e.message));
        await page.addInitScript(probe);
        await page.goto(`${base}/sqlite/`);
        let t = await until(page, /opened 3\.55/);
        note(name, 'sqlite: the database opens in the page (SQLite 3.55 linked into the program)', /opened 3\.55/.test(t) && /rows: 0/.test(t), t.slice(0, 80));
        await press(page, 'Add'); await wait(200); await press(page, 'Add'); await wait(200); await press(page, 'Commit three');
        t = await until(page, /rows: 5/);
        note(name, 'sqlite: rows are added and a transaction commits', /rows: 5/.test(t) && /latest: tx 2/.test(t), t.slice(0, 100));
        await press(page, 'Check');
        t = await until(page, /check ok/);
        note(name, 'sqlite: integrity_check is ok, journal mode delete', /check ok 5 delete/.test(t), t.slice(0, 100));
        await page.reload();
        t = await until(page, /rows: 5/);
        note(name, 'sqlite: what was committed is there after a reload', /rows: 5/.test(t) && /latest: tx 2/.test(t), t.slice(0, 100));
        // a transaction left open, the tab closed in the middle of it
        await press(page, 'Leave open');
        t = await until(page, /left open/);
        await wait(1200);
        // what the browser has now: the database and its journal (SQLite wrote pages to the file before it committed)
        const kept = await page.evaluate(async () => { const db = await new Promise((ok) => { const r = indexedDB.open('suraes:sqlite@/sqlite/'); r.onsuccess = () => ok(r.result); }); const keys = await new Promise((ok) => { const r = db.transaction('meta').objectStore('meta').getAllKeys(); r.onsuccess = () => ok(r.result); }); db.close(); return keys.filter((k) => /notes\.db/.test(k)); });
        await page.close();
        const again = await ctx.newPage();
        await again.addInitScript(probe);
        await again.goto(`${base}/sqlite/`);
        t = await until(again, /opened 3\.55/);
        await press(again, 'Check');
        t = await until(again, /check /);
        note(name, 'sqlite: a tab closed in the middle of a transaction: the database is not corrupt and the rows are the committed ones', /check ok 5 delete/.test(t) && /rows: 5/.test(t) && kept.some((k) => /-journal$/.test(k)), `${t.slice(0, 90)}; kept: ${kept.map((k) => k.replace(/.*\//, '')).join(', ')}`);
        // two tabs: the second is refused with a message, and gets in after the first is gone
        const second = await ctx.newPage();
        await second.goto(`${base}/sqlite/`);
        t = await until(second, /open failed/);
        note(name, 'sqlite: a second tab of the app is refused with a clear message, the first goes on', /open failed: .*another tab/.test(t) && /rows: 5/.test(await text(again)), t.slice(0, 120));
        await second.close();
        await press(again, 'Close'); await wait(300);
        const third = await ctx.newPage();
        await third.addInitScript(probe);
        await third.goto(`${base}/sqlite/`);
        t = await until(third, /opened 3\.55/);
        note(name, 'sqlite: after the first tab closed its database, another tab can open it', /opened 3\.55/.test(t) && /rows: 5/.test(t), t.slice(0, 100));
        await again.close();
        // about 4 MB in one transaction: frames around it, then after a reload it is all there
        await third.evaluate(() => { window.__frames = []; });
        const b0 = await third.evaluate(() => performance.now());
        await press(third, 'Big');
        t = await until(third, /big done/, 30000);
        const b1 = await third.evaluate(() => performance.now());
        await third.evaluate(() => { window.__frames.length = 0; });
        await wait(2500);
        const gaps = await third.evaluate(() => { const f = window.__frames; let m = 0; for (let i = 1; i < f.length; i++) m = Math.max(m, f[i] - f[i - 1]); return [f.length, Math.round(m)]; });
        sizes.push(`sqlite 4 MB transaction: ${Math.round(b1 - b0)} ms to commit (the program waits for the flush); in the 2.5 s after, ${gaps[0]} frames, the longest gap ${gaps[1]} ms`);
        note(name, 'sqlite: a 4 MB transaction commits and the frames go on after it (no gap over 200 ms)', /big done/.test(t) && gaps[1] < 200 && gaps[0] > 20, `${gaps[0]} frames, longest gap ${gaps[1]} ms`);
        // a query in a task while the screen paints
        const tk = (s) => +(/ticks: (\d+)/.exec(s) || [0, 0])[1];
        const before = tk(await text(third));
        await press(third, 'Query in task');
        t = await until(third, /queried \d+/);
        note(name, 'sqlite: queries in a task (ui.background) while the screen goes on', /queried 160000000/.test(t) && tk(t) > before, `${before} -> ${tk(t)} ticks; ${t.slice(0, 60)}`);
        await third.reload();
        t = await until(third, /opened 3\.55/);
        await press(third, 'Check');
        t = await until(third, /check /);
        note(name, 'sqlite: after the big transaction and a reload the database is whole', /check ok 5 delete/.test(t), t.slice(0, 80));
        note(name, 'sqlite: no error in the page', errors.length === 0, errors.join(' | ').slice(0, 120));
        await ctx.close();
      }
      // 10. a browser without JavaScript Promise Integration gets a message, not a blank canvas
      {
        const ctx = await browser.newContext({ viewport: { width: 420, height: 300 } });
        const page = await ctx.newPage();
        await page.addInitScript(() => { delete WebAssembly.Suspending; delete WebAssembly.promising; });
        await page.goto(url);
        await wait(800);
        const said = await page.evaluate(() => document.querySelector('pre')?.textContent || '');
        note(name, 'no JSPI: a plain message in the page', /Promise Integration/.test(said), said.slice(0, 60));
        await ctx.close();
      }
      console.log(`      ${name}: ${sizes.join('; ')}`);
    } finally {
      await browser.close();
    }
  }
  server.close();
  const failed = results.filter((r) => !r.ok);
  console.log(`\n${results.length - failed.length} of ${results.length} checks passed`);
  process.exit(failed.length ? 1 : 0);
}
main();
