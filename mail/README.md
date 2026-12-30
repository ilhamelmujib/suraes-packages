# mail

**Mails that look right:** say what is in one, and it becomes HTML that mail programs show, and the same words as plain text. While you develop, look at them in a browser instead of sending them. It uses the package [smtp](../smtp).

```sh
suraes add mail            # or mail@0.1.0
```

Needs Suraes 0.7.

## Quick start

```suraes
import pkg.mail
import pkg.mail.{Look}

fun main() -> Result[(), Error] {
    let post = mail.open("folder:./mails", from: "Shop <hi@shop.com>")?
    let look = Look(name: "Shop", color: "#7a3e1d", footer: "Shop, Jalan Merdeka 1, Bandung")

    let order = mail.letter("Your order is on its way", look: look) [
        mail.title("On its way"),
        mail.text("Hello Ann,\n\nyour coffee should be with you on Friday."),
        mail.facts([("Order", "1042"), ("Total", "Rp 170.000")]),
        mail.button("Follow the parcel", "https://shop.com/orders/1042"),
    ]
    post.send(to: "ann@example.com", order, name: "Ann")?
    ok(())
}
```

Run it and open `mails/index.html`.

| Address | |
|---|---|
| `folder:./mails` | each mail as a page, and a list of them, the newest first |
| `print:` | the words, in the log |
| `smtp://user:password@host:587`, `smtps://…` | a mail server, as [smtp](../smtp) takes it |

## The blocks

`title`, `text`, `button`, `link`, `code` (one to type somewhere else), `facts` (rows of a name and what it is), `quote`, `picture`, `small` and `line`. An empty line in a text begins a new paragraph.

`Look` is the same for all your mails: `name` or `logo` above, `color` of buttons, `footer` below, and `lang`. The words on a button turn white or black, whichever reads better. In the dark, the mail turns dark where the program lets it.

`letter(…, preview:)` is what a list of mails shows behind the subject. `letter.html()` and `letter.text()` give the two forms.

## What it takes care of

- **What strangers write stays text.** `<script>` in a name is shown as it stands, a line break in a subject adds no header field, and a name such as `Eve <eve@example.com>` adds no reader.
- **A link has to be one.** `javascript:` and the like are refused before the mail is sent.
- **`.invalid` or `.failed`:** for the first, sending again does not help; for the second it may, later.

## In a test

```suraes
let kept = mail.Kept()
let post = mail.through(kept, "Shop <hi@shop.com>")?
…
assert(kept.mails()[0].letter.text().contains("Friday"))
```

A `Way` of your own sends through a service with an HTTP API: it has one function, `carry`.

## Limits

- One mail goes to one person. There are no lists of readers, no "unsubscribe" and no count of who opened it.
- `send` waits for the server. In a server of yours, do it in a job ([jobs](../jobs)).
- The pictures were looked at in Chromium. Outlook, Gmail and Apple Mail were never tried; the page is built as they are known to need it, with tables and with a style on each thing.
