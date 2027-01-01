# unfurl

The card of a link, as chats and notes show it: title, words and picture of the page. Made for a server that opens links which strangers send.

```sh
suraes add unfurl          # writes unfurl = "0.1" in suraes.toml
```

```suraes
import pkg.unfurl

for link in unfurl.links(message) {
    when unfurl.card(link) {
        .ok(c) -> print("{c.host}: {c.title}, {c.image}")
        .err(e) -> print(e.message())
    }
}
```

`links` finds what begins with `http://` or `https://` in a text. The full stop or the bracket after a link is left out.

A `Card` has `url`, `host`, `title`, `text`, `site`, `author`, `image` with its size, `icon` and `kind`. What a page does not say is `""` or `0`. They come from the
Open Graph fields that sites write for this, then from those of Twitter, then from the title and the description of the page.

## What it does for safety

- A link into your own network is refused (`.notPublic`). What is looked at is the address of the connection itself, and again after each redirect, so a name that
  changes its address in between gets past nothing.
- A link takes 8 seconds at most, also when the site sends a byte now and then, and 1 MB is read of a page.
- `image` and `icon` are always `http` or `https`. Letters that turn the direction of a text are taken out.
- `url` is where the link really ended. A page can call itself by any name, so show `host` beside the title.

Open links on your server, not in the app: otherwise the site learns the address of each person who reads the message. For the picture that is so as well, so
keep a copy of it:

```suraes
let p = Opener().picture(card.image)?      // p.bytes, p.mime; 5 MB at most
```

Other limits, and the language that is asked for: `Opener(timeout: 4.0, language: "id, en;q=0.5").card(link)`. Keep a card for a day or so; a message that
many people read should not ask the site many times.

`unfurl.read(page, address)` makes the card of a page that you have already, read with [html](../html/README.md).

## Not in it

- Pages that are empty until a browser runs their programs.
- Players to put into a page (oEmbed).
- Sites that refuse programs: they give `.status(403)`.

See [the example](examples/cards.sur).
