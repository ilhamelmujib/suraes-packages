# epub

Books in EPUB, in Suraes alone: read them, show them in an app made with [`ui`](../ui/README.md), and make your own.

```sh
suraes add epub               # writes epub = "0.1" in suraes.toml
```

## Read a book

```suraes
import pkg.epub.open as epub

let book = epub.file("lamp.epub")?       // or epub.open(bytes)
book.title                               // author, language, cover
book.chapters[0].text()
book.contents                            // [Heading(title:, depth:, place:)]
book.find("some words")                  // [Hit(place:, before:, found:, after:)]
book.front()                             // the bytes of the picture on its front
```

A chapter is a list of blocks: `.text(Paragraph)`, `.picture(path:, about:)` and `.line`. A `Place` is a chapter and a letter in it. It stays the same whatever the
size of the letters, so it is what to keep of a reader, a bookmark or a note.

`pkg.epub.open` and `pkg.epub.write` need no screen: these are for a server.

## Show it in an app

```suraes
import pkg.epub
import pkg.epub.{BookView}

let reader = epub.reader(book, at: kept)     // once, where the screen sets itself up

Column [ BookView(reader) ]
```

The book is cut into pages that fit the view, two beside each other in a wide window. A swipe, a tap at the side, the wheel and the arrow keys turn them. The mouse selects
text, and Cmd or Ctrl with C copies it. Books in Arabic and Hebrew are read, and turned, from the right.

```suraes
reader.turn()                    // -1 for back
reader.go(heading.place)         // reader.place() and reader.part() say where it is
reader.onTurn = { place -> … }   // to keep it
reader.search("some words")      // marks them and shows the first; reader.next()
reader.goBack()                  // to before a link was pressed
reader.size = 22
reader.font = "serif"            // "" for that of the app
reader.tone = .sepia             // .auto, .day, .night
```

`examples/show.sur` is a small reader with contents and a field to find words.

## Make a book

```suraes
import pkg.epub.write.{Writer}

let w = Writer(title: "The lamp maker", author: "Ana Nobody", language: "en")
w.cover(fs.readBytes("front.jpg")?)
w.picture("lamp.png", fs.readBytes("lamp.png")?)
w.chapter("Before dawn", "<p>The lamp was out.</p><img src='lamp.png' alt='A lamp'>")
w.chapter("The hill", html, name: "hill", depth: 1)      // <a href="hill.xhtml"> leads here
w.save("lamp.epub")?                                     // or w.bytes()
```

A chapter is HTML as people write it: tags left open, `&nbsp;`, scripts and old attributes are put right or left out. For Markdown, use the
[`markdown`](../markdown/README.md) package first. A picture that was not added, or a link that leads nowhere, is an error that names the chapter. The contents are written in the
new way and the old one, so readers of before 2011 show them too.

## Good to know

- The 45 sample books of the makers of the format were read beside another reader of HTML: 184 of 3,370,110 words were different. *Moby-Dick*, 142 chapters, took 0.07 s, and the
  *Mahabharata*, 6.4 million letters, 1.0 s (Apple M5).
- Books that the package makes pass the W3C's [EPUBCheck](https://www.w3.org/publishing/epubcheck/) without an error. HTML that nests what must not be nested, such as a link in a link, is kept, and EPUBCheck names it.
- 360 books that were broken on purpose, by bytes changed or cut out, were read as far as they go or refused; none stopped the program.
- Text from top to bottom, as in Japanese novels, is shown from side to side. Pages of a fixed layout, as in comics, show their pictures and words, not their layout.
- Formulas in MathML, sound, video and scripts are left out. The fonts of a book are not used.
- A book with a lock (DRM) is not opened, and says so.
- Text is selected with the mouse, not yet with a finger, and within a chapter. Not tried by hand on a phone.

EPUB is a trademark of the W3C. This package is not from the W3C, nor approved by it.
