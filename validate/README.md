# validate

**Rules for what people type, written once:** the form shows what is wrong under each field, and the server refuses the same. No other package.

```sh
suraes add validate         # or validate@0.1.0
```

Needs Suraes 0.7.

## Quick start

The rules stand beside the type, where the app and the server both find them:

```suraes
import pkg.validate
import pkg.validate.{Fault}

@derive(Json)
struct SignUp {
    email: String
    password: String
    again: String
    age: Int

    fun faults() -> [Fault] = [
        ..validate.text("email", email, [.needed, .email]),
        ..validate.text("password", password, [.least(8), .most(100)]),
        ..validate.check("again", again == password, "is not the same as the password"),
        ..validate.number("age", age, [.atLeast(13)]),
    ]
}
```

All fields are looked at, and each says the first thing that is wrong with it.

## In a form

With [ui](../ui), under the field:

```suraes
Input(form.email, label: "E-mail", keyboard: .email, error: validate.of(form.faults(), "email")) { … }
```

Show them after the first try to send, not while somebody is still typing.

**In the user's language:** `words` says a fault as the app does. `f.code` names the rule and `f.limit` is its number.

```suraes
validate.of(faults, "password", words: { f -> ui.tn("fault.{f.code}", f.limit) })
```

## On a server

With [web](../web):

```suraes
app.post("/signup") { req ->
    let form: SignUp = req.json()?
    let faults = form.faults()
    if !faults.isEmpty {
        return ok(web.json(faults, status: 422))
    }
    …
}
```

An app that calls it with [api](../api) reads the list back: `let faults: [Fault]? = error.said()`.

Further in, `validate.passed(form.faults())?` goes on only when nothing is wrong. Its error is an `Invalid`, with the `faults` and all of them in one line as its message.

## The rules

| For | | `code` |
|---|---|---|
| a text | `.needed`: more than spaces | `needed` |
| | `.optional`: may be empty; the rules after it are for what is there. Write it first | |
| | `.least(8)`, `.most(100)`: characters | `least`, `most` |
| | `.email`, `.link` (`http` or `https`), `.day` (`2026-12-30`, a day that exists) | `email`, `link`, `day` |
| | `.among(["admin", "agent"])` | `among` |
| a whole number | `.atLeast(1)`, `.atMost(9)` | `atLeast`, `atMost` |
| a list | `size("items", items, least: 1, most: 20)` | `fewest`, `greatest` |
| anything | `check("again", again == password, "is not the same", code: "same")` | yours, or `custom` |
| a struct inside | `within("address", address.faults())`: `address.city` | |
| a list of structs | `each("items", items) { it.faults() }`: `items.0.name` | |

## Good to know

- An empty text breaks `.least(8)` and `.email` too, unless `.optional` stands before them.
- `.email` says that it looks like an address. Only a mail that arrives shows that it is one.
- A character is a Unicode code point, as `count` counts: a family emoji is several.
- What only a database knows ("this name is taken") is not a rule: ask it after these passed.

[`examples/helpdesk`](../examples/helpdesk) and its [app](../examples/helpdesk-mobile) share their rules this way.
