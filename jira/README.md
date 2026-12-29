# jira

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/jira-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**You read and write Markdown, and Jira gets its own documents:** Jira Cloud, with search, a status by its name, your site's own fields by theirs, comments, links, files, and webhooks whose signature is checked.

```sh
suraes add jira           # or jira@0.1.0
```

Needs Suraes 0.7.

## Asking and writing

```suraes
import std.env
import pkg.jira

fun main() fails {
    let j = jira.connect("example.atlassian.net", user: "ann@example.com", token: env.var("JIRA_API_TOKEN") ?? "")?
    for i in j.search("project = OPS AND statusCategory != Done ORDER BY created")? {
        print("{i.key} {i.title} ({i.status})")
    }
    let key = j.open("OPS", "Bug", "The tea is cold", text: "Since **this morning**.", labels: ["tea"], who: "bob@example.com")?
    j.comment(key, "It was the `kettle`.")?
    j.move(key, "Done")?
}
```

An [API token](https://id.atlassian.com/manage-profile/security/api-tokens) belongs to an email address. Without both, what is public can be read. `connect()` alone takes `JIRA_BASE_URL`, `JIRA_USER_EMAIL` and `JIRA_API_TOKEN`. A token with scopes goes to `https://api.atlassian.com/ex/jira/<cloud id>`, and one of OAuth has no `user:`.

`search` reads as many pages as `limit:` needs; `eachIssue` goes through any number without holding them. Jira's index is some seconds behind, but what this client has opened or changed itself is found at once.

What comes from others belongs in `jira.quoted(…)`, so that it cannot change the query:

```suraes
j.search("project = OPS AND text ~ {jira.quoted(word)}")?
```

## Texts

Jira keeps texts as [documents in JSON](https://developer.atlassian.com/cloud/jira/platform/apis/document/structure/). Here they are Markdown, in both directions, with tables, tasks, code and:

| Markdown | in Jira |
|---|---|
| `[@Ann](accountid:5b10…)` | names Ann, who hears of it |
| `> [!NOTE]`, `[!TIP]`, `[!WARNING]`, … | a panel |
| `<details><summary>Log</summary> … </details>` | something to open |
| `![plan](https://…)` alone in a paragraph | a picture |

Jira refuses a whole text when something stands where it may not, such as a heading in a list. The package puts the nearest thing there instead. `jira.document(text)` and `jira.markdown(json)` do the same on their own.

Colours, columns and the look of a link as a card have no place in Markdown. **They are lost** when you read a text, change it and write it back.

## Status

`move(key, "Done")` finds the way there itself. If it is there already, nothing happens; if there is no way, the error says where one can go. When an answer gets lost, the package looks before it tries again. `comment:` and `own:` go along with the move.

## Fields of your site

By the names that people see:

```suraes
j.edit("OPS-7", own: ["Story Points": .number(5.0), "Team": .text("Core"), "Components": .list(["Kettle"])])?
for i in j.search("project = OPS", fields: ["Story Points", "Team"])? {
    print("{i.key}: {i.number("Story Points") ?? 0.0} {i.field("Team")}")
}
```

The package looks up what each one takes. If two fields have the same name, it says so and gives their ids, which work as well. `.json(…)` is for kinds that it does not know.

## Webhooks

With the package [web](../web/):

```suraes
server.post("/jira") { req ->
    let body = req.text()?
    let ok(e) = jira.event(body, secret: secret, header: { req.header(it) }) else {
        return ok(web.status(401))
    }
    if let .issue("updated", i, changes) = e.what {
        for c in changes {
            print("{i.key}: {c.field} from {c.from} to {c.to}")
        }
    }
    ok(web.status(202))
}
```

`e.id` stays the same when Jira sends something again. Texts in a webhook are in Jira's older notation; read the issue to have them as Markdown.

## What there is

| | |
|---|---|
| `search`, `eachIssue`, `count`, `issue` | finding |
| `open`, `edit`, `move`, `ways`, `delete` | issues |
| `comment`, `comments`, `rewrite`, `report` | `report` keeps **one comment up to date**, as a bot does |
| `link`, `refer` | to other issues, and to pages elsewhere |
| `attach`, `fetch` | files, piece by piece |
| `work`, `changes` | time spent, and who changed what |
| `projects`, `people`, `me` | |

**Everything else** goes through `call`, `list`, `each` and `read`, with the names of [Jira's documentation](https://developer.atlassian.com/cloud/jira/platform/rest/v3/). Sprints and boards are in an API of their own:

```suraes
for s in j.list("/rest/agile/1.0/board/{board}/sprint?state=active")? { … }
```

## Good to know

- With a wrong token, Jira answers as if there were none, and lists are just empty. The package makes an error of it.
- After too many requests, it waits as long as Jira says, up to `patience` seconds (60). Then the error is `.busy(seconds)`.
- `open`, `comment`, `attach` and `work` are **never sent twice**: when the answer is lost, you get an error `.connect`.
- The token goes only to your site, also when a file lies elsewhere.
- `isMissing()` can also mean that this account may not see it. Jira does not say which.
- This is for Jira Cloud. Jira on a server of your own (Data Center) has another API.

## How it was checked

Reading was tried **with a real Jira Cloud**, the public one of the Hibernate project: issues over several pages, comments, changes, own fields, a file, and refused queries.

481 texts from public Jira sites went to Markdown and back: no letter, mark, list or table was lost, and each result fits the [schema that Atlassian publishes](https://unpkg.com/@atlaskit/adf-schema/dist/json-schema/v1/full.json). Of 3000 random ones, made to be nasty, 10 came back a little different: an empty panel, or bold that reached too far.

All 24 kinds of requests in the tests were compared with [Atlassian's description](https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json) of the API. Lost answers and moves ran against a server of our own. The webhooks are the examples of Atlassian's documentation.

**Not tried: writing at a real Jira**, which needs an account, and a webhook that a real Jira signed.

## Trademarks

This is an independent client for [Jira](https://www.atlassian.com/software/jira), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Atlassian. Jira is a trademark of Atlassian.
