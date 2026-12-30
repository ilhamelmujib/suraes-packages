# agent

An assistant that uses your functions: with limits, with a person who is asked before something that matters, and with a state that you can
keep and go on from tomorrow.

```sh
suraes add agent                # writes agent = "0.1" in suraes.toml
```

```suraes
import pkg.agent
import pkg.llm

let helper = agent.over(llm.open("anthropic:…")?, "You help the staff of a shop.")
helper.tool("find_order", "Finds an order by its number") { q: OrderNumber -> shop.find(q.number) }
helper.tool("pay_back", "Pays an order back", ask: .always) { q: OrderNumber -> shop.payBack(q.number) }

var run = helper.start("Order 7 arrived broken, please pay it back.")
helper.go(&run)?
when run.state {
    .waiting(wishes) -> …          // show them to a person; then run.allow(id) or run.refuse(id, because: "…"), and go again
    .done(answer) -> …             // run.ask("…") goes on in the same conversation
    .stopped(limit) -> …           // run.more() lets it go on
    .ready -> {}
}
```

The model is any that [`llm`](../llm) can open. For one short question without a person there is `helper.answer("…")?`.

## A person is asked first

| `ask:` | |
|---|---|
| `.never` | it only looks |
| `.always` | a person has to say yes each time |
| `.when({ a -> … })` | only sometimes, such as above an amount; gets the arguments as JSON |
| `.trusted` | it changes something, and nobody has to be asked |

A model can be talked into things by what it reads: by a mail, or by a page. So what costs money or cannot be taken back belongs behind
`.always`, whatever the instructions say.

## It can wait, and it can go on

`run` holds everything as plain values. Keep it as JSON in your database while a person thinks about it, and go on with it on another
server:

```suraes
helper.go(&run, keep: { r -> db.save(id, json.encode(r)) })?
```

`keep` is called before a function starts and after it came back. When the program ends in between, nobody knows whether the money was sent.
Then a function that only looks is called again, and for any other one a person is asked, with `.mayHaveHappened` as the reason.

## Limits

```suraes
agent.over(ai, "…", limits: Limits(steps: 15, seconds: 300.0, cost: 0.10, price: (3.0, 15.0)))
```

They count for one question. `price` is what a million tokens cost to read and to write; look it up, for prices change. It also stops when
the model calls the same thing three times with the same result. One question to the model is never cut off in the middle, so the cost can
go over by one.

## The functions of an MCP server

```suraes
helper.server(mcp.connectHttp("https://…/mcp")?)?
```

A person is asked before each function of which the server does not say that it only looks. `only:` takes some of them, and `ask:` decides for
each one.

## What it does not do

- Several agents that talk with each other.
- Functions at the same time: they are called one after the other.
- Search in what was said long ago. Of the last three questions the model sees what was called, of older ones what was said.

[`examples/shop.sur`](examples/shop.sur) asks you on the terminal; it runs without a model, too.
