# openapi

**The description of your API, out of its routes,** as with FastAPI. A route says which struct it takes and which it gives. The JSON is read and
written for you, and `/docs` and `/openapi.json` are always what the program does. On top of [web](../web).

```sh
suraes add openapi     # or openapi@0.1.0
```

Needs Suraes 0.7.

## Quick start

```suraes
import pkg.openapi
import pkg.web

@derive(Json)
struct NewNote {
    /// What to remember.
    text: String
}

@derive(Json)
struct Note {
    id: Int
    text: String
}

fun main() {
    let api = openapi.api("Notes")
    api.post("/notes", about: "Adds a note") { new: NewNote, req: web.Request -> ok(Note(id: 1, text: new.text)) }
    api.app().listen("127.0.0.1:8080").unwrap()
}
```

Open `http://127.0.0.1:8080/docs`: each route with its fields, and a button to try it. The page loads nothing from elsewhere. Programs read
`/openapi.json`, which is OpenAPI 3.1. The `///` comments of the structs are in both.

## Routes

| | The handler gets | It gives |
|---|---|---|
| `get(path, about:)` | the request | a value, as JSON |
| `find(path, about:)` | the query as a struct (`?tag=home&page=2`), and the request | a value, as JSON |
| `post`, `put`, `patch` `(path, about:, status:)` | the body as a struct, and the request | a value, as JSON |
| `delete(path, about:)` | the request | nothing: 204 |
| `raw(method, path, about:, takes:, gives:)` | the request | a `web.Response`: a file, events, an upload |

- `post` answers 201 and the others 200, unless `status:` says otherwise.
- A body or a query that does not fit its struct is answered with 400 and never comes to the handler. A field with a value of its own, or an optional
  one, may be left out.
- The first line of `about` is the title of the route; what follows is its description.
- `mount(prefix, other)` puts the routes of another `Api` under a path, and `use` adds middleware, as in web.
- `mountPlain(prefix, app)` is for routes that the description leaves out, such as a WebSocket.

## Errors of your own

Say once what they mean to who asks, and the handlers just give them:

```suraes
let api = openapi.apiWith("Notes", errorOf: { req: web.Request, e: AppError -> req.fail(statusOf(e), e.message()) })
api.get("/notes/:id", about: "One note") { req -> service.note(req.param("id")) }     // fails AppError -> Note
```

When the app answers errors as JSON (`onError` of web), `api.errorsAre[Failure]()` puts that shape into the description.

## Signing in

`api.guard(middleware)` adds the middleware that checks the token, and the description says of every route of that `Api` that it needs
`Authorization: Bearer …`. The checking is yours. The page has a field for the token and does not keep it.

## Where the description is

`api.app()` gives the `web.App` to listen with or to mount: `app.mount("/api", api.app())` has `/api/docs`. Everyone who reaches the server can read
it; `api.app(docs: false)` leaves the two out, and `api.description(base: "/api")` gives the text to a program.

## Limits

- A part of a path (`:id`) is described as a text.
- Errors are described with one shape for all, not one by one.
- The rules of [validate](../validate) are not in the description, and `faults()` is still called by the handler or the service.
- It does not make a client out of a description.

[`examples/helpdesk`](../examples/helpdesk) describes its API with it.
