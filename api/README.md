# api

**A typed client for a JSON API:** one line for each thing the server does, as with Retrofit. Tokens that are renewed, requests that are tried again,
uploads, downloads, and a pretend server for tests. No other package.

```sh
suraes add api         # or api@0.1.0
```

Needs Suraes 0.7.

## Quick start

```suraes
import pkg.api
import pkg.api.{Api, ApiError}

@derive(Json)
struct Comment {
    id: Int
    text: String
}

@derive(Json)
struct NewComment {
    text: String
}

class CommentsApi {
    let server: Api

    fun list(story: String, page: Int? = nil) fails ApiError -> [Comment] =
        self.server.get(["stories", story, "comments"], query: [("page", page.map { "{it}" })])

    fun add(story: String, text: String) fails ApiError -> Comment =
        self.server.post(["stories", story, "comments"], NewComment(text: text))

    fun remove(story: String, id: Int) fails ApiError =
        self.server.delete(["stories", story, "comments", "{id}"])
}

fun main() {
    let comments = CommentsApi(server: api.connect("https://api.example.com"))
    when comments.list("7", page: 2) {
        .ok(all) -> for c in all { print("{c.id} {c.text}") }
        .err(.offline(_)) -> print("No connection")
        .err(.status(code, _)) -> print("The server answered {code}")
        .err(e) -> print(e.message())
    }
}
```

A path is a list of its parts, so an id with a slash in it stays one part, and `..` is refused. A query without a value is left out.

## Signing in

```suraes
let open = api.connect("https://api.example.com")
let server = api.connect("https://api.example.com",
    renew: { old ->
        let t: Tokens = open.post(["auth", "refresh"], Refresh(token: kept.refreshToken()))?
        kept.save(t)
        some(t.access)
    },
    onSignedOut: { print("sign in again") })

server.signIn(token)
```

- The token goes along as `Authorization: Bearer …`. When the server answers 401 to it, `renew` gets a new one and the request goes out again:
  once for all requests that wait.
- The session is over when `renew` gives `nil`, when the server refuses the renewal (a 4xx but 408 and 429), or when it refuses the new token too.
  `onSignedOut` is told once. **Without a network the session stays.**
- When somebody else signs in meanwhile, a request of the one before is not sent again in the new name.
- A 401 without a token is an answer like any other: a wrong password, say.
- Ask for the new token with a client of its own, as above. With the same one, a renewal that gets a 401 waits for itself.

## What there is

| | |
|---|---|
| `get`, `post`, `put`, `patch`, `delete` | JSON in and out |
| `act(method, path)` | a request without a body that answers with a value (`PUT …/like`) |
| `ask(method, path, body:, headers:)` | any request; gives the `Answer`: `status`, `headers`, `body`, `read()` |
| `upload(path, parts, onSent:)` | a form with files, read from the disk as they go out (`hc.filePart`, `hc.field` of `std.httpclient`) |
| `download(path, file, onReceived:)` | into a file, whole or not at all |
| `call: hc.Call()` | on every request; its `cancel()` stops it from another task |
| `token()` | for a WebSocket beside the API |
| `api.partsOf("/media/a1")` | the parts of a path that the server gave |

## When it does not work

| `ApiError` | |
|---|---|
| `.offline(why)` | the server was not reached, or the line broke |
| `.status(code, body)` | the server said no; `e.said()` reads the body as a type of yours |
| `.broken(why)` | the answer is not of the type asked for |
| `.invalid(why)` | not sent: a part of the path is empty, `.` or `..` |
| `.cancelled` | by its `Call` |

A `GET` is asked again up to twice (`retries:`) when the server was not reached or answers 429, 502, 503 or 504, after a short wait or the one
in `Retry-After`. **Nothing else is asked again:** the server may have done it already.

An app with errors of its own says once what these mean, and `?` does the rest:

```suraes
extension ApiError: Into[AppError] {
    fun into() -> AppError = when self {
        .offline(_) -> .noConnection
        .status(401, _) -> .signedOut
        _ -> .broken(self.message())
    }
}
```

## Tests without a server

```suraes
let server = api.connect("", pretend: { q ->
    if q.path == "/me" { some(Answer(body: "{{\"id\":1}}")) } else { some(Answer(status: 404)) }
})
```

The function gets each request (`method`, `path`, `body`, `token`, `parts`) and gives the answer; `nil` is no connection.

## Limits

- JSON only. No GraphQL, and a WebSocket is the work of [websocket](../websocket).
- An answer is read whole into memory; `download` is for what is large.
- Two renewals at once by two programs with the same token are the server's to allow.

[`examples/voice-feed`](../examples/voice-feed) uses it in an app.
