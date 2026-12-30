# human

Keeps robots from sending your forms, without pictures to click and without asking another company.

```sh
suraes add human                # writes human = "0.1" in suraes.toml
```

```suraes
import pkg.human

let gate = human.gate(settings.secret)
gate.routes(&app)                                  // the puzzle and the script that solves it

// in the form
"<form method=\"post\">… {gate.field()} <button>Send</button></form>"

// when it comes in
gate.check(form["human"] ?? "")?
```

The browser of each visitor solves a small puzzle while the form is filled in. For one person that is a moment of work which nobody
notices; one who sends a hundred thousand forms needs a day of a computer for it. It is a price and no lock: a robot that is willing to
pay gets in. `ratelimit` stops one address that sends very many.

- It starts when the cursor comes into the form, in a worker, so the page stays quick. Who presses the button sooner waits for the rest.
- Each solution counts once and for twenty minutes. A form that was open longer gets a new puzzle by itself.
- Nothing is stored in the browser, and nothing is told to anybody.
- Without JavaScript it does not work; `field(without:)` says so in your words.

## How much work

`work:` is the largest number that has to be tried, 300,000 unless you say otherwise: on average half a second or less on a laptop. An old
phone needs several times as long. `gate.routes(&app, workFor: { req -> … })` asks more of some, such as of an address that sent many
forms today; 0 is the usual.

## Several servers

They need the same secret, and have to share which solutions were used:

```suraes
human.gate(secret, first: { id, until -> … })      // true when `id` was not there before; keep it until then
```

## From an app

An app gets the puzzle from `/human/puzzle`, and `human.solve(puzzle)` gives what belongs into the field `human`.

The puzzles are those of version 1 of [ALTCHA](https://altcha.org), so its other clients can solve them as well. With a policy for
scripts (`secure`), the page has to allow scripts and workers of your own server.

[`examples/guestbook.sur`](examples/guestbook.sur) is a guest book to try.
