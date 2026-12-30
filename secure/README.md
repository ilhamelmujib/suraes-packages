# secure

Header fields that make browsers protect the people who use your site: only scripts that you put there run, nobody shows
your pages in a hidden frame, and all goes over TLS.

```sh
suraes add secure               # writes secure = "0.1" in suraes.toml
```

```suraes
import pkg.secure

app.use(secure.headers())
```

That is already strict: scripts, pictures and all else come from your own server, except pictures and fonts written into
the page as `data:`, and styles in the page. Should somebody get a `<script>` into a page of yours, the browser does not
run it.

## What your pages need

```suraes
import pkg.secure.{Policy}

let policy = Policy(
    images: [.own, .data, .from("https://images.example.com")],
    connections: [.own, .from("wss://live.example.com")],
    frames: [.from("https://www.youtube-nocookie.com")],
)
app.use(secure.headers(policy: policy))
```

**Scripts that stand in the page.** For pages that the server makes, `Policy(scripts: [.own, .nonce])` and in the page
`<script nonce="{secure.nonce(req)}">`: another nonce for each answer. For files that are sent as they are:

```suraes
let policy = Policy().allowing([fs.readText("public/index.html")?])     // these scripts, and no others
```

Code in attributes, as in `onclick="…"`, never runs: use `addEventListener`.

**Another policy for one page**, for example one that other sites may show in a frame:

```suraes
let open = Policy(framedBy: [.own, .from("https://shop.example.com")])
app.use(secure.headers(policyFor: { req -> if req.path == "/widget" { some(open) } else { nil } }))
```

What a handler sets itself stays as it is.

## Trying it first

```suraes
app.use(secure.headers(policy: policy, reports: "/csp", isTrial: true))
app.post("/csp", secure.reports { r -> print("{r.page}: {r.blocked} ({r.rule})") })
```

With `isTrial` nothing is stopped, and you hear what would be. Without it you hear what was. Anybody can send something to that path, so only count and log it, and put a limit before it
([`ratelimit`](../ratelimit)). What stands behind `?` in an address is left out.

## What it sets

| Field | On | Value |
|---|---|---|
| `Content-Security-Policy` | pages | the policy; also no plugins, and no other `<base>` |
| `X-Frame-Options` | pages | the same for old browsers |
| `Referrer-Policy` | pages | `strict-origin-when-cross-origin`; `referrer: .nothing` tells nobody |
| `Cross-Origin-Opener-Policy` | pages | `same-origin`: a page that opened yours cannot reach into it |
| `Strict-Transport-Security` | all | a year; `httpsFor: 3600` to begin with, `httpsForAll` for the names below yours too |
| `X-Content-Type-Options` | all | `nosniff` |
| `Cross-Origin-Resource-Policy` | all | `same-origin`; `files: .everybody` for pictures that other sites show |

A sign-in that opens a window of another site and waits for its answer needs that window: set
`Cross-Origin-Opener-Policy` to `same-origin-allow-popups` in the handler of that page.

## What it does not do

- Keep requests away that another site makes a browser send: that is `guard.sameSite()` of [`session`](../session).
- Make text safe that people wrote: [`templates`](../templates) and [`html`](../html) do. This is the net below that.
- Reach the answer that `App.onError` makes for an error, since that is made after all middleware.
