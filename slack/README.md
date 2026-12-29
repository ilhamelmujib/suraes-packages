# slack

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.1" src="https://img.shields.io/badge/slack-v0.1.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Apps for Slack:** they send messages and files, and answer mentions, commands and buttons. It uses the package [websocket](../websocket/).

```sh
suraes add slack             # or slack@0.1.1
```

Needs Suraes 0.7.

## Only sending

For one channel, an [incoming webhook](https://docs.slack.dev/messaging/sending-messages-using-incoming-webhooks) is enough:

```suraes
slack.notify(env.var("SLACK_WEBHOOK") ?? "", "The backup is done.")?
```

## An app that answers

[Create an app](https://api.slack.com/apps), switch on "Socket Mode" and take its two tokens. Give it the permissions `chat:write` and
`app_mentions:read`, and subscribe it to the event `app_mention`.

```suraes
import std.env
import pkg.slack

fun main() -> Result[(), Error] {
    let app = slack.connect(env.var("SLACK_BOT_TOKEN") ?? "", appToken: env.var("SLACK_APP_TOKEN") ?? "")?
    app.run { u ->
        when u.event {
            .mention(m) -> app.send(m.channel, "Deploy {slack.esc(m.words())}?", thread: m.answerIn(), blocks: [
                slack.section("Deploy *{slack.esc(m.words())}*?"),
                slack.buttons([slack.button("Yes", "deploy", value: m.words(), look: .primary), slack.button("No", "leave")]),
            ])?
            .pressed(p) -> app.reply(p.replyTo, if p.action == "deploy" { "{slack.mention(p.user)} deploys {p.value}." } else { "Not today." }, everyone: true, replace: true)?
            .command(c) -> app.reply(c.replyTo, "You wrote {slack.esc(c.text)}.")?
            _ -> {}
        }
        ok(())
    }?
    ok(())
}
```

It runs on any machine: no address on the internet is needed. Slack ends each connection after some hours; the next one is open before that. When your
function returns an error or panics, `run` says so and goes on. `app.stop()` lets it return.

## What there is

| | |
|---|---|
| `send`, `edit`, `delete` | messages, with `thread:` and `blocks:`; `markdown: true` takes Markdown |
| `whisper` | a message that one person in the channel sees |
| `reply` | answers a command or a button |
| `react`, `unreact` | emoji at a message |
| `upload` | a file |
| `me` | who the app is |
| `call`, `each` | any other method, and lists page after page |

`send` takes the id of a channel, its `#name`, or the id of a person, for a message to them alone.

**Blocks** are the parts of a message: `section`, `fields`, `header`, `note`, `divider`, `image`, `buttons`, and `rawBlock` for all others.

**What others wrote** goes through `esc`. Without it, a `<!channel>` in it calls everybody.

**More arguments** go into `more`, with the names of [Slack's documentation](https://docs.slack.dev/reference/methods), and `call` takes any method:

```suraes
app.send("#general", "https://example.com", more: ["unfurl_links": "false"])?
let u = app.call("users.lookupByEmail", ["email": "ada@example.com"])?      // a json.Value
app.each("conversations.list", "channels", ["types": "public_channel"]) { c ->
    print(c.get("name")?.asStr() ?? "")
    ok(())
}?
```

## With an address of your own

```suraes
app.post("/slack") { req ->
    let u = slack.update(req.text()?, req.header("x-slack-request-timestamp") ?? "", req.header("x-slack-signature") ?? "", secret)?
    if let .challenge(text) = u.event {
        return ok(web.text(text))           // Slack tries the address once
    }
    queue(u)                                // Slack waits three seconds, then sends it again: `u.id` is the same
    ok(web.status(200))
}
```

A request that Slack did not sign, or more than five minutes ago, is an error.

## Good to know

- Messages of apps do not reach `run`, unless you ask with `bots: true`: two bots that answer each other never end.
- Updates come one after the other. For work that takes long, use [jobs](../jobs/) or a task of its own.
- `run` tells Slack at once that something arrived. What waits while the program is killed is lost.
- When Slack says that there were too many requests, the call waits as long as it is told, up to `patience` seconds (60).
- A message is not sent again after a broken connection, as it may have arrived. Questions, changes and deletions are.
- When a permission is missing, the error names it.

## Limits

- One workspace for each client: the sign-in with which others install your app is not in this version (`oauth.v2.access` through `call`).
- No types of its own for menus, dialogs ("modals") and shortcuts: they come as `.other(name, json)`, and `call("views.open", …)` opens a dialog.
- With Socket Mode, an app cannot be in Slack's public Marketplace.

## How it was checked

Every function was sent to a server written for this, which compares each request with the arguments on Slack's own pages. The signature is that of the
example in Slack's documentation. Connections that end, a busy Slack and wrong tokens were played by the tests.

**Not tried: Slack itself**, with a real workspace.

## Trademarks

This is an independent client for [Slack](https://slack.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Slack. Slack is a trademark of Slack Technologies, LLC, a Salesforce company.
