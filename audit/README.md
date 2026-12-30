# audit

Who changed what, and when: a log in PostgreSQL, written in the same transaction as the change, that shows it when somebody
changes the log.

```sh
suraes add audit                # writes audit = "0.1" in suraes.toml
```

```suraes
import pkg.audit

let log = audit.open(key: settings.auditKey, hide: ["passwordHash"])     // once for the program
log.install(db)?                                                         // makes the table if it is not there

db.transaction { c ->
    let before = articles.find(c, id)?
    articles.publish(c, id)?
    log.changed(c, who: "ana", thing: "article/{id}", from: before, to: articles.find(c, id)?)
}?
```

When the transaction fails, there is no line; when it succeeds, there is one. The same goes for `added(…, value:)` and
`removed(…, value:)`, and `did(c, "ana", "exported", "customers")` is for what changes no fields.

- **Only what differs is kept**: `changed` compares the two values and writes the fields that are not the same. When all are
  the same, it writes nothing.
- **What must not be read** in a log, such as the hash of a password, is named in `hide`: the line says that it changed, not
  to what.
- `who` and `thing` are texts of yours. Take ids, not names, if a person may ask to be forgotten: a line cannot be changed.

## Reading

```suraes
for line in log.lines(db, thing: "article/12")? {              // the newest first; also who:, before:, limit:
    print("{line.at} {line.who} {line.what}")
    for f in line.fields() { print("  {f.name}: {f.before} → {f.after}") }
}
```

A `Line` is JSON as well, for the page of an app.

## Checking

The database refuses to change or remove a line. Somebody with all rights can switch that off, so each line also carries a
seal, made with your key out of the line and the seal before it:

```suraes
let seen = log.check(db)?
for f in seen.faults { alert(f.text) }           // the line 812 was changed, or not written by this log
```

It finds a line that was changed, one taken out of the middle, and one put in. **It cannot see by itself that the newest lines
were removed.** For that, keep `seen.last` in another place, and give it to the next check: `log.check(db, after: last)`. That
one looks only at what came after.

The key must not be in the database, or whoever changes the log can seal it again. To change the key, give the one before as
`older: [...]`. It is no proof against somebody who has the key, such as whoever runs the server.

## Books

Those who write to a log wait for each other until their transactions end, or the lines could not follow one another. With many
who write at the same time, split it: `book: "{tenant}"` gives each customer a log of their own, checked by itself.

With row rules for each tenant, `book` is the column to look at:

```sql
grant select, insert on audit to app;
alter table audit enable row level security;
create policy tenant_only on audit to app using (book = current_setting('app.tenant_id', true));
```

For a project that keeps its tables in migrations, `audit.sql()` gives the SQL.

[`examples/articles.sur`](examples/articles.sur) makes a log, and then changes it behind its back.
