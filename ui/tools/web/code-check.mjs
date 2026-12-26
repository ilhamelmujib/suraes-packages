// The code editor's scenes of check.mjs: examples/web-code-check.sur with real keys and a real mouse. The
// page's hidden field holds only the lines round the caret, so what is checked is that typing (the field's),
// the keys (the app's) and copying (either's) add up to one text, also when they come close together.
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

export async function codeScenes({ browser, name, open, url, note }) {
  // what the app says of itself, from the tree it keeps for screen readers
  const read = (page, what) => page.evaluate((w) => [...document.querySelectorAll('#tree *')].map((e) => e.textContent).find((t) => t.startsWith(w + ' '))?.slice(w.length + 1), what);
  const mod = process.platform === 'darwin' ? 'Meta' : 'Control';
  const start = async () => {
    const { ctx, page } = await open(browser, url, { width: 640, height: 420 });
    return { ctx, page };
  };
  const is = async (page, what, want) => {
    let got = '';
    for (let i = 0; i < 60 && got !== want; i++) { got = await read(page, 'TEXT'); if (got !== want) await wait(50); }
    note(name, `code: ${what}`, got === want, got === want ? '' : `${got} against ${want}`);
  };
  const keys = async (page, ...all) => { for (const k of all) await page.keyboard.press(k); };
  {
    const { ctx, page } = await start();
    await keys(page, `${mod}+a`);
    await page.keyboard.type('let a = 1');
    await is(page, 'typing over everything', 'let a = 1');
    // keys with no time between them: the field hears of a new line only after the letters behind it
    await page.keyboard.type('\nif a {\nb()\n}\nend');
    await is(page, 'typing fast through new lines', 'let a = 1~if a {~    b()~}~end');
    await keys(page, 'ArrowUp', 'ArrowUp', 'End', 'Backspace', 'Backspace');
    await is(page, 'the arrows and the delete key', 'let a = 1~if a {~    b~}~end');
    await keys(page, 'Home', 'Home', 'Backspace');
    await is(page, 'over the start of a line', 'let a = 1~if a {    b~}~end');
    await keys(page, `${mod}+z`, `${mod}+z`, `${mod}+z`);
    await keys(page, 'Tab', `${mod}+/`);
    note(name, 'code: Tab stays in the text', await page.evaluate(() => document.activeElement.id === 'keys'));
    note(name, 'code: no page errors', page.errors.length === 0, page.errors.join(' | '));
    await ctx.close();
  }
  {
    // two carets, and what they copy
    const { ctx, page } = await start();
    await page.mouse.click(60, 12);
    await keys(page, `${mod}+Alt+ArrowDown`, `${mod}+Alt+ArrowDown`, 'End', 'Home', 'Home');
    await page.keyboard.type('> ');
    await is(page, 'typing at three carets', '> fun main() {~>     print("hi")~> }');
    if (name === 'chromium') {
      await keys(page, 'Shift+Home', 'Shift+Home', `${mod}+c`, 'End');
      await wait(200);
      note(name, 'code: three carets copy a line each', (await page.evaluate(() => navigator.clipboard.readText())) === '> \n> \n> ');
    }
    // out of the text with Escape (the carets first), then Tab goes on to the button
    await keys(page, 'Escape', 'Escape', 'Tab', 'Enter');
    await wait(500);
    note(name, 'code: Escape, then Tab goes on', (await read(page, 'DONE')) === '1', await read(page, 'TEXT'));
    await ctx.close();
  }
  {
    // the mouse, and the field's own copy and paste
    const { ctx, page } = await start();
    await page.mouse.dblclick(60, 12);
    await page.keyboard.type('x');
    await is(page, 'a double click takes a word', 'x main() {~    print("hi")~}');
    if (name === 'chromium') {
      await keys(page, 'Shift+Home', `${mod}+x`, 'End', `${mod}+v`, `${mod}+v`);
      await is(page, 'cutting and pasting', ' main() {xx~    print("hi")~}');
    }
    await ctx.close();
  }
}
