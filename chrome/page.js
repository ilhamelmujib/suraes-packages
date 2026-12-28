// What runs in the page, in a world of its own that the scripts of the page cannot see. After a change: python3 pack.py
(() => {
  if (globalThis.suraes) return;
  const S = globalThis.suraes = {};
  const tidy = s => (s || '').replace(/\s+/g, ' ').trim();
  const deep = (root, css, out) => {
    for (const e of root.querySelectorAll(css)) out.push(e);
    for (const e of root.querySelectorAll('*')) if (e.shadowRoot) deep(e.shadowRoot, css, out);
    return out;
  };
  const shown = e => {
    if (!e.isConnected || !e.checkVisibility({ visibilityProperty: true })) return false;
    const r = e.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  };
  const words = e => tidy(e.innerText !== undefined ? e.innerText : e.textContent);
  const say = e => {
    const c = e.cloneNode(false).outerHTML.replace(/<\/[^>]*>$/, '');
    const t = words(e);
    return (c.length > 120 ? c.slice(0, 117) + '…' : c) + (t ? t.slice(0, 40) : '');
  };
  const byId = (e, ids) => ids.split(/\s+/).map(i => { const o = e.getRootNode().getElementById(i); return o ? tidy(o.textContent) : ''; }).join(' ');
  const names = e => {
    const by = e.getAttribute('aria-labelledby');
    if (by) return [tidy(byId(e, by))];
    const out = [];
    const add = s => { s = tidy(s); if (s) out.push(s); };
    add(e.getAttribute('aria-label'));
    if (e.labels) for (const l of e.labels) add(l.innerText);
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.tagName)) {
      if (/^(button|submit|reset)$/.test(e.type)) add(e.value || (e.type === 'submit' ? 'Submit' : e.type === 'reset' ? 'Reset' : ''));
      if (e.type === 'image') add(e.alt);
      add(e.placeholder);
    } else {
      add(words(e));
      for (const i of e.querySelectorAll('img[alt],[aria-label],svg title')) add(i.alt || i.getAttribute('aria-label') || i.textContent);
    }
    add(e.title);
    return out;
  };
  // those whose words are just these; without any, those that hold them
  const fit = (list, text, of) => {
    const want = tidy(text).toLowerCase();
    const all = list.map(e => [e, of(e).map(s => s.toLowerCase())]);
    const same = all.filter(([, n]) => n.includes(want));
    return (same.length ? same : all.filter(([, n]) => n.some(s => s.includes(want)))).map(([e]) => e);
  };
  const KINDS = {
    button: 'button,[role=button],input[type=button],input[type=submit],input[type=reset],input[type=image],summary',
    link: 'a[href],[role=link]',
    field: 'input:not([type=hidden]):not([type=button]):not([type=submit]):not([type=reset]):not([type=image]),textarea,select,[contenteditable]:not([contenteditable=false]),[role=textbox],[role=combobox],[role=checkbox],[role=switch],[role=radio]',
  };
  const all = steps => {
    let now = [document];
    for (const [kind, arg] of steps) {
      if (kind === 'nth') { const i = +arg; now = now.slice(i < 0 ? now.length + i : i); now = now.slice(0, 1); continue; }
      if (kind === 'with') { const w = tidy(arg).toLowerCase(); now = now.filter(e => words(e).toLowerCase().includes(w)); continue; }
      const seen = new Set();
      for (const root of now) {
        let l;
        if (kind === 'css') l = deep(root, arg, []);
        else if (kind === 'text') {
          l = fit(deep(root, '*', []).filter(e => !/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|HEAD|TITLE|HTML|OPTION)$/.test(e.tagName) && shown(e)), arg, e => [words(e)]);
          l = l.filter(e => !l.some(o => o !== e && e.contains(o)));
        } else l = fit(deep(root, KINDS[kind], []), arg, names);
        for (const e of l) seen.add(e);
      }
      now = [...seen];
      now.sort((a, b) => a === b ? 0 : a.compareDocumentPosition(b) & 4 ? -1 : 1);
    }
    return now;
  };
  // the one element, or why there is none
  const one = steps => {
    const l = all(steps);
    if (l.length === 1) return [l[0]];
    if (!l.length) return [null, 'nothing on the page fits'];
    const s = l.filter(shown);
    if (s.length === 1) return [s[0]];
    // (a picture and its title, both a link to the same address, are one)
    if (steps[steps.length - 1][0] === 'link' && s.length && s.every(e => e.href && e.href === s[0].href)) return [s.find(words) || s[0]];
    return [null, l.length + ' elements fit: ' + (s.length ? s : l).slice(0, 3).map(say).join(', ') + (l.length > 3 ? ', …' : ''), l.length];
  };
  const pause = ms => new Promise(f => setTimeout(f, ms));
  const frame = () => Promise.race([new Promise(f => requestAnimationFrame(f)), pause(60)]);
  const off = e => e.disabled || !!e.closest('fieldset:disabled') && !e.closest('fieldset:disabled > legend') || !!e.closest('[aria-disabled=true]') || !!e.closest('[inert]');
  const at = (x, y) => {
    let e = document.elementFromPoint(x, y);
    while (e && e.shadowRoot) { const i = e.shadowRoot.elementFromPoint(x, y); if (!i || i === e) break; e = i; }
    return e;
  };
  const up = e => e.parentNode || e.host || null;
  const holds = (a, b) => { for (; b; b = up(b)) if (a === b) return true; return false; };
  const point = e => {
    // the middle of its first part that has a size: a link may go over two lines
    const r = [...e.getClientRects()].find(r => r.width > 0 && r.height > 0) || e.getBoundingClientRect();
    const x0 = Math.max(r.left, 0), x1 = Math.min(r.right, innerWidth), y0 = Math.max(r.top, 0), y1 = Math.min(r.bottom, innerHeight);
    return x1 > x0 && y1 > y0 ? [(x0 + x1) / 2, (y0 + y1) / 2] : null;
  };
  const box = e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height].join(); };

  // waits until the element can be worked with, and says where it is
  S.ready = async (steps, how, ms) => {
    const end = performance.now() + ms;
    let why = '', many = 0, first = true;
    while (first || performance.now() < end) {
      if (!first) await pause(why === 'it moves' ? 0 : 25);
      first = false;
      const [e, no, n] = one(steps);
      many = n || 0;
      if (!e) { why = no; continue; }
      if (how === 'here') { S.held = e; return { ok: true }; }
      if (!shown(e)) { why = 'it is hidden: ' + say(e); continue; }
      if (how !== 'see' && how !== 'hover' && off(e)) { why = 'it is switched off: ' + say(e); continue; }
      if (how === 'fill' && e.readOnly) { why = 'it can only be read: ' + say(e); continue; }
      // (what is written goes to the field wherever it is)
      if (how === 'fill') { S.held = e; e.focus(); return { ok: true }; }
      const b = box(e);
      await frame();
      if (!e.isConnected || box(e) !== b) { why = 'it moves'; continue; }
      let p = point(e);
      if (!p || how === 'see') { e.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' }); await frame(); p = point(e); }
      if (!p) { why = 'it is out of sight: ' + say(e); continue; }
      S.held = e;
      if (how === 'see') { const r = e.getBoundingClientRect(); return { ok: true, box: [r.x + scrollX, r.y + scrollY, r.width, r.height] }; }
      const h = at(p[0], p[1]);
      const label = h && h.closest && h.closest('label');
      if (!h || !(holds(e, h) || label && label.control === e || e.tagName === 'LABEL' && e.control === h)) {
        why = h ? 'it is covered by ' + say(h) : 'nothing is where it should be';
        // (under a bar that stays where it is, another place may do)
        e.scrollIntoView({ block: ['center', 'start', 'end'][Math.floor(performance.now() / 100) % 3], behavior: 'instant' });
        continue;
      }
      if (how === 'click') guard(e);
      return { ok: true, x: p[0], y: p[1] };
    }
    return { ok: false, why, many };
  };

  // between the look and the press something may have moved: then the page does not get the press
  let missed = null, wants = null;
  const PRESS = ['pointerdown', 'mousedown', 'pointerup', 'mouseup', 'click', 'dblclick'];
  const look = ev => {
    if (!wants || !ev.isTrusted) return;
    if (missed === null) {
      const h = ev.composedPath()[0];
      const label = h && h.closest && h.closest('label');
      missed = ev.composedPath().includes(wants) || label && label.control === wants ? false : say(h && h.cloneNode ? h : document.body);
    }
    if (missed) { ev.preventDefault(); ev.stopImmediatePropagation(); }
  };
  const guard = e => {
    missed = null; wants = e;
    for (const p of PRESS) window.addEventListener(p, look, { capture: true });
  };
  S.after = async () => {
    for (const p of PRESS) window.removeEventListener(p, look, { capture: true });
    const m = missed; wants = null;
    await pause(0);
    return { missed: m || '' };
  };

  const native = (e, v) => {
    const d = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e), 'value');
    if (d && d.set) d.set.call(e, v); else e.value = v;
    e.dispatchEvent(new Event('input', { bubbles: true, composed: true }));
    e.dispatchEvent(new Event('change', { bubbles: true }));
  };
  // what is in the field is marked, so that what comes takes its place; true when it is done already
  S.mark = text => {
    const e = S.held;
    if (e.tagName === 'SELECT') return { no: 'it is a list to choose from: use choose()' };
    if (e.tagName === 'INPUT') {
      if (/^(checkbox|radio)$/.test(e.type)) return { no: 'it is a box to check: use check()' };
      if (e.type === 'file') return { no: 'it takes files: use upload()' };
      if (/^(date|time|datetime-local|month|week|color|range)$/.test(e.type)) {
        native(e, text);
        return e.value === text ? { done: true } : { no: 'it does not take "' + text + '"' };
      }
    } else if (e.tagName !== 'TEXTAREA' && !e.isContentEditable) return { no: 'nothing can be written into it: ' + say(e) };
    if (e.select) e.select();
    else { const r = document.createRange(); r.selectNodeContents(e); const s = getSelection(); s.removeAllRanges(); s.addRange(r); }
    if (text === '') { if (e.value !== undefined ? e.value : e.textContent) document.execCommand('delete'); return { done: true }; }
    return { done: false };
  };
  S.choose = want => {
    const e = S.held;
    if (e.tagName !== 'SELECT') return { no: 'it is no list to choose from: ' + say(e) };
    const o = [...e.options].find(o => tidy(o.label) === tidy(want)) || [...e.options].find(o => o.value === want);
    if (!o) return { no: 'it has no "' + want + '", but ' + [...e.options].slice(0, 8).map(o => '"' + tidy(o.label) + '"').join(', ') };
    if (o.disabled) return { no: '"' + want + '" is switched off' };
    o.selected = true;
    e.dispatchEvent(new Event('input', { bubbles: true, composed: true }));
    e.dispatchEvent(new Event('change', { bubbles: true }));
    return {};
  };
  S.checked = () => {
    const e = S.held, a = e.getAttribute('aria-checked');
    if (e.tagName === 'INPUT' && /^(checkbox|radio)$/.test(e.type)) return { on: e.checked };
    return a ? { on: a === 'true' } : { no: 'it is nothing to check: ' + say(e) };
  };
  const attr = (e, a) => (a === 'href' || a === 'src') && typeof e[a] === 'string' ? (e.getAttribute(a) === null ? null : e[a]) : a === 'value' && e.value !== undefined ? String(e.value) : e.getAttribute(a);
  S.read = (what, a) => {
    const e = S.held;
    return { v: what === 'text' ? words(e) : what === 'html' ? e.outerHTML : attr(e, a) };
  };
  S.count = steps => all(steps).length;
  S.shown = steps => all(steps).some(shown);
  S.texts = steps => all(steps).map(words);
  S.rows = (steps, fields) => all(steps).map(e => fields.map(([css, a]) => {
    const o = css ? deep(e, css, [])[0] : e;
    return o ? (a ? attr(o, a) : words(o)) : null;
  }));
  S.wait = async (steps, isGone, ms) => {
    const end = performance.now() + ms;
    for (;;) {
      if (S.shown(steps) !== isGone) return true;
      if (performance.now() >= end) return false;
      await pause(25);
    }
  };
})()
