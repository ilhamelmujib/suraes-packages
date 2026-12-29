# wordpress

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/wordpress-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**You write Markdown, and WordPress gets the blocks that its own editor would have made.** Read a post, change a line and save it: what you did not touch stays as it was, also what Markdown cannot say. With pictures, categories by their names, comments, and anything else of the site's API.

```sh
suraes add wordpress           # or wordpress@0.1.0
```

Needs Suraes 0.7.

## Writing

```suraes
import std.env
import pkg.wordpress

fun main() fails {
    let w = wordpress.connect("https://example.com", user: "ann", password: env.var("WORDPRESS_PASSWORD") ?? "")?
    let cup = w.upload("cup.jpg", alt: "A cup of tea")?
    let p = w.save("warm-tea", title: "Warm tea", text: "It **helps**.\n\n{cup.markdown()}", categories: ["Tea"], image: cup.id, status: "publish")?
    print(p.url)
}
```

The password is an [application password](https://wordpress.org/documentation/article/application-passwords/), which each user makes in their profile. It is not the one to log in with. The package finds the API of the site itself, and sends the password only there, and only over https.

`save` goes by the name in the address, `warm-tea`. If there is such a post, it is changed; otherwise it is made. What you leave out stays, so a program can run again without harm, and when an answer gets lost, the package looks before it tries again. A new post is a draft until you say `status: "publish"`. With a `time:` that is still to come, WordPress waits until then.

Pages, and kinds of a site's own, go the same way: `w.save("about", text: …, kind: "pages")`.

## Texts

| Markdown | in WordPress |
|---|---|
| headings, lists, quotes, tables, code, `---` | the block of that name |
| `![what is to see](https://… "caption")` alone in a paragraph | a picture |
| `<!--more-->` | the end of what lists show |
| `<details><summary>Title</summary> … </details>` | something to open |
| `<div>…</div>` | a block of HTML |
| `<!-- wp:cover … --> … <!-- /wp:cover -->` | that block, as it is |

The last line also works the other way. In `p.text`, a block with colours, columns or anything else that Markdown has no signs for stays as WordPress writes it, between the Markdown. So this loses nothing:

```suraes
let p = w.post("warm-tea")? ?? return
w.save(p.slug, text: p.text.replace("kettle", "pot"))?
```

Text from before WordPress had blocks becomes blocks when it is saved.

**Text from strangers, or from a machine**, must not bring scripts or shortcodes along. Make the blocks yourself:

```suraes
w.save("guest", title: "A guest writes", blocks: wordpress.blocks(text, isTrusted: false))?
```

## Reading

```suraes
let w = wordpress.connect("https://wordpress.org/news")?
for p in w.posts(limit: 3)? {
    print("# {p.title}\n\n{p.text}")
}
```

Without a user, you get what visitors see, as plain Markdown. That works with any site whose API is open. `wordpress.markdown(html, keeps: false)` does the same for HTML from elsewhere.

## What there is

| | |
|---|---|
| `posts`, `eachPost`, `post` | by words, category, tag, status and kind |
| `save`, `trash` | |
| `upload`, `uploadBytes`, `library`, `deleteMedia` | pictures and other files |
| `comments`, `reply`, `judge` | and their status: `approved`, `hold`, `spam`, `trash` |
| `listTerms` | categories and tags |
| `find`, `me` | what a visitor finds; whose password it is |

**Everything else** goes through `call`, `read` and `each`, with the paths of [WordPress's documentation](https://developer.wordpress.org/rest-api/reference/), or of a plugin.

## Good to know

- **The last one to save wins.** WordPress has no way to refuse a change when somebody else has saved meanwhile. `p.changed` tells when it was.
- A field of the site's own (`fields:`) must be registered there with `show_in_rest`. WordPress ignores others without a word; here, that is an error.
- `reply` and `upload` are **never sent twice**: when the answer is lost, you get an error `.connect`.
- `cup.markdown()` marks the picture as the site's own, `…/cup.jpg#wp-5-large`, so that small screens get small copies.
- HTML in a text goes through only if its tags fit together. Otherwise it is shown as text, because WordPress's editor would call the block broken.
- Some servers do not pass the password on to WordPress. Then everything is `isForbidden()`, also with the right one. WordPress's page "Site Health" says so.
- Sites at WordPress.com have another API and are not covered.

## How it was checked

Everything here ran **with a real WordPress 7.2** on this machine: posts, pages, a kind of its own, pictures, comments and search. `sh tests/wordpress.sh` does it again. Reading also ran with the news at wordpress.org.

The 652 examples of the CommonMark specification and some of our own became blocks, and **WordPress's own editor found all of them in order**. The other way, 462 texts of WordPress's own tests and patterns and 3000 random ones went to Markdown and back: each said the same afterwards.

Losing answers, too many requests and pictures that a server cannot finish ran against a server of our own. **Not tried**: a site with MySQL (the test uses SQLite), very old versions, and plugins.

## Trademarks

This is an independent client for [WordPress](https://wordpress.org/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the WordPress Foundation. WordPress® is a registered trademark of the WordPress Foundation.
