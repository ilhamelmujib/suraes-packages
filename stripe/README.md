# stripe

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/stripe-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="API version" src="https://img.shields.io/badge/API-2026--09--30.endive-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A client for Stripe:** checkout pages, payments, refunds, subscriptions and webhooks. No other package.

```sh
suraes add stripe            # or stripe@0.1.0
```

Needs Suraes 0.7.

## Selling something

```suraes
import std.env
import pkg.stripe

fun main() -> Result[(), Error] {
    let shop = stripe.connect(env.var("STRIPE_KEY") ?? "")?
    let page = shop.checkout([stripe.item("T-shirt", 2000, "eur", quantity: 2)],
        success: "https://shop.example/thanks", back: "https://shop.example/cart", reference: "order-7", once: "order-7")?
    print(page.url)         // send the browser there
    ok(())
}
```

That the browser came back to `success` does not say that the money is there. The webhook does:

```suraes
app.post("/stripe") { req ->
    let body = req.text()?          // as it came, before any JSON is read
    let e = stripe.event(body, req.header("stripe-signature") ?? "", env.var("STRIPE_WEBHOOK_SECRET") ?? "")?
    if e.kind == "checkout.session.completed" || e.kind == "checkout.session.async_payment_succeeded" {
        if e.checkout().isPaid {
            ship(e.checkout().reference)
        }
    }
    ok(web.status(204))
}
```

An event can come more than once: keep each `e.id`.

## What there is

| | |
|---|---|
| `checkout`, `checkoutOf` | a page of Stripe on which somebody pays, subscribes or leaves a card |
| `portal` | a page on which a customer changes their card and ends a subscription |
| `createPayment`, `payment`, `capture`, `cancelPayment` | payments in a form of your own; `hold: true` only reserves the money |
| `refund` | all, or a part |
| `createCustomer`, `updateCustomer`, `customer`, `customersOf` | customers |
| `createPrice`, `subscribe`, `subscription`, `cancelSubscription`, `keepSubscription` | subscriptions |
| `stripe.event` | reads a webhook, when Stripe signed it |
| `get`, `post`, `delete`, `each` | everything else |

Results have the fields most programs need; the rest is in their `json`.

**More parameters** go in as Stripe's documentation writes them for `curl`:

```suraes
shop.createPayment(1250, "eur", more: ["receipt_email": "ada@example.com", "statement_descriptor_suffix": "BOOKS"])?
```

**Any other request**, into a struct of yours or as a `json.Value`:

```suraes
@derive(Json)
struct Coupon {
    id: String
    percent_off: Double?
}

let c: Coupon = shop.post("/v1/coupons", ["percent_off": "20", "duration": "once"])?

let open = shop.each("/v1/invoices", ["status": "open"]) { v ->
    print(v.get("number")?.asStr() ?? "")
    ok(())
}?
```

`each` fetches page after page, also of a search (`/v1/customers/search`).

## Paying once

A request that got no answer may have been done. It is sent again with the same key, so Stripe does it once. What that cannot see is your own program
starting over: give `once`, such as the number of the order, and for a day the second call returns what the first one made.

## Amounts

Stripe counts in the smallest unit: 1250 is 12.50 euro, but 1250 yen.

```suraes
stripe.amount("12.50", "eur")?      // 1250
stripe.amount("12.505", "eur")      // an error: nothing is rounded
stripe.amountText(1250, "jpy")      // "1250"
```

## When it says no

```suraes
when shop.createPayment(1250, "eur", customer: id, more: ["payment_method": card, "off_session": "true", "confirm": "true"]) {
    ok(p) -> print(p.status)
    err(.card(why)) -> print("{why.reason} ({why.declineCode})")
    err(e) -> print(e.message())
}
```

`e.problem()` has Stripe's code, the parameter that is wrong, and the number of the request for a question to its support.

## Limits

- Requests are written for the API of 2026-09-30 and ask for it, whatever the default of your account is. The webhook endpoint has a version of its own:
  choose the same one there.
- The `/v2` API, which takes JSON, and file uploads are not in this version.
- "Thin" events have only an id and are refused: fetch what they are about with `get`.

## How it was checked

Every function was sent to [stripe-mock](https://github.com/stripe/stripe-mock) 0.208, Stripe's own stand-in, which compares each request with the
specification of the API. Signatures of webhooks were computed by another program. Broken connections, a busy server and refused cards were played by the tests.

**Not tried: Stripe itself**, in a sandbox or live. Try your flow in a sandbox before you take money.

## Trademarks

This is an independent client for [Stripe](https://stripe.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Stripe. Stripe is a trademark of Stripe, LLC.
