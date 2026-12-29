# whatsapp

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/whatsapp-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**WhatsApp for your business:** messages, buttons, menus, files and templates, and what people write back. It speaks with Meta's
[Cloud API](https://developers.facebook.com/documentation/business-messaging/whatsapp/) and needs no other package.

```sh
suraes add whatsapp           # or whatsapp@0.1.0
```

Needs Suraes 0.7.

## Writing to somebody

[Create an app](https://developers.facebook.com/apps) with WhatsApp in it. Its page "API Setup" shows a token and the "Phone number ID".

```suraes
import std.env
import pkg.whatsapp

fun main() -> Result[(), Error] {
    let wa = whatsapp.connect(env.var("WHATSAPP_TOKEN") ?? "", number: env.var("WHATSAPP_NUMBER") ?? "")?
    wa.sendTemplate("+62 812 3456 7890", "order_sent", language: "id", values: ["Siti", "A-17"])?
    ok(())
}
```

**The first word is a template.** WhatsApp lets a business write freely only within 24 hours after the person wrote. Before and after that it
takes nothing but a template, a text with gaps that Meta has approved. When it was too late, the error says `needsTemplate()`.

## Answering

WhatsApp sends what people write to an address of yours. A whole tea shop, with the package [web](../web/):

```suraes
import std.env
import std.task
import std.task.{Channel}
import pkg.web
import pkg.whatsapp

fun main() -> Result[(), Error] {
    let wa = whatsapp.connect(env.var("WHATSAPP_TOKEN") ?? "", number: env.var("WHATSAPP_NUMBER") ?? "")?
    let secret = env.var("WHATSAPP_SECRET") ?? ""
    let word = env.var("WHATSAPP_VERIFY") ?? ""
    // WhatsApp wants its answer at once, so the work is done elsewhere
    let work: Channel[whatsapp.Message] = Channel(1000)
    let _ = task.spawnDetached {
        var known: [String: Bool] = [:]
        while let some(m) = work.receive() {
            // the same message can come again
            if known.containsKey(m.id) {
                continue
            }
            known[m.id] = true
            if let err(e) = answer(wa, m) {
                print(e.message())
            }
        }
    }

    var app = web.App()
    app.get("/whatsapp") { req ->
        let ok(text) = whatsapp.challenge(req.query("hub.mode") ?? "", token: req.query("hub.verify_token") ?? "", challenge: req.query("hub.challenge") ?? "", expected: word) else {
            return ok(web.status(403))
        }
        ok(web.text(text))
    }
    app.post("/whatsapp") { req ->
        let ok(all) = whatsapp.events(req.text()?, signature: req.header("x-hub-signature-256") ?? "", secret: secret) else {
            return ok(web.status(401))
        }
        for e in all {
            when e {
                .message(m) -> work.send(m)
                .status(s) -> if let some(why) = s.error { print("{s.to}: {why.message()}") }
                _ -> {}
            }
        }
        ok(web.status(200))
    }
    app.listen(":8080")?
    ok(())
}

fun answer(wa: whatsapp.Client, m: whatsapp.Message) -> Result[(), whatsapp.WhatsAppError] {
    wa.read(m.id, typing: true)?
    if m.choice.isEmpty {
        wa.menu(m.chat, "Hello {m.from.name}, what may it be?", "Menu", [whatsapp.Section(title: "Tea", items: [
            whatsapp.Item(text: "Jasmine", id: "jasmine", more: "hot, 12,000"),
            whatsapp.Item(text: "Ginger", id: "ginger", more: "hot, 15,000"),
        ])])?
    } else {
        wa.send(m.chat, "*{m.text}* is on its way.", answers: m.id)?
    }
    ok(())
}
```

In the App Dashboard, enter `https://<your host>/whatsapp` and the word in `WHATSAPP_VERIFY`, and subscribe to `messages`. `WHATSAPP_SECRET` is the App
Secret of your app: `events` takes only what is signed with it.

- **Answer 200 at once** and do the work after it, as here. Otherwise WhatsApp sends the same again.
- **The same message can come twice** all the same: remember each `m.id`, in a database when there are several servers.

## Numbers that you do not see

People can have a username, and then WhatsApp may leave out their phone number. `m.chat` is always right for an answer. For what you store, take
`m.from.user`: the id of this person for your business. `send` and the others take it like a number.

It changes when somebody gets another phone number, and then `.moved(from:, to:)` comes.

## What there is

| | |
|---|---|
| `send` | a text; `answers:` quotes a message, `preview: true` shows a link's picture |
| `sendFile` | a document, picture, video, sound or sticker: `.path`, `.bytes`, `.url`, or the `.id` of an upload |
| `ask` | up to three buttons |
| `menu` | up to ten items, in sections |
| `link` | a button that opens a page |
| `askPlace`, `sendPlace`, `sendContact` | places and contacts |
| `react`, `read` | an emoji at a message; the blue ticks, and "typing…" |
| `sendTemplate`, `sendCode` | templates, with files and buttons; codes for signing in |
| `upload`, `download`, `deleteFile` | files: what somebody sent is `m.file` |
| `block`, `unblock` | people who may not write to you |
| `whatsapp.events`, `whatsapp.challenge` | read a webhook, when WhatsApp sent it |
| `whatsapp.pieces` | cuts a long text into messages |

**Everything else** goes through `call`, `sendRaw` and `.other`, with the names of Meta's documentation:

```suraes
wa.call("GET", "{account}/message_templates?limit=20")?
wa.sendRaw(m.chat, "\"type\":\"interactive\",\"interactive\":{flow}")?
```

## Good to know

- An id from `send` means that WhatsApp took the message, not that it arrived. `.status` tells that: `sent`, `delivered`, `read`, or `failed` with the reason.
- **A message is never sent twice.** When the connection breaks before the answer, you get an error `.connect`: the message may have arrived.
- After too many messages, the package waits and tries again, up to `patience` seconds (60).
- Texts that are too long are refused before anything is sent.
- The token goes only to Meta: a file on any other host is not fetched. A file that arrives damaged is an error.
- The token on "API Setup" expires within a day. For a server, make one for a [system user](https://developers.facebook.com/documentation/business-messaging/whatsapp/access-tokens).

## Limits

- No types of its own for catalogs, orders, Flows, calls and making groups: `call`, `sendRaw` and `.other` reach them.
- Templates are written and approved in WhatsApp Manager, or through `call`.
- WhatsApp charges for some messages; the package does not count them.

## How it was checked

Every request was compared with the [OpenAPI file that Meta publishes](https://github.com/facebook/openapi): fields, types and lengths. What is newer than
that file (user ids, link buttons, asking for a place) was compared with the documentation. Of the webhooks, all 17 examples in that file are read. The shop above ran
with played webhooks: signed, wrongly signed, and sent twice.

**Not tried: WhatsApp itself**, with a real number.

## Trademarks

This is an independent client for [WhatsApp](https://www.whatsapp.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by WhatsApp or Meta. WhatsApp is a trademark of WhatsApp LLC.
