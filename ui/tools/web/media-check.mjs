// The media scenes of check.mjs: sound, video, recording and the camera of examples/web-media-check.sur, in a browser
// started with a fake microphone and camera where the browser has one (Chromium: --use-fake-device-for-media-stream
// --use-fake-ui-for-media-stream; Firefox: media.navigator.streams.fake and media.navigator.permission.disabled; Playwright's
// WebKit has neither, so there the permission and "no device" paths are what is checked).
import { createRequire } from 'node:module';
import path from 'node:path';

const require = createRequire(path.join(process.env.PLAYWRIGHT_DIR || '.', 'x.js'));
const { PNG } = require('pngjs');
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

export async function mediaScenes({ playwright, name, base, note }) {
  // Nothing here may be heard: Chromium is started with --mute-audio, Firefox with its volume scale at 0, and in every browser
  // (WebKit has no switch) the page's init script mutes each media element before it plays (muted changes neither `paused`, nor
  // `currentTime`, nor the AudioContext's state) and speechSynthesis is a stub that only records the utterance.
  const fake = name === 'chromium' ? { args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--mute-audio'] }
    : name === 'firefox' ? { firefoxUserPrefs: { 'media.navigator.streams.fake': true, 'media.navigator.permission.disabled': true, 'media.volume_scale': '0.0' } } : {};
  const url = `${base}/media/`;
  async function open(browser, before) {
    const ctx = await browser.newContext({ viewport: { width: 420, height: 900 } });
    const page = await ctx.newPage();
    page.errors = [];
    page.on('pageerror', (e) => page.errors.push(e.message));
    page.fetched = 0; // how often the page asked for media.js
    page.on('request', (q) => { if (/\/media\.js$/.test(q.url())) page.fetched++; });
    // what the lock screen's buttons would call
    await page.addInitScript(() => {
      window.__acts = {};
      if (window.MediaSession) { const set = MediaSession.prototype.setActionHandler; MediaSession.prototype.setActionHandler = function (a, h) { window.__acts[a] = h; return set.call(this, a, h); }; }
      const play = HTMLMediaElement.prototype.play;
      HTMLMediaElement.prototype.play = function () { this.muted = true; return play.call(this); };
      const mute = (e) => { e.muted = true; };
      new MutationObserver((l) => l.forEach((m) => m.addedNodes.forEach((n) => n.tagName === 'VIDEO' && mute(n)))).observe(document, { childList: true, subtree: true });
      window.__spoken = [];
      if (window.SpeechSynthesis) SpeechSynthesis.prototype.speak = function (u) { window.__spoken.push(u.text); }; // never aloud
    });
    if (before) await page.addInitScript(before);
    await page.goto(url);
    await page.waitForFunction(() => document.querySelectorAll('#tree *').length > 5, null, { timeout: 20000 });
    await wait(300);
    return { ctx, page };
  }
  const lines = (page) => page.evaluate(() => Object.fromEntries([...document.querySelectorAll('#tree *')].map((e) => e.textContent).filter((t) => /^(snd|vid|rec|cam|perm|txt):/.test(t)).map((t) => [t.slice(0, t.indexOf(':')), t.slice(t.indexOf(':') + 2)])));
  // a real tap on the canvas where the app's button is (a click event made by script is not a user gesture)
  const tap = async (page, label, ms = 250) => {
    // (the reader's tree is built again when the screen changes: look again if the button is just gone)
    let b = null;
    for (let i = 0; i < 40 && !b; i++) { b = await page.getByRole('button', { name: label, exact: true }).boundingBox({ timeout: 1000 }).catch(() => null); if (!b) await wait(50); }
    await page.mouse.click(b.x + b.width / 2, b.y + b.height / 2);
    await wait(ms);
  };
  const until = async (page, key, re, max = 5000) => { let t = ''; for (let w = 0; w < max; w += 100) { t = (await lines(page))[key] || ''; if (re.test(t)) return t; await wait(100); } return t; };
  const els = (page) => page.evaluate(() => [...window.__suraesMedia.media.values()].filter((m) => m.el && !m.cam).map((m) => ({ t: m.el.currentTime, paused: m.el.paused, rate: m.el.playbackRate, vol: m.el.volume, video: m.video, dur: m.el.duration })));
  const player = async (page, video = false) => (await els(page)).filter((e) => !!e.video === video).pop();
  // the canvas is see-through where a video shows: alpha at a point (css pixels)
  const alpha = (page, x, y) => page.evaluate(([x, y]) => document.getElementById('screen').getContext('2d').getImageData(Math.round(x * devicePixelRatio), Math.round(y * devicePixelRatio), 1, 1).data[3], [x, y]);
  const rectOf = (page, cam = false) => page.evaluate((cam) => { const e = [...window.__suraesMedia.media.values()].find((m) => m.el && (cam ? m.cam : m.video)); if (!e || e.el.style.visibility === 'hidden') return null; const r = e.el.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; }, cam);
  const shot = async (page, r) => PNG.sync.read(await page.screenshot({ clip: { x: Math.max(0, r.x), y: Math.max(0, r.y), width: r.w, height: r.h } }));
  // how many pixels of the picture are not white, and not the same between two pictures
  const colourful = (png) => { let n = 0; for (let i = 0; i < png.data.length; i += 4) if (Math.min(png.data[i], png.data[i + 1], png.data[i + 2]) < 200) n++; return n / (png.data.length / 4); };
  const differ = (a, b) => { let n = 0; for (let i = 0; i < a.data.length; i += 4) if (Math.abs(a.data[i] - b.data[i]) + Math.abs(a.data[i + 1] - b.data[i + 1]) > 40) n++; return n / (a.data.length / 4); };

  const browser = await playwright[name].launch(fake);
  try {
    const { ctx, page } = await open(browser);
    const info = [];
    note(name, 'media: a page with media starts, no page errors', page.errors.length === 0, page.errors.join(' | '));

    // ---- media.js, the page's second file: not before the app uses media, though it has players, a recorder and a camera
    // and shows the permissions; without it the app goes on, and the next use asks for it again
    await wait(500);
    note(name, 'media.js: an app that has not used media does not fetch it', page.fetched === 0, `${page.fetched} requests; ${(await lines(page)).perm}`);
    await page.route('**/media.js', (q) => q.abort());
    await tap(page, 'Sound');
    let said = await until(page, 'txt', /^sound/);
    note(name, 'media.js: when it cannot be fetched the call says no and the app goes on', said === 'sound false', `${said}; ${page.fetched} requests`);
    await page.unroute('**/media.js');
    await tap(page, 'Sound');
    said = await until(page, 'txt', /^sound true/);
    note(name, 'media.js: the next use fetches it, and the same call works', said === 'sound true' && page.fetched === 2, `${said}; ${page.fetched} requests`);

    // ---- sound: a file of the app's, played after a tap
    await tap(page, 'Load');
    let t = await until(page, 'snd', /^paused/);
    note(name, 'sound: a file of the app is loaded and its length known', /^paused pos=0 dur=30 /.test(t), t);
    await tap(page, 'Play', 100);
    t = await until(page, 'snd', /^playing/);
    await wait(700);
    let e = await player(page);
    const ctxState = await page.evaluate(() => window.__suraesMedia.ctx()?.state);
    note(name, 'sound: after a tap it plays: the element moves, is not paused, the AudioContext runs, the state says playing', t.startsWith('playing') && e.t > 0.5 && !e.paused && ctxState === 'running', `${t}; currentTime ${e.t.toFixed(2)} ${ctxState}`);
    await tap(page, 'Pause', 400);
    e = await player(page); const frozen = e.t; await wait(400);
    const e2 = await player(page);
    t = (await lines(page)).snd;
    note(name, 'sound: pause stops the element and the state says paused', e.paused && e2.t === frozen && t.startsWith('paused'), `${t}; ${frozen.toFixed(2)} -> ${e2.t.toFixed(2)}`);
    await tap(page, 'Seek', 500);
    e = await player(page); t = (await lines(page)).snd;
    note(name, 'sound: seek to 1.5 s moves the element and the state', Math.abs(e.t - 1.5) < 0.1 && /pos=15 /.test(t), `${t}; ${e.t.toFixed(2)}`);
    await tap(page, 'Rate'); await tap(page, 'Volume');
    await tap(page, 'Play', 150);
    e = await player(page);
    note(name, 'sound: rate 2 and volume 0.3 reach the element', e.rate === 2 && Math.abs(e.vol - 0.3) < 0.01, `rate ${e.rate} volume ${e.vol}`);
    t = await until(page, 'snd', /^ended/, 3000);
    note(name, 'sound: the end of the track is reported (ended, position at the length)', /^ended pos=30 dur=30 /.test(t), t);
    // the lock screen
    await tap(page, 'Now');
    const meta = await page.evaluate(() => navigator.mediaSession && navigator.mediaSession.metadata && [navigator.mediaSession.metadata.title, navigator.mediaSession.metadata.artist].join('/'));
    note(name, 'sound: now-playing info reaches MediaSession (title and artist)', meta === 'Tone/Check', `${meta}`);
    await tap(page, 'Play', 100);
    await until(page, 'snd', /^playing/);
    const acts = await page.evaluate(() => Object.keys(window.__acts).join(','));
    await page.evaluate(() => window.__acts.pause && window.__acts.pause());
    t = await until(page, 'snd', /^paused/, 2000);
    note(name, 'sound: a lock-screen "pause" pauses the player; handlers set: ' + acts, t.startsWith('paused') && /play/.test(acts), t);
    await page.evaluate(() => window.__acts.play && window.__acts.play());
    t = await until(page, 'snd', /^(playing|buffering)/, 2000);
    await page.evaluate(() => window.__acts.pause && window.__acts.pause());
    await wait(700);
    // a queue: the end of a track plays the next one; a file that is not there fails with a reason
    await tap(page, 'Queue');
    t = await until(page, 'snd', /^playing.* 1\/3/);
    const first = /^playing.* 1\/3/.test(t);
    t = await until(page, 'snd', /2\/3/, 6000);
    note(name, 'sound: a queue goes on to the next track when one ends, by itself', first && /2\/3/.test(t), t);
    await tap(page, 'Next');
    t = await until(page, 'snd', /^failed/, 3000);
    note(name, 'sound: a track that is not there fails with a reason', /^failed .+ 3\/3/.test(t), t);
    // short sounds and speech
    await tap(page, 'Sound', 200);
    t = await until(page, 'txt', /^sound /, 3000); await wait(300);
    const sounding = await els(page);
    note(name, 'sound: playSound plays a file of the app', t === 'sound true' && sounding.length >= 1, `${t}; ${sounding.length} elements`);
    await tap(page, 'Speak', 200);
    t = await until(page, 'txt', /^speak /, 3000); const spoken = await page.evaluate(() => window.__spoken.join('|'));
    note(name, 'speech: speak reaches speechSynthesis', t === 'speak true' && spoken === 'hello', `${t}; ${spoken}`);
    await tap(page, 'Aclose');

    // ---- video under the canvas
    await tap(page, 'Vload');
    t = await until(page, 'vid', /^paused/, 6000);
    info.push(t);
    const loaded = /dur=30 .*128x72$/.test(t) || /dur=30 .*0x0$/.test(t);
    await tap(page, 'Vplay');
    t = await until(page, 'vid', /^playing/, 4000);
    await wait(600);
    let r = await rectOf(page);
    const ve = await player(page, true);
    note(name, 'video: a clip of the page loads, plays, and the element moves', loaded && t.startsWith('playing') && ve && ve.t > 0.3 && !ve.paused, `${t}; currentTime ${ve && ve.t.toFixed(2)}`);
    const hole = async (r) => (await alpha(page, r.x + r.w / 2, r.y + r.h / 2)) === 0 && (await alpha(page, r.x + 3, r.y + 3)) === 0 && (await alpha(page, r.x + r.w - 4, r.y + r.h - 4)) === 0 && (await alpha(page, r.x - 4, r.y + r.h / 2)) === 255 && (await alpha(page, r.x + r.w / 2, r.y + r.h + 4)) === 255;
    // (looked at again for a second: the box and the canvas are read at two moments)
    let atBox = false;
    for (let i = 0; i < 10 && !atBox; i++) { r = await rectOf(page); atBox = !!r && r.w === 200 && r.h === 112 && (await hole(r)); if (!atBox) await wait(200); }
    note(name, 'video: the <video> is at the box ui reports (the canvas is transparent exactly there, opaque beside it)', atBox, JSON.stringify(r));
    const a = await shot(page, r); await wait(500); const b = await shot(page, r);
    note(name, 'video: a screenshot shows the video\'s pixels inside the hole, and they change while it plays', colourful(a) > 0.5 && differ(a, b) > 0.002, `${(colourful(a) * 100).toFixed(0)}% not white; ${(differ(a, b) * 100).toFixed(1)}% changed in 0.5 s`);
    // a scroll: the video moves with the page
    await page.mouse.move(60, 300); await page.mouse.wheel(0, 120); await wait(700);
    const r2 = await rectOf(page);
    note(name, 'video: it follows a scroll (a wheel turn of 120) and the hole goes with it', !!r2 && r.y - r2.y > 50 && r.y - r2.y <= 130 && (await hole(r2)), `${r.y} -> ${r2 && r2.y}`);
    await page.mouse.wheel(0, 900); await wait(800);
    const gone = await rectOf(page);
    note(name, 'video: scrolled out of the screen it is hidden', gone === null || gone.y + gone.h <= 0 || gone.y >= 900, JSON.stringify(gone));
    await page.mouse.wheel(0, -2000); await wait(800);
    // a resize
    await page.setViewportSize({ width: 360, height: 700 }); await wait(700);
    const r3 = await rectOf(page);
    note(name, 'video: it follows a resize of the page', !!r3 && (await hole(r3)) && r3.w === 200, JSON.stringify(r3));
    await page.setViewportSize({ width: 420, height: 900 }); await wait(500);
    await tap(page, 'Vpause', 400);
    const p1 = (await player(page, true)).t; await wait(400); const p2 = await player(page, true);
    note(name, 'video: pause holds the picture, play goes on', p2.paused && p2.t === p1, `${p1.toFixed(2)} ${p2.t.toFixed(2)}`);
    await tap(page, 'Vplay', 600);
    const p3 = await player(page, true);
    note(name, 'video: it plays again after a pause', !p3.paused && p3.t > p1, `${p1.toFixed(2)} -> ${p3.t.toFixed(2)}`);
    await tap(page, 'Vclose', 500);
    const left = await page.evaluate(() => document.querySelectorAll('video').length);
    note(name, 'video: when the player is closed its element is gone', left === 0, `${left} <video> left`);

    // ---- the microphone
    t = (await lines(page)).perm;
    const fakeMic = name !== 'webkit';
    note(name, 'permission: before asking, camera and microphone are "ask"', /camera=ask microphone=ask/.test(t), t);
    await tap(page, 'Ask mic', 300);
    t = await until(page, 'perm', /microphone=(granted|denied|blocked)/, 4000); await wait(300); const asked = (await lines(page)).rec;
    if (fakeMic) note(name, 'permission: asking the microphone gives "granted"', /microphone=granted/.test(t) && /asked granted/.test(asked), `${t}; ${asked}`);
    else info.push(`webkit: asking the microphone -> ${t}; ${asked}`);
    if (fakeMic) {
      await tap(page, 'Rec wav', 600);
      t = await until(page, 'rec', /^recording/, 3000);
      let lv = '', top = 0;
      for (let i = 0; i < 16; i++) { await wait(100); lv = (await lines(page)).rec; top = Math.max(top, +(/level=(\d+)/.exec(lv) || [0, 0])[1]); }
      await tap(page, 'Rec pause', 300); const paused = (await lines(page)).rec; await tap(page, 'Rec resume', 300);
      await tap(page, 'Rec stop', 300);
      t = await until(page, 'rec', /done/, 4000);
      const m = /done (\S+) (\d+) (\S+)/.exec(t);
      const head = m && await page.evaluate((p) => { const f = files.get(p); return f ? [String.fromCharCode(...f.slice(0, 4)), String.fromCharCode(...f.slice(8, 12)), new DataView(f.buffer, f.byteOffset).getUint32(24, true), f.length].join(',') : ''; }, m[3]);
      note(name, 'recording: a .wav of the fake microphone: a RIFF/WAVE file at 22050 Hz, more than a second of samples, the app reads it back', !!m && m[1] === 'audio/wav' && +m[2] > 22050 * 2 * 0.9 && /^RIFF,WAVE,22050,/.test(head || ''), `${t}; ${head}`);
      note(name, 'recording: pause shows paused, the level moves while recording', /^paused/.test(paused) && top > 0, `highest level ${top} of 10 in 1.6 s; ${paused}`);
      await tap(page, 'Rec m4a', 600); await wait(1000); await tap(page, 'Rec stop', 300);
      t = await until(page, 'rec', /done/, 4000);
      const mm = /done (\S+) (\d+) (\S+)/.exec(t);
      note(name, 'recording: an .m4a request gives what the browser records (type reported by ui: ' + (mm && mm[1]) + ')', !!mm && +mm[2] > 1000 && /^audio\/(mp4|webm|ogg)$/.test(mm[1]), t);
      await tap(page, 'Rec m4a', 400); await tap(page, 'Rec cancel', 600);
      const gone2 = await page.evaluate(() => files.has('/home/take.m4a') || [...files.keys()].some((k) => k.endsWith('take.m4a') && files.get(k).length === 0));
      info.push(`cancel leaves ${gone2 ? 'a file' : 'no file'}`);
    }

    // ---- the camera
    await tap(page, 'Ask cam', 300);
    t = await until(page, 'perm', /camera=(granted|denied|blocked)/, 4000);
    if (fakeMic) {
      note(name, 'permission: asking the camera gives "granted"', /camera=granted/.test(t), t);
      await tap(page, 'Cam start', 800);
      t = await until(page, 'cam', /^running/, 5000);
      note(name, 'camera: the preview starts and reports its picture size', /^running 1280x720 /.test(t), t);
      await wait(500);
      const cr = await rectOf(page, true);
      // it is down the page: scroll to it
      await page.mouse.move(60, 300); await page.mouse.wheel(0, 700); await wait(900);
      const cr2 = await rectOf(page, true);
      const ok = !!cr2 && cr2.y >= 0 && cr2.y + cr2.h <= 900;
      let moving = 0;
      if (ok) { const s1 = await shot(page, cr2); await wait(500); const s2 = await shot(page, cr2); moving = differ(s1, s2); note(name, 'camera: the preview is under the canvas at its box and its pixels move', (await alpha(page, cr2.x + cr2.w / 2, cr2.y + cr2.h / 2)) === 0 && colourful(s1) > 0.3 && moving > 0.0003, `${(colourful(s1) * 100).toFixed(0)}% not white, ${(moving * 100).toFixed(1)}% changed in 0.5 s, box ${JSON.stringify(cr2)}`); }
      else note(name, 'camera: the preview is under the canvas at its box and its pixels move', false, `box ${JSON.stringify(cr2)}`);
      await page.mouse.wheel(0, -2000); await wait(600);
      await tap(page, 'Photo', 100);
      t = await until(page, 'cam', /photo \S+ \d+/, 4000);
      const pm = /photo (\S+) (\d+)/.exec(t);
      const dec = pm && await page.evaluate(async (p) => { const f = files.get(p); const bm = await createImageBitmap(new Blob([f], { type: 'image/jpeg' })); return [f[0].toString(16), f[1].toString(16), bm.width, bm.height].join(','); }, pm[1]);
      note(name, 'camera: takePhoto gives a JPEG that decodes, at the picture\'s size', !!pm && +pm[2] > 2000 && dec === 'ff,d8,1280,720', `${t}; ${dec}`);
      await tap(page, 'Clip', 500); await wait(1200); await tap(page, 'Clip stop', 300);
      t = await until(page, 'cam', /clip (\S+) \d+/, 4000);
      const cm = /clip (\S+) (\d+)/.exec(t);
      note(name, 'camera: a clip is recorded into a file (type reported by ui: ' + (cm && cm[1]) + ')', !!cm && +cm[2] > 1000 && /^video\//.test(cm[1]), t);
      await tap(page, 'Cam front', 800);
      t = await until(page, 'cam', /^running/, 5000);
      note(name, 'camera: starting the front camera runs again', /^running 1280x720 /.test(t), t);
      await tap(page, 'Cam stop', 500);
      t = (await lines(page)).cam;
      const camLeft = await page.evaluate(() => [...window.__suraesMedia.media.values()].filter((m) => m.cam).length);
      note(name, 'camera: stopping lets the device go (state idle, no camera element)', /^idle/.test(t) && camLeft === 0, `${t}; ${camLeft}`);
    } else {
      info.push(`webkit: asking the camera -> ${t}`);
      await tap(page, 'Cam start', 800);
      info.push(`webkit: starting the camera -> ${(await lines(page)).cam}`);
    }
    note(name, 'media.js: fetched once, however much is played after it', page.fetched === 2, `${page.fetched} requests`);
    note(name, 'media: no page errors after all of it', page.errors.length === 0, page.errors.join(' | '));
    await ctx.close();
    if (info.length) console.log(`      ${name} media: ${info.join('; ')}`);
  } finally {
    await browser.close();
  }

  // ---- a refused permission. Headless Chromium has no dialog to answer "no" (without --use-fake-ui-for-media-stream it
  // answers NotSupportedError), so here the page's getUserMedia refuses the way a user's "Block" does (NotAllowedError)
  if (name === 'chromium') {
    const b2 = await playwright.chromium.launch({ args: ['--use-fake-device-for-media-stream', '--mute-audio'] });
    try {
      const { ctx, page } = await open(b2, () => { navigator.mediaDevices.getUserMedia = () => Promise.reject(new DOMException('Permission denied', 'NotAllowedError')); });
      await tap(page, 'Ask mic', 300);
      let t = await until(page, 'perm', /microphone=(granted|denied|blocked)/, 4000);
      note(name, 'permission: a refused microphone is reported as denied (and recording does not start)', /microphone=(denied|blocked)/.test(t), `${t}; ${(await lines(page)).rec}`);
      await tap(page, 'Rec wav', 600);
      const rr = (await lines(page)).rec;
      note(name, 'permission: with no permission the recorder fails with a reason', /^failed no permission/.test(rr), rr);
      await tap(page, 'Ask cam', 300);
      t = await until(page, 'perm', /camera=(granted|denied|blocked)/, 4000);
      note(name, 'permission: a refused camera is reported as denied', /camera=(denied|blocked)/.test(t), t);
      await tap(page, 'Cam start', 500);
      note(name, 'permission: with no permission the camera fails with a reason', /^failed no permission/.test((await lines(page)).cam), (await lines(page)).cam);
      await ctx.close();
    } finally { await b2.close(); }
  }
}
