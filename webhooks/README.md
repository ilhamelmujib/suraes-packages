# webhooks

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/webhooks-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-nothing%20else-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Webhooks, both ways:** checks those that come in ([Standard Webhooks](https://www.standardwebhooks.com),
GitHub, Stripe, Slack, Shopify), and signs and sends your own, without letting anybody reach into
your network.

```sh
suraes add webhooks         # or webhooks@0.1.0
```

Needs Suraes 0.7. No other package and no service.

## Receiving

```suraes
import pkg.webhooks

let hooks = webhooks.standard([env.var("HOOK_SECRET") ?? ""])?     // whsec_… or whpk_…

app.post("/hooks") { req ->
    let body = req.text()?                  // as it came: before any JSON is read
    when hooks.check(body) { name -> req.header(name) } {
        ok(message) -> {
            queue(message.id, body)         // the same id again is the same message
            ok(web.status(204))
        }
        err(e) -> {
            log.warn().msg(e.message())
            ok(web.status(400))
        }
    }
}
```

| | the header | says when | signs an id |
|---|---|---|---|
| `webhooks.standard(secrets, endpoint: , tolerance: )` | `webhook-signature` | yes | yes |
| `webhooks.stripe(secrets, tolerance: )` | `Stripe-Signature` | yes | in the body |
| `webhooks.slack(secrets, tolerance: )` | `X-Slack-Signature` | yes | no |
| `webhooks.github(secrets)` | `X-Hub-Signature-256` | no | no |
| `webhooks.shopify(secrets)` | `X-Shopify-Hmac-Sha256` | no | no |

Where the sender says when, a message signed more than `tolerance` seconds (300) away from now is
refused, so that one somebody recorded cannot be sent again later. GitHub and Shopify do not: keep
the ids of what you have done. Give two secrets while one is changed. An empty secret is an error
at the start, not a door left open.

## Sending

```suraes
let sender = webhooks.Sender()
let to = webhooks.Endpoint(url: customer.url, secrets: [customer.secret])     // from webhooks.newSecret()

when sender.send(to, message.id, message.json)? {
    .delivered(_) -> done(message)
    .failed(why, wait) -> tryAgain(message, webhooks.waitAfter(message.tries, asked: wait))
    .gone -> turnOff(customer)
    .refused(why) -> tell(customer, why)
}
```

- `send` tries once. What comes next is yours to keep, in a table or with [jobs](../jobs/):
  `waitAfter` gives the plan of the specification, ten tries in a day, and `nil` after the last.
- `message.id` comes from `webhooks.newId()` and stays the same in every try.
- `webhooks.sign(body, id, secrets)` gives only the headers, for a client of your own.
- With a `whsk_…` key (ed25519) the receivers know only its public half, `whpk_…`; then
  `Endpoint.id` is needed.

**Addresses that customers type in** are a way into your network: `http://169.254.169.254/` is
where a cloud keeps the keys of its machines. So `send` takes only `https`, follows no redirect,
and looks at the address it is really connected to before it says a word; one of your machine, your
network, or of no use on the open internet is `.refused`. Checking the name first would not do, as
it may point elsewhere a moment later. What is left: a connection is opened and closed, and the
text of `.failed` tells a closed port from one that does not answer. Show customers only that it
failed, and where you can, send from a machine that reaches nothing inside.

## Checked

Against the published examples: ed25519 in the
[specification](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md)
and the shared secret of its libraries, [GitHub's](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries)
and [Slack's](https://docs.slack.dev/authentication/verifying-requests-from-slack/). Stripe and Shopify
publish none, so theirs were made with OpenSSL. Sending was tried against a local server for each kind
of answer, and over TLS on the internet, an expired certificate included.

**Not done:** it has not received a real webhook of Stripe, Slack, GitHub or Shopify yet; `v1a`, the
older ed25519 signature, is not read; `Retry-After` is understood in seconds, not as a date.
