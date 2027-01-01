# discord

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.1" src="https://img.shields.io/badge/discord-v0.1.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Apps for Discord:** slash commands, buttons, menus and forms, messages with embeds and files, and what happens on a server. It uses the package
[websocket](../websocket/).

```sh
suraes add discord           # or discord@0.1.1
```

Needs Suraes 0.7.

## Only sending

For one channel, a [webhook](https://support.discord.com/hc/en-us/articles/228383668) is enough:

```suraes
discord.notify(env.var("DISCORD_WEBHOOK") ?? "", "The backup is done.")?
```

## An app that answers

[Create an app](https://discord.com/developers/applications), take the token from its page "Bot", and invite it with the scopes `bot` and
`applications.commands`.

```suraes
import std.env
import pkg.discord

fun main() -> Result[(), Error] {
    let app = discord.connect(env.var("DISCORD_TOKEN") ?? "")?
    app.commands([
        discord.command("deploy", "Puts a version online", [discord.option("version", "Which one")]),
    ])?
    app.run { e ->
        when e {
            .command(c) -> app.reply(c.asked, "Deploy {discord.esc(c.text("version"))}?", rows: [
                discord.buttons([discord.button("Yes", "deploy:{c.text("version")}", look: .success), discord.button("No", "leave")]),
            ], quiet: true)?
            .pressed(p) -> app.change(p.asked, if p.id == "leave" { "Not today." } else { "On its way." }, clear: true)?
            .message(m) -> print("{m.author.name}: {m.text}")
            _ -> {}
        }
        ok(())
    }?
    ok(())
}
```

It runs on any machine: no address on the internet is needed. When the connection breaks, the app goes on where it was and gets what it missed,
unless it was away for minutes.
`app.stop()` lets `run` return.

**Discord waits three seconds** for an answer. For work that takes longer, say so first:

```suraes
app.later(c.asked)?
app.reply(c.asked, report()?)?
```

Commands, buttons and forms are therefore worked on side by side. What they share needs a `Mutex`. Messages and everything else come one after the other.

## What there is

| | |
|---|---|
| `send`, `edit`, `delete` | messages, with `embeds:`, `rows:`, `files:` and `answer:` |
| `direct` | the channel for messages to one person |
| `react`, `unreact` | emoji at a message |
| `commands` | the commands of the app, on all servers or on one |
| `reply`, `later` | answer a command, a button or a form; `quiet: true` for the one who asked |
| `change` | changes the message with the button |
| `show` | a form, which comes back as `.submitted` |
| `suggest` | what fits while somebody types |
| `call` | any other method |

**Rows** stand under a message: `buttons([button(…), link(…)])`, `menu(id, choices)`, `picker(id, .people)`, and `rawRow` for all others.

**Embeds** are framed boxes: `Embed(title: "Order 7", text: "Two teapots", color: 0x5865F2, fields: [("Status", "open")])`.

**What `run` hears of** is in `listen:`: `.messages`, `.contents`, `.reactions`, `.servers`, `.members`, `.voice`. Without `.contents`, the text of a message is
empty, unless it calls the app or is to it alone; `.contents` and `.members` have to be switched on at the page of the app.

**Everything else** goes through `call` and `.other`, with the names of [Discord's documentation](https://discord.com/developers/docs):

```suraes
app.call("PUT", "/guilds/{server}/members/{user}/roles/{role}")?
app.send(channel, "Shh", more: ["flags": "4096"])?
```

## With an address of your own

```suraes
app.post("/discord") { req ->
    let ok(e) = discord.update(req.text()?, req.header("x-signature-timestamp") ?? "", req.header("x-signature-ed25519") ?? "", publicKey) else {
        return ok(web.status(401))              // Discord tries that too
    }
    if let .ping = e {
        return ok(web.json(["type": 1]))          // Discord tries the address
    }
    queue(e)                                    // answer it with `reply`, within three seconds
    ok(web.status(202))
}
```

## Good to know

- `@everyone` and roles in a text call nobody, unless you say `loud: true`. So a name that somebody chose cannot wake the whole server.
- A message whose answer got lost is sent again and still appears once: Discord knows it by a number.
- The app waits before Discord has to say that there were too many requests, up to `patience` seconds (60).
- Messages of bots do not reach `run`, unless you ask with `bots: true`.
- Commands on all servers can take a while to appear. While you try things out, give `commands` the `server:`.
- Discord takes the token away after a thousand new sessions in a day. `run` stops with an error before that.
- When 10,000 events wait for `work`, newer ones are lost, and it says so.

## Limits

- One connection: enough for 2,500 servers. No sharding.
- No voice, and no types of its own for the newer layouts of messages ("Components V2"): `rawRow` and `more` reach them.
- No sign-in with Discord; for that see [oauth](../oauth/).

## How it was checked

Every request was compared with the OpenAPI file that Discord publishes: paths, fields, types and lengths. The connection for events was played after Discord's
guide: it ended with and without a code, stayed silent, lost its session and asked for a new one, and each message that it sent arrived once.

**Not tried: Discord itself**, with a real app.

## Trademarks

This is an independent client for [Discord](https://discord.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Discord. Discord is a trademark of Discord Inc.
