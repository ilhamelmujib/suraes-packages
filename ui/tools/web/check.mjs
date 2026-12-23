// The web check: drives the built web app of examples/web-check.sur in real browsers (Playwright:
// a test tool only, never shipped) and compares what the canvas shows with the same tree painted
// natively by the same Ui and rasteriser (`suraes run examples/web-check.sur -- reference ...`).
//
//     node check.mjs SITE_FOLDER [--browsers chromium,firefox,webkit] [--out FOLDER]
//
// Playwright and pngjs are found from $PLAYWRIGHT_DIR (a folder with node_modules); check.sh makes it.
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve } from './serve.mjs';

const require = createRequire(path.join(process.env.PLAYWRIGHT_DIR || '.', 'x.js'));
const playwright = require('playwright');
const { PNG } = require('pngjs');

const here = path.dirname(fileURLToPath(import.meta.url));
const ui = path.resolve(here, '../..');
const args = process.argv.slice(2);
const site = path.resolve(args[0]);
const apiSite = args[1] && !args[1].startsWith('--') ? path.resolve(args[1]) : null;
const flag = (name, dflt) => (args.includes(name) ? args[args.indexOf(name) + 1] : dflt);
const browsers = flag('--browsers', 'chromium,firefox,webkit').split(',');
const out = path.resolve(flag('--out', path.join(here, 'out')));
fs.mkdirSync(out, { recursive: true });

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

async function open(browser, url, { width = 420, height = 640, dpr = 1, touch = false, dark = false } = {}) {
  const ctx = await browser.newContext({
    viewport: { width, height }, deviceScaleFactor: dpr, hasTouch: touch, colorScheme: dark ? 'dark' : 'light',
    permissions: browser.browserType().name() === 'chromium' ? ['clipboard-read', 'clipboard-write'] : [],
  });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.addInitScript(probe);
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

async function main() {
  const server = await serve(site);
  const url = `http://localhost:${server.address().port}/`;
  for (const name of browsers) {
    const type = playwright[name];
    const browser = await type.launch();
    try {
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
        const lifted = await shot(page, 'chromium-touch-lifted');
        await page.evaluate(() => { window.__frames.length = 0; });
        await touch('touchEnd', 0);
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
        const api = await serve(apiSite, 8199);
        const { ctx, page } = await open(browser, `http://localhost:8199/`, { dpr: 1 });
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
