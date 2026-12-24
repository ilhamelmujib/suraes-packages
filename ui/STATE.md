# State in a ui app

How an app made with [`ui`](README.md) keeps what it knows, and where each piece goes.
There is one rule, four words, and one optional pattern for screens that grow.

## The rule

**A screen shows its signals. Work a value out; never keep a copy of it.**

1. **A screen is a function.** It makes its signals once and returns a render function.
   After every tap, edit, or answer from the network, `ui` runs the render function again.
2. **Whatever can be worked out from signals is worked out in the render function,** or in
   a plain function it calls. A total, a filtered list, a "can submit" flag, and a label
   are not state. Do not put them in a second signal.
3. **Work that waits goes through `ui.background`,** and its answer is `set` into a
   signal. Signals are written in three places only: where the user did something, in
   a timer, and where such an answer arrives.
4. **What more than one screen reads lives in one place,** a store, which is made once
   and handed to each screen.

The second point is the one that matters. A copy has to be kept in step with its source
by hand, and the day one `set` is forgotten the screen shows two values that disagree.
A value that is worked out cannot disagree with anything.

```suraes
// Wrong: `due` is a copy. Every place that changes the items or the discount must
// remember to set it too.
let due = signal(0)
PlainButton("Add tea") {
    items.update { it + [tea] }
    due.set(total(items.get()) - discount.get())
}

// Right: `due` is worked out where it is shown.
return {
    let due = total(items.get()) - discount.get()
    Text("To pay: {due} cents")
}
```

This costs less than it looks. The render function runs again in any case, and it should
stay cheap: it builds a description of the screen, and `ui` paints only what changed. If working a value out is slow (sorting ten thousand rows), do it in
`ui.background` and keep the *result* in a signal. That is rule 3, not an exception to
rule 2.

The components (`pkg.ui.Button`, `pkg.ui.Input`, …) follow the same rule: each is a function that shows the
value it is given and calls back with the next one; none keeps a signal of its own.

## The words

| Word | What it is | In code |
|---|---|---|
| **screen** | A function that returns a render function. One per file once they grow | `fun cartScreen(store: Store) -> () -> Node` |
| **signal** | One value that the screen shows and the user can change | `let busy = signal(false)` |
| **store** | The signals that more than one screen reads, in one class, made once | `class Store { items: Signal[[Item]] … }` |
| **rules** | Plain functions and types with no `ui` in them: what a total is, what a tap does to the data | `fun total(items: [Item]) -> Int` |

A module that talks to a server is named for what it reaches (`api.sur` in
[helpdesk-mobile](../examples/helpdesk-mobile)), and its functions simply wait. The
screen decides that they run in the background.

These words are plain on purpose. An app made with `ui` has no view models, no state
holders, no reducers, and no dependency container to learn: a function, a few values, and
a class to pass around.

## A whole screen

```suraes
import pkg.ui
import pkg.ui.{Node, Signal, signal, Column, Row, Text, PlainButton, Field}
import cart.{Item, total, reduce}

/// What more than one screen reads: made once in `uiMain`, handed to each screen.
class Store {
    items: Signal[[Item]]
    coupon: Signal[String]
}

/// Asks the server what a coupon is worth. It waits, so screens call it in the background.
fun couponValue(code: String) -> Result[Int, String] {
    if code == "WELCOME" { ok(500) } else { err("no such coupon") }
}

fun cartScreen(store: Store) -> () -> Node {
    let discount = signal(0)
    let busy = signal(false)
    let problem = signal("")
    let apply = {
        let code = store.coupon.get()
        busy.set(true)
        ui.background({ couponValue(code) }) { answer ->
            busy.set(false)
            when answer {
                ok(cents) -> discount.set(cents)
                err(m) -> problem.set(m)
            }
        }
    }
    return {
        let items = store.items.get()
        let due = total(items) - discount.get()
        Column([
            Text("{items.count} items"),
            Text("To pay: {due} cents", size=22, bold=true),
            Field(store.coupon.get(), placeholder="Coupon") { s -> store.coupon.set(s) },
            PlainButton(if busy.get() { "Checking…" } else { "Apply" }) { apply() },
            Text(problem.get(), color="danger"),
            Row([
                PlainButton("Add tea") { store.items.update { reduce(it, .add(Item(name="tea", cents=450))) } },
                PlainButton("Empty") { store.items.update { reduce(it, .clear) } },
            ], gap=8),
        ], gap=10, padding=16)
    }
}

@export("suraes_ui_main")
public unsafe fun uiMain() {
    let store = Store(items=signal([Item(name="mug", cents=1200)]), coupon=signal(""))
    ui.run(cartScreen(store))
}

fun main() {
    unsafe { uiMain() }
}
```

