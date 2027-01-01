# html

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.1" src="https://img.shields.io/badge/html-v0.1.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="reads" src="https://img.shields.io/badge/reads-as%20browsers%20do-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Any page of the web, read as a browser reads it:** find things by CSS selectors, get the text or Markdown for a language model, change it, and make HTML from strangers safe to show. One package, where most languages need three or four. No C library, no other package.

```sh
suraes add html          # or html@0.1.1
```

Needs Suraes 0.7.

## Reading a page

```suraes
import pkg.html

fun main() {
    let page = html.parse("<title>Coffee</title><p>See <a href=beans.html>our list</a><p>or <b>ask")
    print(page.title())
    for link in page.all("a[href]") {
        print("{link.text()} -> {link.attr("href") ?? ""}")
    }
    print(page.markdown(base: "https://example.com/"))
}
```

`parse` cannot fail: no page is too broken for it. For a page from the network use `parseBytes(bytes, charset)`, which finds out what the bytes are written in; `charset` is that of the `Content-Type` header, if there is one.

| | |
|---|---|
| `page.all("ul > li:not(.off)")`, `page.first("#main")` | the elements that a CSS selector fits |
| `page.text()` | what a reader sees, without scripts and styles, blocks on lines of their own |
| `page.markdown(base: address)` | the same as Markdown: headings, lists, links, tables, code |
| `page.title()`, `page.meta("og:image")` | what the head says |
| `page.html()` | HTML again |
| `html.fragment("<td>1<td>2", inside: "tr")` | a piece of a page, as the content of an element |

An element has these too, and `tag()`, `attr(name)`, `attrs()`, `classes()`, `rawText()`, `inner()`, `parent()`, `children()`, `next()`, `previous()`, `closest(css)` and `matches(css)`. `rows()` gives a table as lists of texts; a cell over several columns is in each of them.

A selector that is written wrong stops the program, as an index out of a list does. Check one that comes from elsewhere with `html.selector(text)`.

## Selectors

`tag`, `#id`, `.class`, `[a]`, `[a=b]`, `^=`, `$=`, `*=`, `~=`, `|=` (with ` i` for any case), `a b`, `a > b`, `a + b`, `a ~ b`, `a, b`, `:is`, `:where`, `:not`, `:has`, `:nth-child(2n+1 of li)`, `:nth-last-child`, `:nth-of-type`, `:first-child`, `:last-child`, `:only-child`, `:empty`, `:root`, `:scope`, and `:contains(text)`, which is not CSS but is asked for everywhere.

## HTML from strangers

```suraes
import pkg.html

fun main() {
    print(html.clean("Nice! <img src=x onerror=alert(1)><a href='javascript:x'>more</a> <b>thanks"))
    // Nice! <img src="x"><a>more</a> <b>thanks</b>

    let rules = html.Rules(tags: Set(["b", "i", "a"]), classes: ["mention"], rel: "ugc")
    print(html.clean("<p><a class='mention x' href=/ann>Ann</a></p>", rules))
}
```

What is not on the list goes. A tag that is not listed leaves its text; `<script>`, `<style>`, `<svg>`, `<iframe>` and their like go as a whole. **They, and attributes that run code, stay out whatever the rules say.** All tags of the result are closed, so a comment cannot break the page around it, and cleaning twice gives the same as once.

Clean when you show it, and put the result between tags, not into an attribute or a script.

## Changing

```suraes
import pkg.html

fun main() {
    let page = html.parse("<h1>Old</h1><img src=a.png>")
    for img in page.all("img:not([loading])") {
        img.setAttr("loading", "lazy")
    }
    page.first("h1")?.setText("New & better")
    print(page.html())
}
```

`setAttr`, `removeAttr`, `addClass`, `removeClass`, `setText`, `setInner`, `append`, `prepend`, `before`, `after`, `replace`, `remove`, `unwrap`. Text that is set is only text: `<` stays a letter.

## Good to know

- An `Element` is a place in its page. A copy of it, or of the `Document`, is the same place and not a second page.
- Elements more than 512 deep are put side by side, as browsers do, so a page made to be deep does no harm.
- No script runs, no style is looked at and nothing is loaded. A page that builds itself with JavaScript is empty here; use [chrome](../chrome/) for it.
- `<noscript>` is read as in a browser with scripts: its content is text.

## Not there

- Shift_JIS, EUC-JP, GBK, Big5, EUC-KR and other encodings with several bytes a letter, but for UTF-8 and UTF-16: `parseBytes` gives an error that names it.
- Finding the article in a page by itself: say where it is, as in `page.first("article")`.
- Selectors that depend on a browser, such as `:hover` and `:visible`, and XPath.
- Reading a page piece by piece while it arrives.
- `style` attributes in `clean`: they always go.

## How it was checked

- **3,890 of 3,890 tests** of web-platform-tests for building the page, those that browsers are tested with, and **7,046 of 7,046** of html5lib for its tokens. Left out: tests that need a running script, and those of `<selectedcontent>`.
- **Written HTML is the same, byte by byte,** as that of lexbor, a C library, for five large pages of the web.
- **42 selectors on four of these pages** find the same elements as lexbor and soupsieve.
- **`clean` against 375 attacks** out of the tests of DOMPurify and ammonia, and about 40,000 random mixtures of them. lexbor and html5lib read every result again and found no tag, attribute or address that is not allowed.
- **1,515 pages in 14 encodings** or with broken UTF-8 give the text that Python gives.
- **Not tried:** a security review by others, and `clean` in a real browser.

Speed on one laptop that was not idle, for four pages of 32 KB to 1 MB:

| | html | others |
|---|---|---|
| reading | 62 to 157 MB/s | lexbor (C) 105 to 181, lxml (C) 37 to 86, BeautifulSoup 0.8 to 4.7 |
| `a[href]` in 957 KB | 0.7 ms | lexbor 1.1 ms |
| `clean`, 957 KB | 43 ms | nh3 (Rust) 60 ms |
| Markdown, 957 KB | 10 ms | markdownify (Python) 1,560 ms |
