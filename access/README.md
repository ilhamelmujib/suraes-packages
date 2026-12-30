# access

Who may do what, said in one place. The server asks it, the app shows its buttons by it, and a query gives only the rows for
which it holds.

```sh
suraes add access               # writes access = "0.1" in suraes.toml
```

```suraes
import pkg.access.{Access, field}

@derive(Json)
enum Can: Equatable { readArticle, editArticle, removeArticle, invite }

fun may(who: Person) -> Access[Can] {
    let ours = field("team").is(who.team)
    var a = Access[Can]()
    a.allow([.readArticle], ours)
    a.allow([.editArticle], ours.and(field("author").is(who.id)))
    if who.isAdmin {
        a.allow([.editArticle, .removeArticle], ours)
        a.allow([.invite])
    }
    a.forbid([.editArticle, .removeArticle], field("isLocked").is(true))
    a
}
```

Nothing is allowed until a rule says so. Rules add up, and what is forbidden stays forbidden, whatever else is allowed.

## Asking

```suraes
may(who).can(.editArticle, article)          // true or false, for this article
may(who).check(.editArticle, article)?       // the same as an error, `Denied`, for the start of a use case
may(who).always(.invite)                     // for what is done to no thing
may(who).ever(.editArticle)                  // for some articles at least: whether to show the menu at all
```

The thing is any struct with `@derive(Json)`; `field` names a field as it is in its JSON, `field("owner.team")` one inside
another. A field that the thing does not have is a mistake in the program, so it panics; it never lets somebody in.

| | |
|---|---|
| `is(x)`, `among([x, y])` | the same as this, or as one of these |
| `below(x)`, `above(x)`, `most(x)`, `least(x)` | less, more, at most, at least |
| `isNone()` | there is no value |
| `a.and(b)`, `a.or(b)`, `a.not()` | together |

**No value is never the same as another**, not even as no value: with `field("team").is(who.team)`, a person without a team
does not get everything that has none.

## The rows of a query

Asking for each row after reading them all is slow, and makes pages of uneven length. `condition` gives the same rules to
the database:

```suraes
let c = may(who).condition(.readArticle, after: 1)       // the statement has one parameter before it
db.query("select * from article where title ilike $1 and {c.sql} limit 20", [.text(q)] + c.args.map(param))?
```

The values are parameters, never part of the text. The package knows no database, so a line for yours turns them into its
own; for [`postgres`](../postgres):

```suraes
fun param(a: access.Arg) -> postgres.Value = when a {
    .bool(b) -> .bool(b)
    .int(n) -> .int(n)
    .double(x) -> .double(x)
    .text(s) -> .text(s)
}
```

A column has the name of its field written as databases do, `dueAt` as `due_at`. Say another with
`field("team", column: "a.team_id")`. For SQLite and MySQL, give `mark: { _ -> "?" }`.

Texts are compared letter by letter in the program, and by the collation of the column in the database. Dates written as
`2026-12-31` are the same in both; for `below` and `above` on names, they may differ.

## The buttons of the app

An `Access` is JSON. Send it with the person who signs in, and the app asks the same questions with the same words:

```suraes
if me.may.can(.removeArticle, article) { Button("Remove") { remove(article) } }
```

That only decides what is shown. The server still asks for itself on each request.

[`examples/articles.sur`](examples/articles.sur) shows all of it.