Three signals belong to the screen (`discount`, `busy`, `problem`), two belong to the
store, and `due`, the item count, and the button's label are worked out.

## When a screen grows: intents

A screen with many buttons ends up with many small pieces of code that each change the
data a little. Gather them. Write down everything the user can do as an `enum`, and put
what each one does to the data in one function, in a module without `ui`:

```suraes
/// One line of the cart.
public struct Item {
    public name: String
    public cents: Int
}

/// Everything a user can do to the cart.
public enum Intent {
    add(Item)
    remove(name: String)
    clear
}

/// The sum of the items, in cents.
public fun total(items: [Item]) -> Int = items.map { it.cents }.sum()

/// The cart after `intent`. It reads nothing else and changes nothing else.
public fun reduce(items: [Item], intent: Intent) -> [Item] = when intent {
    .add(item) -> items + [item]
    .remove(name) -> items.filter { it.name != name }
    .clear -> []
}
```

The screen then says *what happened* (`reduce(it, .clear)`) and not how the data changes.
`reduce` is an ordinary function of values, so a test needs no window, no simulator, and
no fake:

```suraes
import cart.{Item, total, reduce}

@test
fun removesByName() {
    let items = [Item(name="mug", cents=1200), Item(name="tea", cents=450)]
    assertEq(total(reduce(items, .remove("mug"))), 450)
}
```

The compiler checks that `reduce` covers every intent, so a new button cannot be
forgotten there.

The [voice-feed](../examples/voice-feed) example takes this one step further: its
`reduce` also returns the work to start (*effects*, as values), and a small `Store`
runs them and sends what comes of them back as intents.

Use this when a screen has earned it. A sign-in form with three fields is clearer with
three signals.

## Where the files go

```
src/
  main.sur          the window, the store, the routes
  store.sur         the Store class
  cart/
    screen.sur      cartScreen
    rules.sur       Item, Intent, total, reduce
  orders/
    screen.sur
    rules.sur
  api.sur           the calls to the server
tests/
  cart_test.sur     tests of cart/rules.sur
```

Folders are named for what the app does (`cart`, `orders`), not for kinds of code
(`screens`, `models`). A small app needs none of them: helpdesk-mobile is three files.

## Prior art

None of this is new, and `ui` did not invent it.

- **Work it out, don't copy it** is what every toolkit built on signals came to teach:
  Svelte ([`$derived`](https://svelte.dev/docs/svelte/$derived)), Solid, Angular, and
  Leptos, and React in
  [You Might Not Need an Effect](https://react.dev/learn/you-might-not-need-an-effect).
  `ui` has it easier than they do: it has no effects at all, and a render function that
  simply runs again.
- **Intents and `reduce`** are [The Elm Architecture](https://guide.elm-lang.org/architecture/)
  (its messages and `update`), which Redux, Iced (Rust), Bubble Tea (Go), and Lustre
  (Gleam) also follow, under the names that MVI gave them. In Elm the whole app is one
  model; here it is a pattern for the screens that need it.
- **Rules without `ui` in them** is the old advice to keep decisions apart from input and
  output, so that they can be tested alone.
