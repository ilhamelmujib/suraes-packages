# feed

Reads and writes feeds: RSS, Atom, JSON Feed and podcasts, all as one struct.

```sh
suraes add feed                 # or feed@0.1.1
```

```suraes
import pkg.feed
import std.httpclient as http

let address = "https://blog.rust-lang.org/feed.xml"
let f = feed.read(http.Client().get(address)?.body, from: address)?
print(f.title)
for i in f.items {
    print("{i.title} {i.link}")
    print(i.text())                    // without markup; i.html has it
}
```

An item has `key` (the same each time, to know what is new), `title`, `link`, `html`, `summary`, `at`, `changed`,
`authors`, `tags`, `picture` and `media`. For a podcast there are `i.sound()` with its address, size and length, and
`season`, `episode` and `isExplicit`.

- `from` is where the feed came from. Links that are written as seen from there become whole.
- `at` is in seconds since 1970, also for a date like `December 28th, 2026 10:30 AM`. It is `nil` when nobody can tell.
- **`html` comes from a stranger.** Clean it with [`html`](../html) before you show it in a page, or use `text()`.

When somebody gives the address of a site, `feed.links(html, from: address)` finds the feeds that its page names.

## Broken feeds

Many feeds are not quite what the standards say. This reader takes bytes in UTF-8, UTF-16 and the old encodings of the
west of Europe, text before the document, a bare `&`, control characters, and a prefix in front of all names. The error
says which of two it is: `.notAFeed` (often a web page), or `.broken`.

Twelve public feeds were read with it on 2026-12-30, among them the BBC, NASA, Slashdot, GitHub and a podcast of 355
episodes. Every item has its title and its date.

## Writing

```suraes
let f = feed.Feed(title: "My blog", link: "https://example.com/", about: "Notes", items: [
    feed.Item(key: "1", title: "Hello", link: "https://example.com/1", html: "<p>First!</p>", at: 1798453800.0),
])
feed.write(f)                          // RSS 2.0
feed.write(f, format: .atom)           // or .json
```

With a sound in `media`, RSS gets the names that Apple Podcasts reads.

## Lists of feeds

Readers give each other the feeds that somebody follows as an OPML file.

```suraes
for s in feed.readOpml(bytes)? {
    print("{s.title} {s.address} {s.folder}")       // folder: ["News", "Local"], or [] for none
}
feed.writeOpml([feed.Subscription(address: "https://example.com/feed", title: "Example", folder: ["News"])])
```

## What it does not do

- It does not fetch, and does not ask again on a schedule: that is for your HTTP client and your jobs.
- RSS holds one file for each item: of several, the first sound is written.
- Of podcasts it leaves out chapters, transcripts and persons.
- Old encodings of other parts of the world, such as Shift JIS, are not read.

[examples/blog.sur](examples/blog.sur) writes a feed and reads it.
