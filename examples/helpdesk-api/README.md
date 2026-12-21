# helpdesk-api

The helpdesk's HTTP API, written once and used on both ends: the types its JSON carries and a
typed client. [helpdesk](../helpdesk) (the server) answers with these types and reads its
requests as them; [helpdesk-mobile](../helpdesk-mobile) (the app) calls through the client. A
field renamed or a type changed here breaks both at compile time, not at run time.

```
let s = helpdesk_api.login(Api(base="https://help.example.com"), email, password)?
let agent = Api(base=base, token=s.token)
let inbox = helpdesk_api.conversations(agent, OPEN)?
let t = helpdesk_api.thread(agent, inbox[0].id)?
```

## What is in it

- **The types:** `Agent`, `Tenant`, `Session`, `SignUp`, `Login`, `NewAgent`, `Conversation`,
  `Message`, `Thread`, `StartChat`, `Started`, `Reply`, `Change`, `Failure`, and the statuses
  `OPEN`, `PENDING`, `RESOLVED`. The ones the server reads from the database also derive
  `Record`.
- **The client:** `login`, `me`, `conversations`, `thread`, `reply`, `change`, `setStatus`,
  `agents`, `startChat`. Each gives the type, or a sentence for a person: the server's
  `{"error": …}`, or what went wrong on the way.
- **The transport:** HTTP by default (`std.http`, 15 seconds at most). `Api.transport` swaps
  it: the app's tests give a pretend server, and the server's tests give the server's own
  `app.handle`, so the server is tested through the client the app uses.

## Use it

```toml
[dependencies]
helpdesk_api = { path = "../helpdesk-api" }
```

## Tests

`suraes test`: the paths, methods, bodies and token each call sends, and how answers and
errors are read, against a pretend server. The server's `tests/flow_test.sur` runs the same
client against the real app on PostgreSQL (with `PG_URL`).
