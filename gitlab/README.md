# gitlab

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/gitlab-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Several files in one commit, and nobody's change is lost:** GitLab at gitlab.com or on a server of your own, with issues, merge requests, releases, pipelines and their logs, and webhooks whose signature is checked.

```sh
suraes add gitlab           # or gitlab@0.1.0
```

Needs Suraes 0.7.

## Asking and writing

```suraes
import std.env
import pkg.gitlab

fun main() fails {
    let gl = gitlab.connect(env.var("GITLAB_TOKEN") ?? "")?
    let p = gl.project("group/name")?
    for i in p.issues(labels: ["bug"])? {
        print("#{i.number} {i.title}")
    }
    let made = p.open("The tea is cold", text: "Since *this morning*.", labels: ["bug"], people: ["ann"])?
    p.comment(.issue(made.number), "Fixed in 1.2.")?
    p.close(made.number)?
}
```

The token is a [personal, project or group access token](https://docs.gitlab.com/user/profile/personal_access_tokens/). Without one, what is public can be read. For a GitLab of your own: `connect(token, server: "https://git.example.com")`.

**In a job of GitLab CI** `gitlab.connect()` needs nothing: it asks the server that runs the job, with `GITLAB_TOKEN`, or with the job's own token, which may do less. `gl.own()` is the project of the job.

Lists come over as many pages as `limit:` needs. `gl.each` goes through a list of any length without holding it.

## Changing files

```suraes
p.change("main", "Next version") { files ->
    files.write("VERSION", next(files.text("VERSION")? ?? "0"))?
    files.write("CHANGES.md", news)?
    files.delete("old.txt")?
}?
```

All of it is one commit. When somebody else changes one of these files at the same moment, the block runs again with the newer content. When the answer gets lost, the package looks whether the commit is there, and does not make it twice. What did not change is not sent, and when nothing did, there is no commit. With `from: "main"` a branch that is not there is made first.

A file that was only read is not guarded: if the new content depends on it, write it too, or look again.

## Merge requests

```suraes
let m = p.propose("Warm tea", from: "warm", into: "main", reviewers: ["bob"], removes: true)?
for c in p.changes(m.number)? {
    print("{c.path}\n{c.patch}")
}
p.report(.merge(m.number), "size", "This changes **{lines}** lines.")?
p.merge(m.number, commit: m.commit, whenReady: true)?
```

`commit:` merges only what was seen, and `whenReady:` waits for the pipeline at GitLab, not here. `report` writes **one comment and keeps it up to date**, instead of a new one for every push.

## Pipelines

```suraes
let run = p.waitFor(p.start("main", variables: ["WHERE": "here"])?)?
for j in p.jobs(run)? {
    if j.status == "failed" {
        print(p.log(j)?)
    }
}
```

`follow(job) { text -> … }` hands over what a job writes while it runs. `artifacts(job, path)` fetches its files as a ZIP. `mark(commit, name, .success)` tells GitLab how a check of yours went.

## Webhooks

With the package [web](../web/):

```suraes
server.post("/gitlab") { req ->
    let body = req.text()?
    let ok(e) = gitlab.event(body, secret: secret, header: { req.header(it) }) else {
        return ok(web.status(401))
    }
    if let .merge("open", m) = e.what {
        work.send((e.project, m.number))        // GitLab waits ten seconds, so the work is done elsewhere
    }
    ok(web.status(202))
}
```

`secret` is the **signing token** (`whsec_…`, since GitLab 19): the signature is checked, and that it is not older than five minutes. Any other text is taken for the older secret token. `e.id` stays the same when GitLab sends something again.

## What there is

| | |
|---|---|
| `issues`, `issue`, `open`, `edit`, `close`, `reopen` | issues |
| `comment`, `comments`, `rewrite`, `report` | under `.issue(7)` or `.merge(7)` |
| `merges`, `mergeRequest`, `propose`, `editMerge`, `closeMerge`, `changes`, `approve`, `merge` | merge requests |
| `file`, `text`, `files`, `change` | files |
| `commits`, `commit`, `mark` | commits |
| `releases`, `release`, `publish`, `attach`, `fetch` | releases, and files in the package registry |
| `pipelines`, `pipeline`, `start`, `waitFor`, `jobs`, `job`, `log`, `follow`, `play`, `retry`, `cancel`, `artifacts` | GitLab CI |
| `gl.projects`, `gl.user`, `gl.me` | |

**Everything else** goes through `call`, `list`, `read`, `graphql` and `.other`, with the names of [GitLab's documentation](https://docs.gitlab.com/api/rest/):

```suraes
@derive(Json)
struct Label {
    name: String
    color: String
}

let l = gl.read[[Label]]("/projects/{id}/labels")?
```

## Good to know

- After too many requests, the package waits as long as GitLab says, up to `patience` seconds (60). Then the error is `.busy(seconds)`.
- What makes something new (`open`, `comment`, …) is **never sent twice**: when the answer is lost, you get an error `.connect`. What only reads is tried again.
- The token goes only to your GitLab, also when a file or a next page lies elsewhere.
- GitLab gives lists page by page only up to 50,000 things; for more, narrow them, or add `pagination=keyset` to a path of your own.
- `isMissing()` can also mean that the token may not see it. GitLab does not say which.

## How it was checked

Reading was tried **with gitlab.com itself**, without an account: projects, issues over several pages, merge requests and their changes, files, commits, releases with a file, pipelines and jobs.

Every kind of request that the package makes, 37 in all, was compared with the [description that GitLab publishes](https://docs.gitlab.com/api/openapi/openapi_interactive/): paths, parameters, fields, types and values. Changing files ran against a server of our own that keeps commits as GitLab does, with somebody else being faster and with lost answers. The webhooks are the examples of GitLab's documentation.

**Not tried: writing at a real GitLab**, a job's log and artifacts there, and a webhook that a real GitLab signed.

## Trademarks

This is an independent client for [GitLab](https://about.gitlab.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by GitLab. GitLab is a registered trademark of GitLab Inc.
