# shopify

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/shopify-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A shop without writing GraphQL:** products, stock that is booked exactly once, orders from paid to sent, exports of everything, carts for customers, and webhooks whose signature is checked.

```sh
suraes add shopify           # or shopify@0.1.0
```

Needs Suraes 0.7.

## For the people of the shop

```suraes
import std.env
import pkg.shopify

fun main() fails {
    let sh = shopify.connect("my-shop", id: env.var("SHOPIFY_ID") ?? "", secret: env.var("SHOPIFY_SECRET") ?? "")?
    for o in sh.orders(search: "financial_status:paid fulfillment_status:unfulfilled")? {
        print("{o.name} for {o.address?.name ?? "nobody"}: {o.total}")
        sh.ship(o, number: "00340434", company: "DHL", tells: true)?
    }
    print(sh.adjust("TEA-1", -2)?)
}
```

`id` and `secret` belong to an [app](https://dev.shopify.com/dashboard) of your organization that is installed in the shop. Shopify's tokens for it last a day; the package asks for them itself. With a token of your own, give `token:` or set `SHOPIFY_ACCESS_TOKEN`.

## Products

`save` makes a product or changes the one with this handle, so a program can run again without harm. What you leave out stays as it is:

```suraes
let price = decimal.parse("12.50").unwrap()
sh.save("warm-tea", title: "Warm tea", tags: ["tea"], variants: [
    shopify.NewVariant(options: ["Size": "S"], price: price, sku: "TEA-S"),
    shopify.NewVariant(options: ["Size": "M"], price: price, sku: "TEA-M"),
])?
```

**A list of tags or variants replaces the one that is there**: variants that are not in it are deleted. Money is `Decimal`, never a fraction in binary.

## Stock

| | |
|---|---|
| `stock("TEA-S")` | how many there are at each place |
| `adjust("TEA-S", -2)` | two fewer, once: also when the answer is lost and it is sent again |
| `adjust("TEA-S", -2, key: job.id)` | once, also when your job runs again within 24 hours |
| `setStock("TEA-S", 40, was: 38)` | nothing changes if somebody has bought one meanwhile: the error `has("CHANGE_FROM_QUANTITY_STALE")` |

If something lies at several places, `at:` says which, by name.

## All of it

Shopify writes long lists into one file, which costs hardly any points. `export` starts this, waits, fetches the file and reads it piece by piece. Each thing comes with what belongs to it:

```suraes
let all = "\{ products \{ edges \{ node \{ id title variants \{ edges \{ node \{ sku price \} \} \} \} \} \} \}"
sh.export(all) { p, variants ->
    print("{p.get("title")?.asStr() ?? ""}: {variants.count}")
    true
}?
```

## For customers

`store` is what the customers of a shop may see. It also works without a token:

```suraes
let st = shopify.store("my-shop", country: "DE", language: "DE")?
let tea = st.find("warm tea")?[0]
let cart = st.newCart(choices: [tea.choices[0].id: 2])?
print("{cart.total}: {cart.link}")        // where the customer pays
```

`add`, `change` and `discount` do the rest. If there were fewer than wanted, Shopify puts fewer into the cart and says so in `cart.warnings`. Whoever knows `cart.id` has the cart, so treat it as a secret.

## Webhooks

`sh.subscribe("ORDERS_CREATE", "https://example.com/shopify")` asks for them, once. With the package [web](../web/):

```suraes
server.post("/shopify") { req ->
    let body = req.text()?
    let ok(e) = shopify.event(body, secret: secret, header: { req.header(it) }) else {
        return ok(web.status(401))
    }
    print("{e.topic} at {e.shop}: {e.thing()}")
    ok(web.status(200))
}
```

Answer within five seconds and do the work afterwards. Shopify tries again eight times in four hours, with the same `e.id`, and **then deletes the subscription**. `old:` takes the secret from before, for the hour after you change it.

## Everything else

`query` answers with a struct of yours, `change` makes an error of Shopify's `userErrors`, and `each` goes through any list:

```suraes
@derive(Json)
struct Shop { name: String, currencyCode: String }
@derive(Json)
struct Answer { shop: Shop }

let a = sh.query[Answer]("\{ shop \{ name currencyCode \} \}")?
sh.each("collections", "id title") { c ->
    print(c.get("title")?.asStr() ?? "")
    true
}?
```

Also there: `products`, `eachProduct`, `product`, `delete`, `locations`, `eachOrder`, `order`, `cancel`, `customers`, `tag`, `setField` and `exportTo`.

## Good to know

- Shopify gives a shop so many points a second, and each question costs some. The package learns what yours cost and waits before Shopify says no, for at most `patience` seconds (60). Then the error is `.busy(seconds)`.
- If a page is too costly, it asks for smaller ones.
- What must not happen twice is **never sent twice** by itself: `ship`, `cancel`, `delete`, `add` and your own `change`. When the answer is lost, you get an error `.connect`.
- The token goes only to your shop, and not along with a redirect.
- Orders older than 60 days need the scope `read_all_orders`, and names and addresses of customers need Shopify's [permission](https://shopify.dev/docs/apps/launch/protected-customer-data).
- An app for shops of others gets its tokens by OAuth, which is not in here. Give the result as `token:`.

## How it was checked

Reading was tried **with a real shop**, the demo that Shopify's documentation asks: products, orders, customers, places and stock. Carts were filled, changed and read at Shopify's [mock.shop](https://mock.shop). Neither needs an account.

All 30 kinds of requests in the tests fit [Shopify's schema](https://shopify.dev/docs/api/admin-graphql/2026-10) for version 2026-10, and none uses anything deprecated. Lost answers, missing points, tokens that end early and an export of 60 000 lines ran against a server of our own.

**Not tried: changing anything in a real shop**, a real export, a token for an app, and a webhook that Shopify signed. All of these need an account.

## Trademarks

This is an independent client for [Shopify](https://www.shopify.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Shopify. Shopify is a trademark of Shopify Inc.
