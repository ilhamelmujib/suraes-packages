# sitemap

Helps a site to be found: the list of its pages for search engines, `robots.txt`, and what each page says of itself to search engines and to the cards of chats,
with a check of what is missing.

```sh
suraes add sitemap         # writes sitemap = "0.1" in suraes.toml
```

## The list of pages

```suraes
import pkg.sitemap
import pkg.sitemap.{Entry}

let pages = [Entry("/"), Entry("/about", changed: post.changedAt)]
for f in sitemap.files("https://example.com", pages)? {
    fs.writeText("public/{f.name}", f.text)?
}
```

There is one file, `sitemap.xml`, up to 50,000 pages. With more, that one leads to `sitemap-1.xml` and so on. An entry can have `languages` (the same page in
others) and `pictures`. An address on another site, or one that cannot be read, is an error and not a line that search engines pass over.

Give `changed` only where you know it. How often a page changes and how important it is are not in it: Google does not read those.

## robots.txt

```suraes
let text = Robots(rules: [Rule(closed: ["/basket", "/*?print="])], sitemaps: ["https://example.com/sitemap.xml"]).text()
```

It is a request and not a lock. A page that nobody may see needs a sign-in, and one that should not be found needs `isHidden` below.

For a program of yours that reads other sites: `sitemap.robots(text).allows("mybot", "/path")`, by RFC 9309.

## What a page says of itself

```suraes
let head = Head("How we roast", text: "Slowly, on Tuesdays.", address: "https://example.com/roasting", image: "https://example.com/roast.jpg")
head.html()          // <title>, description, canonical, Open Graph, hreflang; for an article also schema.org
```

And in a test of your site, so that nothing is forgotten:

```suraes
for (page, fault) in sitemap.faults(pages) { print("{page}: {fault}") }
// https://example.com/roasting: noImageText
```

It finds titles and texts that are missing, too long, or the same on two pages, addresses that are not whole, pictures that are too small or have no words, and a
page that is not among its own languages.

## Not in it

Any promise about ranks. Sitemaps for news and video. Finding the pages of a site by itself: you give the list.

See [the example](examples/site.sur).
