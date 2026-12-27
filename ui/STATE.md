# State in a ui app

How an app made with [`ui`](README.md) keeps what it knows, and where each piece goes. This is
the standard for apps in suraes: every new project, example and template follows it.

In a few words: **each screen is MVI** (`Intent` → `reduce` → `State`, and work as an `Effect`), **the layers
follow Clean Architecture** (`app → feature → domain ← data → core`), and **data that screens share has one
source**, the repository, which tells every screen when something changed.

There is one rule, and three ways to write a screen. Start with the first, and move on only when
the screen asks for it:

| The screen | Write it with | Example |
|---|---|---|
| shows and changes a few values | **variables** | settings, a sign-in form |
| changes the same data in many ways, at once | **intents**: an enum and a pure `reduce` | a cart, an editor |
| starts work whose answer comes later | a **`Store`**: intents, and effects | a feed, a search, a chat |

One app has all three. A screen is not better for having a `Store`.

## The rule

**A screen shows its state. Work a value out; never keep a copy of it.**

1. **A screen is a function.** It declares its state once, a `var` for each value, and returns a render function.
   After every tap, edit, or answer from the network, `ui` runs the render function again.
2. **Whatever can be worked out from the state is worked out in the render function,** or in
   a plain function it calls. A total, a filtered list, a "can submit" flag, and a label
   are not state. Do not put them in a second variable.
3. **Work that waits goes through `ui.background`,** and its answer is put into a
   variable. State is written in three places only: where the user did something, in
   a timer, and where such an answer arrives.
4. **What more than one screen reads lives in one place,** an object which is made once
   and handed to each screen.

The second point is the one that matters. A copy has to be kept in step with its source
by hand, and the day one change is forgotten the screen shows two values that disagree.
A value that is worked out cannot disagree with anything.

```suraes
// Wrong: `due` is a copy. Every place that changes the items or the discount must
// remember to set it too.
var due = 0
PlainButton("Add tea") {
    items.push(tea)
    due = total(items) - discount
}

// Right: `due` is worked out where it is shown.
return {
    let due = total(items) - discount
    Text("To pay: {due} cents")
}
```

This costs less than it looks. The render function runs again in any case, and it should
stay cheap: it builds a description of the screen, and `ui` paints only what changed. If working a value out is slow (sorting ten thousand rows), do it in
`ui.background` and keep the *result* in a variable. That is rule 3, not an exception to
rule 2.

The components (`pkg.ui.Button`, `pkg.ui.Input`, …) follow the same rule: each is a function that shows the
value it is given and calls back with the next one; none keeps a state of its own.

## The words

