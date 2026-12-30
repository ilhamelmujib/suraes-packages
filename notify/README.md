# notify

Something happened, and people should hear of it: in the app, by mail, on their phone, each as they like it.

```sh
suraes add notify               # writes notify = "0.1" in suraes.toml
```

Needs PostgreSQL, and sends with [`jobs`](../jobs). You say what people can be told about, and how each of it goes out:

```suraes
import pkg.notify
import pkg.notify.{Plan}

@derive(Json)
enum About: Equatable + CaseIterable { reply, news, newDevice }

let notices = notify.open(queue, About.allCases, ways: [
    notify.way("mail", wait: 600) { p -> mailTo(p) },
    notify.way("push", isLoud: true) { p -> pushTo(p) },
]) { about ->
    when about {
        .reply -> Plan(ways: ["app", "mail", "push"])
        .news -> Plan(ways: ["app"], also: ["mail"])               // a mail only for who asks for it
        .newDevice -> Plan(ways: ["mail"], isAlways: true)         // nobody can turn it off
    }
}
notices.install()?                                                 // makes the tables if they are not there
```

A new kind does not compile until it has a plan. Then, wherever something happens:

```suraes
db.transaction { c ->
    answers.add(c, topic, text)?
    notices.tell(c, person: "42", about: .reply, title: "Budi answered you", link: "/topic/7")
}?
```

It is one transaction: nobody is told of an answer that was not stored, and none is forgotten.

## What it takes care of

- **Several in one mail.** With `wait: 600`, a mail goes ten minutes after the first notice, with all that came until then.
  What was seen in the app meanwhile is left out, and when nothing is left, no mail goes.
- **Quiet hours.** `notices.keepQuiet(c, "42", from: "22:00", until: "07:00", zone: "Asia/Jakarta")`: ways with `isLoud`
  wait for the morning, and then come as one.
- **Choices.** `notices.choices(c, "42")` is the page of settings, `choose(c, "42", .reply, "mail", isOn: false)` a switch on it.
- **Failures.** A way that fails is tried again, ten times in about four hours.
- **`isAlways`** is for what must arrive, such as a sign-in from a new device: no choice, no waiting, no quiet hours, and it
  goes out also when somebody saw it in the app, who may be the wrong person.

## A way

A way is a function that gets the person and what to tell them. With [`mail`](../mail) and [`push`](../push):

```suraes
fun mailTo(p: notify.Parcel) fails Error {
    let user = users.find(p.person)?
    let links = p.notices.map { mail.link(it.title, "https://example.com{it.link}") }
    post.send(user.email, mail.letter(if p.notices.count == 1 { p.notices[0].title } else { "{p.notices.count} new" }, blocks: links))?
}

fun pushTo(p: notify.Parcel) fails Error {
    for token in users.phones(p.person)? {
        if let .err(e) = phones.send(token, push.Message(title: p.notices.last()?.title ?? "")) {
            if e.isDead() { users.forgetPhone(token)? }
        }
    }
}
```

It may run twice for the same parcel, when the program ends just after sending.

Every process opens the notices the same way. The one with the runner of `jobs` also says:

```suraes
var workers = Workers()
notices.work(&workers)
jobs.start(queue, workers)?
```

## In the app

```suraes
notices.unseen(c, "42")?                   // the number at the bell
notices.list(c, "42", before: lastId)?     // a page, the newest first
notices.see(c, "42")?                      // all seen; `ids:` for some
notices.visit(c, "42", "/topic/7")?        // seen because the topic itself was opened
```

`notices.clean(c, days: 90)` is for a job of each night, `notices.forget(c, "42")` for somebody who leaves. `notify.sql()` gives the
SQL of the tables for a project with migrations.

Letters to thousands of customers are something else: this is for what concerns one person.

[`examples/inbox.sur`](examples/inbox.sur) runs all of it with a printed mail and push.
