# github

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/github-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**GitHub from a program:** issues, pull requests, files, releases and workflows, as a person or as an app, and webhooks. It uses the package
[jwt](../jwt/).

```sh
suraes add github           # or github@0.1.0
```

Needs Suraes 0.7.

## Asking and writing

```suraes
import std.env
import pkg.github

fun main() -> Result[(), Error] {
    let gh = github.connect(env.var("GITHUB_TOKEN") ?? "")?
    let repo = gh.repo("owner/name")?
    for i in repo.issues(labels: ["bug"])? {
        print("#{i.number} {i.title}")
    }
    let made = repo.open("The tea is cold", text: "Since *this morning*.", labels: ["bug"])?
    repo.comment(made.number, "Fixed in 1.2.")?
    repo.close(made.number)?
    ok(())
}
```

The token is a [personal access token](https://github.com/settings/personal-access-tokens), or `GITHUB_TOKEN` in a workflow. Without one, what is public can be
read, 60 times an hour.

Lists come over as many pages as `limit:` needs. `gh.each` goes through a list of any length without holding it.

## Changing a file

```suraes
repo.change("VERSION", "Next version") { old -> next(old) }?
```

`old` is what the file has, or `nil` when there is none; what comes back is committed. When somebody else commits to the file at the same moment, `next` is called again
with the newer content. So **nobody's change is lost**.

## An app that looks at pull requests

A [GitHub App](https://docs.github.com/en/apps/creating-github-apps) acts as itself, not as you. This one writes how large each pull request is, with the package
[web](../web/):

```suraes
import std.env
import std.fs
import std.task
import std.task.{Channel}
import pkg.github
import pkg.web

fun main() -> Result[(), Error] {
    let app = github.app(env.var("GITHUB_APP") ?? "", key: fs.readText("app.pem")?)?
    let secret = env.var("GITHUB_SECRET") ?? ""
    // GitHub waits ten seconds at most, so the work is done elsewhere
    let work: Channel[github.Event] = Channel(1000)
    let _ = task.spawnDetached {
        while let some(e) = work.receive() {
            if let err(why) = look(app, e) {
                print(why.message())
            }
        }
    }

    var server = web.App()
    server.post("/github") { req ->
        let ok(e) = github.event(req.header("x-github-event") ?? "", body: req.text()?, signature: req.header("x-hub-signature-256") ?? "", secret: secret) else {
            return ok(web.status(401))
        }
        work.send(e)
        ok(web.status(202))
    }
    server.listen(":8080")
}

fun look(app: github.App, e: github.Event) -> Result[(), github.GitHubError] {
    if let .pull(action, p) = e.what {
        if action == "opened" || action == "synchronize" {
            let repo = (app.at(e.installation)?).repo(e.repo)?
            let lines = (repo.changes(p.number)?).fold(0) { sum, c -> sum + c.added + c.removed }
            repo.report(p.number, "size", "This changes **{lines}** lines.")?
            repo.mark(p.commit, "size", if lines > 1000 { .failure } else { .success }, text: "{lines} lines")?
        }
    }
    ok(())
}
```

- `app.at(…)` gets a token for the place where the app is installed, and a new one before it ends. For a repository by its name there is `app.on("owner/name")`.
- `event` takes only what is signed with your secret. Set the content type of the webhook to `application/json`.
- `report` writes **one comment and keeps it up to date**, instead of a new one for every push.

## What there is

| | |
|---|---|
| `issues`, `issue`, `open`, `edit`, `close`, `reopen` | issues |
| `label`, `unlabel`, `comment`, `comments`, `rewrite`, `report` | on issues and pull requests |
| `pulls`, `pull`, `propose`, `changes`, `review`, `merge` | pull requests; `merge(7, commit: p.commit)` only what was seen |
| `files`, `read`, `write`, `change`, `remove` | files, each change with a commit |
| `commits`, `commit`, `mark` | commits, and the marks that pull requests show |
| `releases`, `release`, `publish`, `attach`, `fetch` | releases and their files |
| `runs`, `start` | GitHub Actions |
| `gh.search`, `gh.repos`, `gh.user`, `gh.me`, `gh.left` | across repositories, and how many requests are left |
| `github.event` | reads a webhook, when GitHub sent it |

**Everything else** goes through `call`, `list`, `graphql` and `.other`, with the names of [GitHub's documentation](https://docs.github.com/en/rest). Answers can be structs of
yours:

```suraes
@derive(Json)
struct Topics {
    names: [String]
}

let t = gh.read[Topics]("/repos/owner/name/topics")?
```

## Good to know

- After too many requests, the package waits as long as GitHub says, up to `patience` seconds (60). Then the error is `.busy(seconds)`.
- What was asked before is asked with its mark: when nothing changed, GitHub answers without the content, and with a token it does not count the request.
- What makes something new (`open`, `comment`, …) is **never sent twice**: when the answer is lost, you get an error `.connect`. What only reads is tried again.
- A repository that was renamed is found under its old name.
- The token goes only to GitHub: files of releases lie on another host, which does not get it.
- `isMissing()` can also mean that the token may not see it. GitHub does not say which.

## Limits

- No types of its own for projects, discussions, check runs and organizations: `call` and `graphql` reach them.
- No signing in with GitHub; for that see [oauth](../oauth/).
- For GitHub Enterprise Server give `endpoint: "https://<host>/api/v3"`. Not tried.

## How it was checked

Every request was compared with the [OpenAPI file that GitHub publishes](https://github.com/github/rest-api-description): paths, queries, fields and types, and its examples
were the answers. Reading was tried **with GitHub itself**: a repository, files, commits, issues over several pages, and a file of a release.

**Not tried: writing at GitHub itself**, and a real app; the bot above ran with played webhooks.

## Trademarks

This is an independent client for [GitHub](https://github.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by GitHub. GitHub and the GitHub logos are trademarks of GitHub, Inc.
