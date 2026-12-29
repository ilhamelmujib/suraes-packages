# notion

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/notion-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**The pages of a Notion database as your own structs, and what is written in them as Markdown:** read all of them, look for some, change those with a key, and hear when people
change something.

```sh
suraes add notion           # or notion@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.notion

@derive(Json)
struct Task {
    @json("Name") name: String
    @json("Status") status: String
    @json("Due") due: String? = nil
    @json("Tags") tags: [String] = []
}

@derive(Json)
struct Closed {
    @json("Name") name: String
    @json("Status") status: String
}

fun main() fails {
    let space = notion.connect()?                                  // NOTION_API_KEY
    let tasks = space.table("https://app.notion.com/p/…")?          // its address in the browser

    tasks.add(Task(name: "Call Sari", status: "To do", due: "2026-12-28"), markdown: "Ask for the *new* address.")?
    tasks.change([Closed(name: "Write to Budi", status: "Done")], key: "Name")?

    let open: [Task] = tasks.rows(only: .differs("Status", "Done"), sort: [.up("Due")])?
    for t in open {
        print("{t.due ?? ""} {t.name}")
    }
}
```

## Who the program is

Make a connection in Notion's [settings for developers](https://app.notion.com/developers/connections) and put its token into `NOTION_API_KEY`. Then open the page or database in Notion
and add the connection to it: a program sees only what was shared with it. When that was forgotten, the error `isMissing()`, as Notion does not say whether a page is not there or not
shared.

For people who allow it with OAuth, `notion.asPerson { token() }` asks for the token each time. The package [`oauth`](../oauth) gets one.

## Rows

Each field belongs to the property with its name.

| | |
|---|---|
| `rows(only:, sort:, limit:)` | the rows as structs |
| `entries(…)` | the same with their pages, addresses and times |
| `add(row, markdown:)` | a new page, with what is written in it |
| `change(rows, key:)` | the rows with the same key, only in the properties that the struct has; `add: true` adds the others |
| `update(at, row)` | one page, by its address |
| `space.page(at).trash()` | into the trash, from where people can take it back |

What often goes wrong with Notion, and does not here:

- **All rows come.** Notion ends every query after 10,000 rows, and says so only in a small field. This goes on from there, and gives each row once.
- **All of a relation comes.** Notion gives the first 25 pages of it. The rest is fetched.
- **Nothing is there twice.** Notion may save a new page and still answer 503. Then this is a success, with the page. When it is not known, it is an error, and `add` is not sent
  again. Reading and `change` are.
- **What is the same is not sent.** `change` compares first. So a text with the same words keeps its bold ones and its links, and nobody is told about a change that is none.
- **`"hme"` is no new tag.** Notion makes an option of each name that it does not know. Here that is an error with the names that there are; `newOptions: true` allows it.
- **A time has a zone.** `2026-12-28 10:30` would be taken for UTC, so it is an error. `2026-12-28T10:30:00+07:00` is a time, and `2026-12-28` a day.
- **Long texts** are cut into the pieces of 2000 characters that Notion wants, up to 200,000.
- **Too many requests:** Notion says how long to wait, and all tasks of the program wait, up to `patience` seconds (120).

`change` sends one request for each row that differs. When it breaks in the middle, the error `.partly` says how far it came; call it again, as rows that are done are left alone.

### Which field for what

| Property | Field |
|---|---|
| title, text, address, email, phone | `String` |
| number | `Double` or `Int` |
| select, status | `String`, the name of the option |
| tags | `[String]` |
| checkbox | `Bool` |
| date | `String`, or `notion.Span` with the end |
| people | `[notion.Person]`, or `[String]` for the ids |
| relation | `[String]`, the ids of the pages |
| files | `[notion.File]`, only to read |
| formula, rollup, id, who and when | what comes out, only to read |

A field with `?` or a value of its own may be empty. When it has neither and the property is empty, it is an error that names the page; only a `String` is `""` then, and a list `[]`.

Fields that Notion fills in are left out when writing, so one struct serves for both. A rollup or a formula over more than 25 pages may be wrong in Notion's own answer.

## Which rows

```suraes
let l: [Task] = tasks.rows(only: .all([.inGroup("Status", "In progress"), .until("Due", "today"), .oneOf("Tags", ["home", "work"])]))?
```

Notion looks for them, so the others are not sent. A property or an option that is not there is an error before anything is asked. `.json(…)` takes any filter of the API.

## What is written in a page

```suraes
let page = space.page("https://app.notion.com/p/…")?
print((page.markdown()?).markdown)
page.append("- " + notion.escape(typed), after: "## Notes")?
page.edit("March 3", to: "March 10")?
page.comment("Moved by a week")?
```

It is Markdown with some tags of Notion (`<callout>`, `<mention>`, …). `notion.escape` makes sure that what somebody typed becomes no heading, link or mention. `edit` changes one place
and leaves alone what others write meanwhile. `replace` changes everything, but never throws away pages that lie in this one unless you say `dropsPages: true`.

`page.addPage(…)`, `page.addTable[Task]("Tasks", kinds: ["Status": "status"])`, `page.comments()`, `space.search("plan")`, and `space.call(…)` for any other request of the API.

## When something changes

```suraes
when notion.event(body, signature: signature, secret: secret)? {       // the header X-Notion-Signature
    .verify(token) -> print("put this into the form at Notion, and keep it as the secret: {token}")
    .changed(c) -> if c.kind == "page.properties_updated" {
        let page = space.page(c.target)?
        let now: notion.Entry[Task] = page.entry()?
        print("{now.row.name}: {now.row.status}")
    }
}
```

An event says where something changed, and not what. Notion sends it again until it gets an answer of 200, up to 8 times in a day: `c.id` stays the same.

## What was tried

The tests run against a server of our own. It holds tables in memory, and refuses each request that does not fit [Notion's own description](https://developers.notion.com/openapi.json)
of the API 2026-12-01. The signature was checked with the example of Notion's guide. **It was not tried with a real Notion account yet.**

Files cannot be sent yet.

## Trademarks

This is an independent client for [Notion](https://www.notion.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Notion. Notion is a trademark of Notion Labs, Inc.
