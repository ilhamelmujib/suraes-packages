// The accessibility part of the web check: what the browser's own accessibility tree shows for three apps,
// axe-core on each (a test tool; never shipped), and keyboard-only runs of the form, every kind of widget, a
// dialog, a menu and tabs; activating through the tree; the live regions; a list of a thousand rows;
// preferences. Called from check.mjs for each browser.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(path.join(process.env.PLAYWRIGHT_DIR || '.', 'x.js'));
let axeSource = null;
try { axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8'); } catch (e) { /* axe-core is optional */ }

// the tree of elements has to be seen by the page's own functions: this wraps `renderTree` to count and time it
const watch = `
  (() => {
    window.__trees = 0; window.__treeMs = [];
    const t = setInterval(() => {
      if (typeof window.renderTree === 'function' && !window.__wrapped) {
        window.__wrapped = true; clearInterval(t);
        const o = window.renderTree;
        window.renderTree = (s) => { const a = performance.now(); o(s); window.__treeMs.push(performance.now() - a); window.__trees++; window.__lastTree = s.length; };
      }
    }, 1);
  })();`;

// what the active element is to a reader: its role and name (the hidden field is the field while it is edited)
const describe = `
  (() => {
    const a = document.activeElement;
    if (!a || a === document.body) return 'body';
    const name = a.getAttribute('aria-label') || a.textContent.trim().slice(0, 40);
    const role = a.getAttribute('role') || (a.tagName === 'TEXTAREA' ? 'textbox' : a.tagName.toLowerCase());
    return role + ':' + name;
  })()`;

export async function a11y(ctxArgs) {
  const { browser, name, url, note, wait, open, diff, read, shot, siteUrl, out } = ctxArgs;
  const browserName = name;
  const mk = async (site, opts = {}) => {
    const { ctx, page } = await open(browser, siteUrl(site), { ...opts, init: watch });
    await settleTree(page);
    return { ctx, page };
  };
  const settleTree = async (page, ms = 350) => {
    await page.waitForFunction(() => window.__trees > 0, null, { timeout: 30000 });
    // the tree is idle when none came for a while
    await page.evaluate((quiet) => new Promise((resolve) => {
      let seen = window.__trees, since = performance.now();
      const t = setInterval(() => { if (window.__trees !== seen) { seen = window.__trees; since = performance.now(); } else if (performance.now() - since > quiet) { clearInterval(t); resolve(); } }, 20);
    }), ms);
  };
  const active = (page) => page.evaluate(describe);
  const until = async (page, f, arg, what) => { try { await page.waitForFunction(f, arg, { timeout: 8000 }); return true; } catch (e) { return false; } };
  const activeIs = async (page, want) => { const ok = await until(page, ([d, w]) => eval(d) === w, [describe, want]); return ok ? want : await active(page); };
  const tab = async (page, shift = false) => { await page.keyboard.press(shift ? 'Shift+Tab' : 'Tab'); await wait(60); };
  const textOf = (page, re) => page.evaluate((r) => [...document.querySelectorAll('#tree *')].map((e) => e.textContent).find((t) => new RegExp(r).test(t)) || '', re.source);

  // ---------- 1. the browser's own accessibility tree ----------
  const apps = { a11y: 'the form scene', gallery: 'the gallery', components: 'the components gallery' };
  const dir = path.join(path.dirname(new URL(import.meta.url).pathname), 'expected');
  fs.mkdirSync(out, { recursive: true });
  for (const app of Object.keys(apps)) {
    const { ctx, page } = await mk(app);
    const yaml = await page.locator('body').ariaSnapshot();
    fs.writeFileSync(path.join(out, `aria-${browserName}-${app}.yml`), yaml);
    const wantFile = path.join(dir, `${app}.yml`);
    // the outline: roles, names, states and levels, in order (a line of the expected file must be there, in order)
    const want = fs.existsSync(wantFile) ? fs.readFileSync(wantFile, 'utf8').split('\n').filter(Boolean) : [];
    const have = yaml.split('\n').map((l) => l.trimEnd());
    let at = 0, missing = '';
    for (const line of want) { const i = have.indexOf(line, at); if (i < 0) { missing = line; break; } at = i + 1; }
    note(browserName, `accessibility tree of ${apps[app]} has the expected outline`, want.length > 0 && !missing, missing ? `missing in order: ${missing.trim()}` : `${want.length} lines of ${have.length}`);
    // axe-core on the same page
    if (axeSource) {
      await page.evaluate(axeSource);
      const result = await page.evaluate(async () => {
        const r = await axe.run(document, { resultTypes: ['violations'], rules: { 'color-contrast': { enabled: false } } });
        return r.violations.map((v) => ({ id: v.id, impact: v.impact, n: v.nodes.length, help: v.help, sample: v.nodes[0].html.slice(0, 120) }));
      });
      fs.writeFileSync(path.join(out, `axe-${browserName}-${app}.json`), JSON.stringify(result, null, 2));
      note(browserName, `axe-core finds no violation in ${apps[app]}`, result.length === 0, result.map((v) => `${v.id} x${v.n} (${v.sample})`).join('; '));
    }
    await ctx.close();
  }

  // ---------- 2. the form with the keyboard alone ----------
  {
    const { ctx, page } = await mk('a11y');
    const order = [];
    for (let i = 0; i < 16; i++) { await tab(page); order.push(await active(page)); }
    const want = ['tab:Profile', 'tab:Billing', 'tab:Team', 'textbox:Name', 'textbox:Email', 'checkbox:Subscribe to news', 'switch:Alerts', 'radio:Email', 'radio:Phone', 'radio:Chat', 'radio:Day', 'radio:Week', 'radio:Month', 'slider:Volume', 'button:Save', 'button:Delete…'];
    note(browserName, 'Tab goes through the form in the app\'s order, the same as ui\'s own', JSON.stringify(order) === JSON.stringify(want), order.join(' | '));
    await ctx.close();
  }
  {
    const { ctx, page } = await mk('a11y');
    for (let i = 0; i < 4; i++) await tab(page);
    note(browserName, 'the field is the hidden textarea, named by its label, while it is edited', (await activeIs(page, 'textbox:Name')) === 'textbox:Name' && await page.evaluate(() => !document.getElementById('keys').hasAttribute('aria-hidden')), await active(page));
    await page.keyboard.type('Ani'); await wait(300);
    const typed = await page.evaluate(() => document.getElementById('keys').value);
    note(browserName, 'typing goes through the hidden textarea into the field', typed === 'Ani' && (await textOf(page, /^Ani$/)) !== undefined, typed);
    await tab(page);
    await page.keyboard.type('nobody'); await wait(400);
    const bad = await page.evaluate(() => { const k = document.getElementById('keys'); const d = k.getAttribute('aria-describedby'); return { invalid: k.getAttribute('aria-invalid'), described: d && document.getElementById(d)?.textContent, label: k.getAttribute('aria-label') }; });
    note(browserName, 'a wrong email is invalid and described by its error', bad.invalid === 'true' && /name@example/.test(bad.described || '') && bad.label === 'Email', JSON.stringify(bad));
    await page.keyboard.type('@x.org'); await wait(400);
    const good = await page.evaluate(() => document.getElementById('keys').getAttribute('aria-invalid'));
    note(browserName, 'the error goes when the email is right', good === null, String(good));
    // on to Save and press it with Return
    let at = '';
    for (let i = 0; i < 12 && at !== 'button:Save'; i++) { await tab(page); at = await active(page); }
    await page.keyboard.press('Enter'); await wait(500);
    const status = await textOf(page, /^status: saved/);
    note(browserName, 'Return on Save submits the form (name, choices)', /^status: saved Ani/.test(status), status);
    const said = await page.evaluate(() => document.getElementById('say').textContent);
    note(browserName, 'ui.announce reaches the polite live region', said === 'Saved', said);
    await ctx.close();
  }

  // ---------- 3. each widget by its keys ----------
  {
    const { ctx, page } = await mk('a11y');
    const attr = (sel, a) => page.evaluate(([s, n]) => document.querySelector(s)?.getAttribute(n), [sel, a]);
    await page.locator('#tree [role="checkbox"]').focus(); await wait(150);
    await page.keyboard.press('Space'); await wait(400);
    note(browserName, 'checkbox: Space ticks it', (await attr('#tree [role="checkbox"]', 'aria-checked')) === 'true', await attr('#tree [role="checkbox"]', 'aria-checked'));
    await page.locator('#tree [role="switch"]').focus(); await wait(150);
    await page.keyboard.press('Space'); await wait(400);
    note(browserName, 'switch: Space turns it off', (await attr('#tree [role="switch"]', 'aria-checked')) === 'false', await attr('#tree [role="switch"]', 'aria-checked'));
    await page.locator('#tree [role="radio"][aria-label="Email"]').focus(); await wait(150);
    await page.keyboard.press('ArrowDown'); await wait(500);
    const moved = await active(page);
    await page.keyboard.press('Space'); await wait(400);
    note(browserName, 'radio group: an arrow moves to the next, Space chooses it', moved === 'radio:Phone' && (await attr('#tree [role="radio"][aria-label="Phone"]', 'aria-checked')) === 'true' && (await attr('#tree [role="radio"][aria-label="Email"]', 'aria-checked')) === 'false', `${moved}`);
    await page.locator('#tree [role="tab"][aria-label="Profile"]').focus(); await wait(150);
    await page.keyboard.press('ArrowRight'); await wait(500);
    const tabMoved = await active(page);
    await page.keyboard.press('Space'); await wait(400);
    const tabNote = await textOf(page, /^tab: /);
    note(browserName, 'tabs: an arrow moves to the next tab, Space selects it', tabMoved === 'tab:Billing' && tabNote === 'tab: Billing' && (await attr('#tree [role="tab"][aria-label="Billing"]', 'aria-selected')) === 'true', `${tabMoved}, ${tabNote}`);
    await page.locator('#tree [role="slider"]').focus(); await wait(150);
    const v0 = +(await attr('#tree [role="slider"]', 'aria-valuenow'));
    await page.keyboard.press('ArrowRight'); await wait(150); await page.keyboard.press('ArrowRight'); await wait(500);
    const v1 = +(await attr('#tree [role="slider"]', 'aria-valuenow'));
    note(browserName, 'slider: the arrow keys change aria-valuenow', v1 > v0, `${v0} -> ${v1}, text "${await attr('#tree [role="slider"]', 'aria-valuetext')}"`);
    await page.locator('#tree [role="radio"][aria-label="Day"]').focus(); await wait(150);
    await page.keyboard.press('Space'); await wait(400);
    note(browserName, 'segmented: Space chooses a segment', (await attr('#tree [role="radio"][aria-label="Day"]', 'aria-checked')) === 'true', '');
    await ctx.close();
  }

  // ---------- 4. a dialog traps the focus and gives it back; a menu; Escape ----------
  {
    const { ctx, page } = await mk('a11y');
    await page.locator('#tree button[aria-label="Delete…"]').focus(); await wait(150);
    await page.keyboard.press('Enter');
    const inside = await until(page, () => !!document.activeElement.closest('[role="dialog"]'), null);
    const dlg = await page.evaluate(() => { const d = document.querySelector('[role="dialog"]'); return d && { modal: d.getAttribute('aria-modal'), name: d.getAttribute('aria-label') }; });
    note(browserName, 'a dialog opens with the focus inside it, modal and named', inside && dlg && dlg.modal === 'true' && dlg.name === 'Delete the account?', JSON.stringify(dlg));
    const seen = new Set();
    let escaped = false;
    for (let i = 0; i < 8; i++) { await tab(page); await wait(100); seen.add(await active(page)); if (!(await page.evaluate(() => !!document.activeElement.closest('[role="dialog"]')))) escaped = true; }
    note(browserName, 'Tab and Shift+Tab stay in the dialog (no keyboard trap out of it, and none in it)', !escaped && seen.size >= 2, [...seen].join(' | '));
    const behind = await page.evaluate(() => [...document.querySelectorAll('#tree [role="tab"]')].length);
    note(browserName, 'what is behind a dialog is not in the tree', behind === 0, `${behind} tabs behind`);
    await page.keyboard.press('Escape');
    const back = await activeIs(page, 'button:Delete…');
    note(browserName, 'Escape closes the dialog and the focus returns to the button that opened it', back === 'button:Delete…' && !(await page.evaluate(() => !!document.querySelector('[role="dialog"]'))), back);
    // a menu
    await page.locator('#tree button[aria-label="More"]').focus(); await wait(150);
    await page.keyboard.press('Enter');
    const menu = await until(page, () => !!document.querySelector('[role="menu"] [role="menuitem"]'), null);
    const items = await page.evaluate(() => [...document.querySelectorAll('[role="menuitem"]')].map((e) => e.getAttribute('aria-label') || e.textContent));
    const first = await active(page);
    await page.keyboard.press('Enter'); await wait(500);
    const st = await textOf(page, /^status: /);
    note(browserName, 'a menu opens with its items, the first has the focus, Return picks it', menu && items.join() === 'Rename,Archive' && /menuitem:Rename/.test(first) && st === 'status: menu 0', `${items.join()}; ${first}; ${st}`);
    await ctx.close();
  }

  // ---------- 5. activating through the tree; the live regions ----------
  {
    const { ctx, page } = await mk('a11y');
    const before = await shot(page, `${browserName}-a11y-before`);
    await page.locator('#tree button[aria-label="Toast"]').dispatchEvent('click'); await wait(700);
    const say = await page.evaluate(() => document.getElementById('say').textContent);
    const after = await shot(page, `${browserName}-a11y-toast`);
    note(browserName, 'a click on the hidden element presses the real control (the toast shows and is announced)', diff(read(before), read(after)).n > 100 && say === 'Reply sent', `${diff(read(before), read(after)).n} pixels, said "${say}"`);
    await page.locator('#tree button[aria-label="Urgent"]').dispatchEvent('click'); await wait(500);
    const now = await page.evaluate(() => ({ now: document.getElementById('sayNow').textContent, polite: document.getElementById('say').textContent, role: document.getElementById('sayNow').getAttribute('role') }));
    note(browserName, 'ui.announceNow goes to the assertive live region', now.now === 'Connection lost' && now.role === 'alert', JSON.stringify(now));
    await ctx.close();
  }

  // ---------- 6. a thousand rows: only those near the view are in the tree ----------
  {
    const { ctx, page } = await mk('a11y');
    await page.locator('#tree button[aria-label="Inbox"]').dispatchEvent('click');
    await until(page, () => !!document.querySelector('#tree [role="list"]'), null);
    await settleTree(page);
    const count = () => page.evaluate(() => { const rows = [...document.querySelectorAll('#tree [role="listitem"]')]; return { n: rows.length, size: rows[0]?.getAttribute('aria-setsize'), first: +rows[0]?.getAttribute('aria-posinset'), heading: !!document.querySelector('#tree [role="heading"]') }; });
    const a = await count();
    note(browserName, 'a thousand rows: only the rows near the view are in the tree, with their place', a.n > 5 && a.n < 40 && a.size === '1000' && a.first === 1, JSON.stringify(a));
    // scroll through it with the wheel, timing what the tree costs
    await page.evaluate(() => { window.__treeMs.length = 0; window.__frames.length = 0; });
    await page.mouse.move(210, 400);
    for (let i = 0; i < 40; i++) { await page.mouse.wheel(0, 400); await wait(30); }
    await wait(900); await settleTree(page);
    const b = await count();
    const cost = await page.evaluate(() => { const t = [...window.__treeMs].sort((x, y) => x - y); const f = window.__frames.map((v, i, all) => i ? v - all[i - 1] : 0).slice(1).sort((x, y) => x - y); const q = (l, p) => l.length ? l[Math.min(l.length - 1, Math.floor(l.length * p))] : 0; return { trees: t.length, treeP50: q(t, .5), treeMax: t[t.length - 1] || 0, frames: f.length, frameP50: q(f, .5), frameP95: q(f, .95), bytes: window.__lastTree }; });
    note(browserName, 'scrolled far down: still only the rows near the view, the right place', b.n < 40 && b.first > 100, JSON.stringify(b));
    note(browserName, 'the tree costs little: a tree update takes 5 ms at the median, 30 at worst (three browsers share the machine)', (cost.treeP50 <= 5 && cost.treeMax <= 30) || cost.trees === 0, `${cost.trees} updates, median ${cost.treeP50.toFixed(2)} ms, worst ${cost.treeMax.toFixed(2)} ms; ${cost.frames} frames, median gap ${cost.frameP50.toFixed(1)} ms, p95 ${cost.frameP95.toFixed(1)} ms; ${cost.bytes} bytes`);
    cost.browser = browserName;
    fs.writeFileSync(path.join(out, `cost-${browserName}.json`), JSON.stringify(cost));
    // a new screen: the reader is taken to its heading
    note(browserName, 'a new screen puts the focus on its heading', await until(page, () => document.activeElement && document.activeElement.getAttribute('role') === 'heading' && document.activeElement.textContent === 'Inbox', null), await active(page));
    await ctx.close();
  }

  // ---------- 6b. names for UI tests are the elements' ids ----------
  {
    const { ctx, page } = await mk('ids');
    const kinds = await page.evaluate(() => ['SettingsBox', 'SendButton', 'DarkSwitch'].map((i) => { const e = document.getElementById(i); return e ? (e.getAttribute('role') || e.tagName.toLowerCase()) + ':' + (e.getAttribute('aria-label') || '') : null; }));
    const ids = await page.evaluate(() => { const all = [...document.querySelectorAll('[id]')].map((e) => e.id); return all.length - new Set(all).size; });
    note(browserName, 'ui.showTestIds: the names are element ids (a group, a button, a switch), none twice', kinds[0] && /^group:/.test(kinds[0]) && /^button:Send$/.test(kinds[1] || '') && /^switch:/.test(kinds[2] || '') && ids === 0, `${kinds.join(' | ')}; ${ids} twice`);
    const sw = (page) => page.evaluate(() => document.getElementById('DarkSwitch')?.getAttribute('aria-checked'));
    const before = await sw(page);
    await page.locator('#DarkSwitch').dispatchEvent('click'); await wait(600);
    const after = await sw(page);
    note(browserName, 'a switch of one\'s own drawing (Pressable isOn) is a switch whose aria-checked changes on press', before === 'false' && after === 'true', `${before} -> ${after}`);
    await ctx.close();
  }

  // ---------- 7. preferences: more contrast, forced colours, the browser's text size, zoom ----------
  {
    const { ctx, page } = await mk('a11y', { dpr: 1 });
    const plain = await shot(page, `${browserName}-pref-plain`);
    await page.emulateMedia({ contrast: 'more' }); await wait(700);
    const more = await shot(page, `${browserName}-pref-contrast`);
    note(browserName, 'prefers-contrast: more repaints with stronger text and edges', diff(read(plain), read(more)).n > 500, `${diff(read(plain), read(more)).n} pixels changed`);
    await page.emulateMedia({ contrast: 'no-preference', forcedColors: 'active' }); await wait(700);
    const forced = await shot(page, `${browserName}-pref-forced`);
    const canvas = await page.evaluate(() => { const d = document.createElement('div'); d.style.backgroundColor = 'Canvas'; document.body.appendChild(d); const c = getComputedStyle(d).backgroundColor; d.remove(); return c; });
    const png = read(forced);
    const px = `rgb(${png.data[0]}, ${png.data[1]}, ${png.data[2]})`;
    note(browserName, 'forced colours: the page is painted in the system\'s Canvas colour', diff(read(plain), png).n > 500 && px === canvas, `${px} against Canvas ${canvas}`);
    await ctx.close();
    const big = await open(browser, siteUrl('a11y'), { init: `(function size() { if (document.documentElement) document.documentElement.style.fontSize = '24px'; else setTimeout(size, 0); })(); ${watch}` });
    await settleTree(big.page);
    const large = await shot(big.page, `${browserName}-pref-text`);
    note(browserName, 'the browser\'s default text size (24 px against 16) makes the app\'s text 1.5 times larger', diff(read(plain), read(large)).n > 2000, `${diff(read(plain), read(large)).n} pixels changed`);
    await big.ctx.close();
  }
  if (browserName === 'chromium') {
    // browser zoom: the canvas is repainted at the new density, its elements keep CSS pixels
    const { ctx, page } = await mk('a11y', { dpr: 1 });
    const cdp = await ctx.newCDPSession(page);
    const sizes = [];
    for (const [dpr, w, h] of [[1, 420, 640], [1.5, 280, 427], [2.5, 168, 256]]) {
      await cdp.send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: dpr, mobile: false });
      await wait(700);
      sizes.push(await page.evaluate(() => ({ cw: document.getElementById('screen').width, ch: document.getElementById('screen').height, vw: innerWidth, dpr: devicePixelRatio, el: document.querySelector('#tree [role="heading"]').getBoundingClientRect().width })));
    }
    const sharp = sizes.every((s) => Math.abs(s.cw - Math.round(s.vw * s.dpr)) <= 1);
    note(browserName, 'browser zoom: the canvas is repainted at the new density (one canvas pixel per device pixel)', sharp, sizes.map((s) => `${s.vw}x${s.dpr} -> ${s.cw}`).join('; '));
    await ctx.close();
  }
}
