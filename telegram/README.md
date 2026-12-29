# telegram

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/telegram-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="Bot API" src="https://img.shields.io/badge/Bot%20API-10.5-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Bots for Telegram:** they answer messages and buttons, and send texts, pictures and files. No other package.

```sh
suraes add telegram          # or telegram@0.1.0
```

Needs Suraes 0.7, and a token: write `/newbot` to [@BotFather](https://t.me/BotFather).

## A bot

```suraes
import std.env
import pkg.telegram

fun main() -> Result[(), Error] {
    let bot = telegram.connect(env.var("TELEGRAM_TOKEN") ?? "")?
    bot.run { u ->
        when u.event {
            .message(m) -> {
                let (name, rest) = m.command() ?? ("", m.text)
                if name == "start" {
                    bot.send(m.chat.id, "Tea or coffee?", buttons: [[telegram.button("Tea", "tea"), telegram.button("Coffee", "coffee")]])?
                } else {
                    bot.send(m.chat.id, "You said: {rest}", answers: m.id)?
                }
            }
            .pressed(p) -> bot.answer(p.id, text: "One {p.data}, please!")?
            _ -> {}
        }
        ok(())
    }?
    ok(())
}
```

It runs on any machine: no address on the internet is needed. When your function returns an error or panics, `run` says so and goes on with the next
update. `bot.stop()` lets it return.

Updates come one after the other. For work that takes long, put it into [jobs](../jobs/) or a task of its own.

## Sending

| | |
|---|---|
| `send` | a text, with `buttons:`, `answers:` (a message), `silent:`, `topic:`, `html:` |
| `sendFile` | a file, picture, video, piece of music, recording or animation |
| `edit`, `delete`, `react` | change, delete, or put an emoji to a message |
| `typing` | shows "typing…" |
| `answer` | answers the press of a button |
| `download` | fetches a file that somebody sent |
| `setCommands`, `me` | the menu of commands, and who the bot is |
| `call` | any other method |

```suraes
bot.sendFile(chat, .path("report.pdf"), text: "The report of December")?
bot.sendFile(chat, .bytes(png, name: "chart.png"), kind: .photo)?
bot.sendFile(chat, .id(m.file?.id ?? ""), kind: .photo)?          // sends on what somebody sent, without fetching it
```

`chat` is the id of a chat, which is a text here, or the `@name` of a public channel.

**Formatting** is HTML. Put what others wrote through `esc`, so that a `<` in it breaks nothing:

```suraes
bot.send(chat, "<b>{telegram.esc(title)}</b>\n<a href=\"https://example.com\">Read it</a>", html: true)?
```

**Long texts:** a message holds 4096 characters. `pieces` cuts at the ends of lines, or at spaces:

```suraes
for part in telegram.pieces(report) {
    bot.send(chat, part)?
}
```

**More parameters** go into `more`, with the names of [Telegram's documentation](https://core.telegram.org/bots/api), and `call` takes any method:

```suraes
bot.send(chat, "https://example.com", more: ["link_preview_options": "\{\"is_disabled\":true\}"])?
let n = bot.call("getChatMemberCount", ["chat_id": chat])?      // a json.Value
```

## With a webhook

```suraes
bot.setWebhook("https://example.com/telegram", secret)?      // once

app.post("/telegram") { req ->
    let u = telegram.update(req.text()?, req.header("x-telegram-bot-api-secret-token") ?? "", secret)?
    handle(bot, u)
    ok(web.status(200))
}
```

An update without the right secret is an error. Without a secret, anybody who finds the address could speak to your bot in the name of others.

## Good to know

- When Telegram says that there were too many messages, the call waits as long as it is told, up to `patience` seconds (60).
- A message is not sent again after a broken connection, as it may have arrived. Changes, deletions and questions are.
- `isBlocked()` says that somebody stopped the bot: do not write there again. `.moved(id)` is the new id of a group.
- `edit` with the same text as before is no error.
- The token is part of every address, so it is taken out of the errors.

## Limits

- One program at a time can `run` with a token. A second one gets the error "Conflict".
- No types of its own for payments, inline mode, stickers and the management of groups: they come as `.other(name, json)`, and `call` sends them.
- Several files in one message, and thumbnails, are not in this version. Telegram takes files up to 50 MB and gives up to 20 MB; a Bot API server of your
  own (`endpoint:`) moves larger ones.

## How it was checked

Every function was sent to a server written for this, which compares each request with the tables of methods and parameters on Telegram's own page
(Bot API 10.5). A Telegram that is busy, breaks off, or says no was played by the tests.

**Not tried: Telegram itself**, with a real bot.

## Trademarks

This is an independent client for [Telegram](https://telegram.org/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Telegram. Telegram is a trademark of Telegram FZ-LLC.