| Word | What it is | In code |
|---|---|---|
| **component** | A function that sets up its state and returns the closure that draws it (`Component` is that closure's type, `() -> Node`) | `fun counter() -> Component` |
| **screen** | The component that fills the window. One per file once they grow | `fun cartScreen(cart: Cart) -> Component` |
| **state** | A value that the screen shows and the user can change | `var isBusy = false` |
| **shared object** | The values that more than one screen reads, in one class, made once and named for what it holds | `class Cart { items: [Item] … }` |
| **signal** | One value that is handed on by itself, to a function that shows it and changes it | `signal(false)`, `Signal[Bool]` |
| **rules** | Plain functions and types: what a total is, what a tap does to the data | `fun total(items: [Item]) -> Int` |
| **intent** | Something that happened, as a value of an enum | `.retryPressed`, `.searched(answer)` |
| **effect** | Something to be done, as a value of an enum | `.search("batik")` |
| **`Store`** | What holds one screen's state and runs its effects | `ui.store(SearchState(), reduce, { e, to -> … })` |

A module that talks to a server is named for what it reaches (`helpdesk.sur` in
[helpdesk-mobile](../examples/helpdesk-mobile)), and its functions simply wait. The
screen decides that they run in the background.

There are no view models, state holders or dependency container to learn: a function, a few
values, and a class to pass around.

## A screen with variables

```suraes
import pkg.ui
import pkg.ui.{Component, Column, Row, Text, PlainButton, Field}
import rules.{Item, total, reduce}

/// What more than one screen reads: made once in `main`, handed to each screen.
class Cart {
    public items: [Item] = []
    public coupon: String = ""
}

/// Asks the server what a coupon is worth. It waits, so screens call it in the background.
fun couponValue(code: String) -> Result[Int, String] {
    if code == "WELCOME" { ok(500) } else { err("no such coupon") }
}

fun cartScreen(cart: Cart) -> Component {
    var discount = 0
    var isBusy = false
    var problem = ""
    let apply = {
        let code = cart.coupon
        isBusy = true
        ui.background({ couponValue(code) }) { answer ->
            isBusy = false
            when answer {
                ok(cents) -> discount = cents
                err(m) -> problem = m
            }
        }
    }
    return {
        let due = total(cart.items) - discount
        Column(gap: 10, padding: 16) [
            Text("{cart.items.count} items")
            Text("To pay: {due} cents", size: 22, bold: true)
            Field(cart.coupon, placeholder: "Coupon") { s -> cart.coupon = s }
            PlainButton(if isBusy { "Checking…" } else { "Apply" }) { apply() }
            if problem != "" { Text(problem, color: "danger") }
            Row(gap: 8) [
                PlainButton("Add tea") {
                    cart.items = reduce(cart.items, .add(Item(name: "tea", cents: 450)))
                }
                PlainButton("Empty") { cart.items = reduce(cart.items, .clear) }
            ]
        ]
    }
}

fun main() {
    let cart = ui.kept(Cart(items: [Item(name: "mug", cents: 1200)]))
    ui.run(cartScreen(cart))
}
```

Three values belong to the screen (`discount`, `isBusy`, `problem`), two belong to the
cart, and `due`, the item count, and the button's label are worked out.

What a screen draws is imported by name and written without `ui.` (`Column`, `Text`, `PlainButton`);
what it does keeps the prefix, which says whose it is (`ui.background`, `ui.after`, `ui.haptic`).

Things to know about a variable that is state:

- **Declare it in the screen, not in the render function,** which runs again after every event and
  would start it again.
- **Work in the background gets a copy.** `let code = cart.coupon` before `ui.background`: the
  compiler refuses a job that reads a variable the screen may change meanwhile.
- **Hot reload keeps it** (`suraes app dev`) when the function ends with the render function and
  uses the variable there. An object for several screens is kept when it is made with `ui.kept`,
  which is for data only: a closure in it stays that of the code before.
- **A signal is for a value that is handed on by itself:** a function that gets a `Signal[Bool]` can
  show it and change it. A closure that changes the variable (`{ v -> isOpen = v }`) often says
  it as well.

## When a screen grows: intents

A screen with many buttons ends up with many small pieces of code that each change the
data a little. Gather them. Write down everything the user can do as an `enum`, and put
what each one does to the data in one function:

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
import rules.{Item, total, reduce}

@test
fun removesByName() {
    let items = [Item(name: "mug", cents: 1200), Item(name: "tea", cents: 450)]
    assertEq(total(reduce(items, .remove("mug"))), 450)
}
```

The compiler checks that `reduce` covers every intent, so a new button cannot be
forgotten there.

Use this when a screen has earned it. A sign-in form with three fields is clearer with
three variables.

## When work waits: a `Store`

Once a screen asks a server for something, more can go wrong than a wrong value: the answer to an
old question arrives after the newer one, the screen is gone when it comes, "loading" stays on
after a failure. A `Store` takes care of those. Its `reduce` returns the next state *and* what is
to be done, as values (*effects*); the store runs them, and what comes of them is sent back as
intents. This is the whole of [`examples/search.sur`](examples/search.sur) but for its list of
cities:

```suraes
/// All the screen knows.
struct SearchState {
    words: String = ""
    found: Load[[String], String] = .idle
}

/// Everything that can happen to it.
enum SearchIntent {
    typed(String)
    typingPaused
    retryPressed
    searched(Result[[String], String])
}

/// What it can ask to be done.
enum SearchEffect {
    waitForPause
    search(String)
    stop
}

fun reduce(s: SearchState, i: SearchIntent) -> (SearchState, [SearchEffect]) {
    var n = s
    when i {
        .typed(words) -> {
            n.words = words
            if words.trim() == "" {
                n.found = .idle
                return (n, [.stop])
            }
            return (n, [.waitForPause])
        }
        .typingPaused | .retryPressed -> {
            n.found = s.found.started()
            return (n, [.search(s.words.trim())])
        }
        .searched(answer) -> n.found = s.found.ended(answer)
    }
    (n, [])
}

/// The screen. `find` waits for its answer, so it runs off the UI thread.
fun searchScreen(work: Work, take find: (String) -> Result[[String], String]) -> Component {
    let store = ui.store(SearchState(), reduce, { e: SearchEffect, to ->
        when e {
            .waitForPause -> to.after("search", 0.4, .typingPaused)
            .search(words) -> to.latest("search", work, { find(words) }) { r -> .searched(r) }
            .stop -> to.drop("search")
        }
    })
    return {
        let s = store.now()
        Column([
            Field(s.words, placeholder: "A city", label: "Search cities", key: "words") { t -> store.send(.typed(t)) },
            when s.found {
                .idle -> Text("Search for a city.")
                .loading(nil) -> Spinner(label: "Searching")
                .failed(problem, _) -> Column([Text(problem), PlainButton("Try again") { store.send(.retryPressed) }], gap: 8)
                // (one on its way leaves what was found on the screen)
                .loading(some(l)) | .ready(l) -> if l.isEmpty { Text("No city by that name.") } else { ListView(l.count, itemHeight: 44) { i -> Text(l[i]) } }
            },
        ], gap: 12, padding: 16)
    }
}
```

What the store does for the screen:

| | |
|---|---|
| `to.latest("search", work, { job }) { r -> intent }` | Runs `job` off the UI thread. Only the newest thing by that name counts: a late answer to an older one is dropped |
| `to.after("search", 0.4, intent)` | Sends `intent` later, unless something else by that name comes first. Typing that goes on starts the wait again |
| `to.drop("search")` | What is on its way by that name is not heard of. The request itself runs to its end |
| `store.close()` | The screen is gone: nothing is heard any more, and what its effects held is freed. Call it in `nav.onClose` |

A request that has to be heard whatever comes after it (a like, a message that is sent) goes
through `work.run({ job }) { r -> to.send(…) }`, without a name.

`Work` is made once for the whole app and handed to each screen. `ui.work { … }` takes a function
that runs after each piece of work and before its screen hears of it: the place to keep a sign-in
that a request renewed, or to leave when it is over.

`Load` is one value for something that is fetched: `idle`, `loading`, `ready` or `failed`. Three
fields (`isLoading`, `problem`, `result`) can say "loading" and "failed" at once; one `Load` cannot.
`started()` and `ended(result)` move it on, and `value()` is what there is to show, also while it is
asked for again.

The test is as plain as before. What is asked for is a value too, so nothing has to be faked:

```suraes
@test
fun typingWaits() {
    let (s, asked) = reduce(SearchState(), .typed("ban"))
    assertEq(s.words, "ban")
    assertEq("{asked}", "[waitForPause]")
}
```

## What several screens show

A story is on Home, on its author's profile and in a search. Each of those screens has its own list, so a
story that is edited on one would be old on the others. A callback from each screen to each other one
does not hold: the next screen is forgotten.

The repository is the one that knows. It makes the change, so it says so, once, and every screen that shows
the thing follows:

```
repository ── writes down ──▶ log ── ui.changes ──▶ store.follow ──▶ .storyChanged(c) ──▶ reduce
```

1. **What can change is an enum in `domain`,** with what it does to a value:
   `enum StoryChange { edited(Story), deleted(id: String), commented(id: String, by: Int) }`.
2. **The repository writes a change down when the server has agreed to it,** in a log that all repositories
   share. They run off the UI thread, so the log is a list in a `Mutex`.
3. **The app makes one `Changes` from the log** and delivers it after each piece of work. A screen hears of
   a change before it hears that its own request is done:

   ```suraes
   let changes = ui.changes({ log.take() })
   let work = ui.work({ changes.deliver() })
   ```
4. **A screen that shows the thing follows,** and stops by itself when its store is closed:

   ```suraes
   store.follow(changes) { c -> .storyChanged(c) }
   ```
5. **`reduce` puts it into the state,** like anything else that happens. It is pure, so a test sends the
   intent and looks: which page is on show when the story before it goes is a rule of that screen.

Pages that are on their way while something changes may still have the old value: the repository asks the log
where it is before the request, and puts what came after into the answer. Counts are left out there, since
the server may have counted already.

What a person does and should see at once (a like) is put on the screen before the answer, and taken back
when the server refuses. That belongs in one shared object for all screens, not in each of them.

This is for what more than one screen shows. A form has no need of it.

## Rules for intents, effects and state

1. **An intent is something that happened, not a value to set:** `retryPressed`, `typed(words)`,
   `searched(answer)`; not `setLoading`, `updateWords`. What a person does is named for the act
   (`likePressed`, `cancelPressed`), an answer for what came (`searched`, `storiesLoaded`).
2. **An effect is an order:** `search(words)`, `waitForPause`, `openStory(id)`.
3. **`reduce` only computes.** No request, no clock, no random number, no signal. When it needs the
   time, the intent brings it.
4. **It looks at the state before it answers.** `endReached` while a page is on its way asks for
   nothing.
5. **No messages to the view that must be caught once.** "Show an error" is state
   (`problem: String`), and an intent takes it away (`messageTimedOut`). Going to another screen or
   putting the cursor in a field is an effect.
6. **What cannot both be true is one enum,** not two `Bool`s.
7. **Logic that two intents share is a function** that both call, not a third intent sent from an
   effect.
8. **What changes with every frame stays out:** a scroll position, a finger on a slider, what the
   mouse is over. Those are variables beside the store; send an intent when it matters (the finger is
   up).
9. **Text that is typed** can stay in a variable when nothing but the final text counts (a form). It
   goes through the store when each letter does something, as in a search.

## Where the files go

A small screen is one file. Once it has a `Store` it is **a folder named for the screen, with one file for
each kind of work**, the same names in every folder, so that the second screen you open reads like the
first:

```
src/
  main.sur             the window, what is made once, the routes
  settings.sur         a small screen: its state and the view
  search/
    contract.sur       SearchState, SearchIntent, SearchEffect
    reducer.sur        what each intent makes of the state; it only computes
    store.sur          the store, and what does its effects
    view.sur           the page
    components/        its parts: the field, a row, the empty page
  api.sur              the calls to the server
tests/
  search_test.sur
```

Imports go one way: `contract` ← `reducer` ← `store` ← `components` ← `view`. (Modules cannot import each
other.) A part that has a state of its own is a screen of its own, with its own folder. What two screens
use belongs to neither. This is the layout of a suraes project
([project-layout.md](https://github.com/ilhamelmujib/suraes/blob/main/docs/project-layout.md)) for screens. The
examples on this page are in one piece only so that they can be read in one go.

### `store.sur` gives a `Store`, not a class around one

The page is its store. `store.sur` names the type once and has the function that makes it:

```suraes
public type NewChat = Store[NewChatState, NewChatIntent, NewChatEffect]

public fun newChat(chats: any ChatRepository, work: Work, toChat: (String) -> ()) -> NewChat {
    let store = ui.store(NewChatState(), reduce, { e: NewChatEffect, to ->
        when e {
            .open(id) -> work.run({ chats.openWith(id) }) { r -> to.send(.opened(r)) }
            .toChat(id) -> toChat(id)
        }
    })
    store.send(.shown)
    store
}
```

The view takes a `NewChat` and says `p.now()` and `p.send(.typed(t))`; the route closes it with `p.close()`. A class
with only a `store`, whose `now`, `send` and `close` pass the call on, adds nothing: leave it out.

- **A value the view only reads belongs in the state,** set when the store is made: `AdListState(canAdvertise: true)`, not
  a field beside the store.
- **A class is right when the page holds something else that lives as long as it does** and must be paused or closed
  with it, or that changes with every frame: a recorder, a player, a live line, a timer, a scroll position. Its `close`
  then closes both. `ComposePage` (a recorder) and `PostPage` (a live line) in
  [voice-feed](../examples/voice-feed) are such classes; its feed and its sign-in are plain stores.

When `reduce` grows past what one can take in, each intent gets a function of its own and the `when` only
says which.

### `view.sur` is the page, `components/` its parts

`view.sur` reads like the page: what stands on it, in which order, and what opens over it. Each part with a look of
its own is a file in `components/`, named for what it is. A chat:

```
chat/conversation/
  view.sur              the page: head, messages, foot, and what opens over them
  components/
    header.sur          who the chat is with
    messages.sur        the list
    writebox.sur        where a message is written
    attachments.sur     the photos that go with it
    messagemenu.sur     what can be done with a message
```

Past about 250 lines a view is usually several parts in one file. Parts may use each other, but only one way round, and
none of them imports the view.

### Name a measure for what it measures

A size, a colour or a time that only one screen uses is written in `camelCase`, with a name that says what it is, so
that no comment has to:

```suraes
const headerHeight = 72          // not HEAD
const attachmentSize = 68        // not TILE
const unreadColor = "#4c8dff"    // not NEWS
```

- **No second name for a constant of another file.** `const TALL = recording.TALL` sends the reader to look it up:
  write `recording.controlHeight` where it is used.
- **A number used once, whose place says what it is, needs no name:** `Row(gap: 12, padX: 16)`.
- **`CAPITALS` are for what is not a matter of looks:** limits and rules (`MOST_PHOTOS`, `PAGE`), texts, and the
  colours and sizes that the whole app shares in its design package.
- **What a value is called for the reader belongs to the value.** "The nickname, or the username without one" is
  `user.displayName()` in the model, not an `if` in every view.

### A package for each layer

An app with several products or people working on it makes each layer a package, so that the
compiler refuses an import that goes the wrong way: `app → feature → domain ← data → core`. Then:

- `app` makes everything once and hands it down (`graph.sur`); nothing else makes a client or a
  repository.
- `domain` is what the app is about: its types and the rules about them, and what the screens may ask
  for, as protocols. It imports no `ui`, no network and no database. A protocol holds what its users
  need, no more.
- `feature` has the screens. It knows `domain`, and never what the server's JSON looks like.
- `data` answers the protocols: the calls, the cache, and turning JSON into the types of `domain`. Each
  call returns a `Result`, never a panic.
- `core` has what all of them use: the API's types, the HTTP client, the app's looks.

A function for a use case is worth it when several screens share the logic or it joins repositories, not for
each call.

Two apps to read: [helpdesk-mobile](../examples/helpdesk-mobile) is a small one in one package, and
[voice-feed](../examples/voice-feed) has a package for each layer.

## Before you call a screen done

- [ ] It is written the simplest of the three ways that fits.
- [ ] Nothing in its state can be worked out from the rest.
- [ ] No class only passes calls on to the store.
- [ ] `view.sur` reads like the page; its parts are files in `components/`.
- [ ] Measures and colours say what they are (`headerHeight`), and none is a second name for another.
- [ ] What is fetched is a `Load`, and the view shows all four: nothing yet, loading, there, failed
      with a way to try again. An empty list says so.
- [ ] A slow answer cannot land on a newer one (`latest`), and nothing is heard after `close`.
- [ ] What other screens show too is followed (`store.follow`), and changed by its repository alone.
- [ ] `reduce` has a test for each intent that decides something, and for a failure.
- [ ] One test goes through the screen itself (`Ui.make`, `tap`).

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
  model; here it is a pattern for the screens that need it. Elm and Redux keep a page's logic in one file;
  `ui` does not.
- **A folder for each screen, its logic apart from its view,** is how the sample apps of Flutter
  ([Compass](https://github.com/flutter/samples/tree/main/compass_app)) and
  [Bloc](https://github.com/felangel/bloc/tree/master/examples) are laid out.
- **`domain` in the middle** is the dependency rule of
  [Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html), and what Android's guide calls
  [dependency inversion](https://developer.android.com/topic/modularization/patterns).
- **Effects as values, and dropping the one before,** is how
  [The Composable Architecture](https://github.com/pointfreeco/swift-composable-architecture) does it
  (`cancellable(id:cancelInFlight:)`). It also warns against sending an intent for every frame.
- **One source that tells the screens** is the repository of
  [Android's guide](https://developer.android.com/topic/architecture/data-layer), where a screen collects a
  stream. The other way, a cache of every object by its id (Apollo, Relay), makes the state of a screen a list of
  ids, and a `reduce` then no longer sees what it decides about.
- **Intents are events, not setters,** and `reduce` minds the state it is in: the
  [Redux style guide](https://redux.js.org/style-guide).
- **No one-off events to the view:** [Android's guide](https://developer.android.com/topic/architecture/ui-layer/events).
- **`Load`** is Elm's `RemoteData`, with the value from before kept.
- **A `reduce` that only computes** is the old advice to keep decisions apart from input and
  output, so that they can be tested alone.
