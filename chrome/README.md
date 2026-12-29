# chrome

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/chrome-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Google Chrome, worked by your program:** tests of a website, what stands on its pages as structs, pictures and PDFs. It does what Puppeteer and Playwright do, without Node.

```sh
suraes add chrome               # or chrome@0.1.0
```

Needs Suraes 0.7, and Chrome, Chromium or Edge on the computer.

```suraes
import pkg.chrome

fun main() fails {
    let browser = chrome.launch()?
    let page = browser.open("https://shop.example.com/login")?

    page.field("Email").fill("ann@example.com")?
    page.field("Password").fill("secret")?
    page.button("Sign in").click()?

    print(page.find("h1").text()?)
    browser.close()
}
```

There is nothing to wait for by hand. A click waits until the button is there, to be seen, standing still, switched on and covered by nothing; when it leads to another page, that page is waited for too.

**When something does not work, the error says what stood in the way:**

```text
chrome: click button "Buy": it is covered by <div id="veil" style="position:fixed;…">, for 30 s
chrome: click button "Delete": 2 elements fit: <button>Delete, <button>Delete
chrome: choose from field "Size": it has no "Huge", but "Small", "Large"
```

## Finding

| | |
|---|---|
| `page.button("Sign in")` | by what stands on it, or its `aria-label` |
| `page.link("Travel")` | several links to the same address count as one |
| `page.field("Email")` | by its label, or the hint inside it |
| `page.words("Thank you")` | the innermost element with these words |
| `page.find("table.orders")` | by a CSS selector, also in open shadow roots |
| `page.find("tr").with("Ann").button("Delete")` | one within the other |
| `.nth(0)`, `.nth(-1)` | one of several |

Words that are the same come before words that only hold them; capitals do not matter. Something found is looked for anew whenever it is used, so it can be named before it is there.

## Doing

`click`, `doubleClick`, `hover`, `fill`, `press("Control+a")`, `choose("Large")`, `check()`, `check(false)`, `upload(["a.pdf"])`, and `wait()` and `waitGone()`. Clicks and keys are real ones, which a page cannot tell from those of a person.

## What stands there, as structs

```suraes
@derive(Json)
struct Book {
    title: String
    price: Double
    link: String?
}

let books: [Book] = page.find("article").rows(["title": "h3 a@title", "price": ".price", "link": "a@href"])?
```

One for each element: a selector within it, and `@` for an attribute. `£1,051.77` becomes 1051.77 where the field is a number, and where a text does not fit, the error shows it. `text()`, `texts()`, `attribute("href")`, `count()` and `isShown()` read single things, and `page.eval[Int]("document.links.length")?` runs a script of yours.

## Pages

- `page.open(address)` gives the status, such as 200 or 404. `isQuiet: true` waits until the page has stopped fetching.
- `page.picture("page.png", isWhole: true)`, `page.find("#chart").picture("chart.png")`, `page.pdf("bill.pdf", paper: .a4)`.
- `page.show(html)` shows a text of yours: that is how a bill in HTML becomes a PDF.
- `page.window { page.link("Terms").click() }` gives the window that this opens.
- `page.answer(.yes)` says what `confirm` and `prompt` get, and `page.asked()` what they said. Without it they get "Cancel", so no page can hang on a question.
- `page.stub("*/api/orders", "[]")` answers in place of the server; `page.block("*.png")` lets requests fail.
- `page.errors()` has the errors of the scripts of the page: `assertEq(page.errors(), [])` ends a test well.
- `browser.page(isApart: true)` has cookies and logins of its own. `page.cookies()` can be kept, and `page.setCookies(…)` brings them back, so that nobody logs in again.

Pages can be used by different tasks at the same time.

## The browser

`chrome.launch()` starts one of its own that nobody sees, with an empty profile, and never touches the one that you use. `isShown: true` lets you look on. It looks where Chrome usually is, and for one that Puppeteer or Playwright has brought; `path:` or `CHROME_PATH` names another.

**No browser stays behind.** It ends with your program, also when that crashes or is killed, and its folder goes with it. It is worked over two pipes, so there is no open port that other programs could use.

`chrome.connect("http://localhost:9222")` works with a Chrome that is there already, such as one in a container. In a container as root, Chrome refuses to start without `hasSandbox: false`; give it only pages that you trust.

## Speed

50 forms in a row, three times, each with two fields, a box and a button that leads to the next page, with the same headless Chrome 156 on a MacBook that did other things too: about 130 ms a form, and about 165 ms with Playwright 1.66 for Python. Most of it is Chrome itself.

## Not in it

Frames of other pages (`iframe`), downloads, Firefox and Safari, video, and Windows, where Chrome's pipes work in another way; `connect` needs no pipes.

It was tested with Chrome 156 (headless and the full one, with its window hidden) on macOS. On Linux only the parts without a browser were run. `isShown: true`, Edge and Brave were not tried.

[examples/books.sur](examples/books.sur) reads a shop that was made for practice.

## Licence

Apache 2.0. Google Chrome is a trademark of Google LLC, which has nothing to do with this package.

## Trademarks

This is an independent client for [Google Chrome](https://www.google.com/chrome/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Google. Google Chrome is a trademark of Google LLC.
