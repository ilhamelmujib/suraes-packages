# form

What a person fills in and sends, as one value: what is typed, what is wrong with it, and whether it is on its way.
Like React Hook Form, but it draws nothing and calls nobody: it goes into the state of a screen and is tested without one.

```sh
suraes add form                 # writes form = "0.1" in suraes.toml
```

The rules stand beside the type, with [`validate`](../validate), so that the server can use the same:

```suraes
@derive(Json)
public struct SignUp {
    public email: String = ""
    public password: String = ""

    public fun faults() -> [Fault] = [
        ..validate.text("email", email, [.needed, .email]),
        ..validate.text("password", password, [.least(8)]),
    ]
}
```

## In a screen with a store

```suraes
// the state
public signUp: Form[SignUp] = form.of(SignUp())

// the intents and the effects
signUp(FormEvent[SignUp])
register(SignUp)

// the reducer
.signUp(e) -> {
    let (f, ready) = s.signUp.after(e) { it.faults() }
    n.signUp = f
    return (n, ready.map { x -> .register(x) })
}

// what does the effects
.register(x) -> work.run({ people.register(x) }) { r ->
    to.send(.signUp(form.came(r) { e -> No(message: e.message(), faults: e.faults()) }))
}

// the view
let f = s.signUp
Input(f.value.email, label: "E-mail", error: f.problem("email")) { v ->
    send(.signUp(.edited(f.value.with(email: v))))
}
Button("Sign up", enabled: f.canSend()) { send(.signUp(.sendPressed)) }
Text(f.no.message)
```

- **What is wrong shows from the first try on**, and goes as soon as it is put right.
- **It is sent once**, however often the button is pressed: `ready` holds it one time.
- **What the server says stands under its field**, until the form is sent again. The rules come first.
- What was typed stays when it did not go.
- `isDone` when the server took it; `form.of(SignUp())` makes the form empty again.
- `isChanged()` when something was typed that is not sent: ask before it is thrown away. The type must be `Equatable`.
- `problem("email", words: { f -> ui.t("fault.{f.code}") })` says it in the user's language.

## In a small screen without one

A `Form` in a signal does the same: see [signin.sur](../examples/helpdesk-mobile/src/signin.sur) of helpdesk-mobile.

## What it does not do

- How fields look is the business of [`ui`](../ui).
- It does not know which field was typed in last, so a fault of the server stays until the next try, also when its field has
  changed.
- Nothing is kept when the app closes; [`local`](../local) can keep a draft.
