# imap

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/imap-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="protocol" src="https://img.shields.io/badge/protocol-IMAP4rev1%20and%20rev2-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Every mail that comes in, once, also when the connection breaks:** reads a mailbox for a help desk, an inbox for invoices or an assistant. Finds, marks and moves mails, and takes them apart into texts, people and files, also the ones that break the rules. No C library, no other package.

```sh
suraes add imap         # or imap@0.1.0
```

Needs Suraes 0.7. To send mail, there is [smtp](../smtp/).

## New mail as it comes

```suraes
import pkg.imap.{Account}
import std.env
import std.fs

fun main() fails {
    let account = Account(server: "imap.example.com", username: "help@example.com", password: env.var("IMAP_PASSWORD") ?? "")
    let feed = account.follow("INBOX", after: fs.readText("place.txt").ok())
    while let some(letter) = feed.next()? {
        print("{letter.mail.from.first()?.email ?? "?"}: {letter.mail.subject}")
        print(letter.mail.words())
        for file in letter.mail.files {
            print("  {file.name}, {file.bytes.count} bytes")
        }
        fs.writeText("place.txt", letter.place)?
    }
}
```

The server tells of new mail at once (`IDLE`); one that cannot is asked every 15 seconds. When the connection breaks, it is made again, and what came in between is read then. `letter.place` is where the program is: keep it when a mail is done, and give it to `after` at the next start. A program that stops between the two sees that mail once more. When the server numbers its mails anew, which makes the numbers of before worthless, it goes on by the time at which they came.

Without `after` it begins with the mails that come from now on, with `all: true` with the first in the folder. `feed.use { it.move([letter.uid], "Done") }?` does something with the mail over the same connection, and `feed.stopper` ends the waiting from another task.

## A mailbox

```suraes
import pkg.imap
import std.env

fun main() fails {
    let box = imap.connect("imap.example.com", "ann@example.com", env.var("IMAP_PASSWORD") ?? "")?
    let _ = box.open("INBOX")?
    let uids = box.find(isRead: false, from: "billing@", since: "2027-03-01")?
    for l in box.letters(uids)? {
        print("{l.mail.subject}: {l.mail.files.count} files")
    }
    box.mark(uids, isRead: true)?
    box.move(uids, "Invoices")?
}
```

| | |
|---|---|
| `folders()`, `folder(.sent)?` | all folders, and the one for something, whatever it is called |
| `open(name, readOnly:)`, `create`, `rename`, `remove` | folder names are ordinary text: `Entwürfe`, `東京` |
| `find(isRead:, isFlagged:, from:, to:, subject:, text:, id:, since:, before:, above:)` | the numbers of the mails that fit |
| `letter(uid)`, `letters(uids)`, `heads(uids)`, `source(uid)` | whole mails, only who, what and when, or the bytes of an `.eml` file |
| `mark`, `flag`, `move`, `copy`, `delete` | reading a mail does not mark it as read |
| `add(folder, bytes)` | puts a mail there, for example a sent one |
| `wait(seconds)` | until something new is in the open folder |

## A mail

`letter.mail`, or `imap.parse(bytes)` for an `.eml` file or what a web hook brings: `from`, `to`, `cc`, `replyTo`, `subject`, `date`, `id`, `answers`, `thread`, `text`, `html`, `files`, and `header("List-Id")` for the others. `words()` is the text, or the words of the HTML when there is no text.

It never fails: what cannot be read is left out or stays as it is. Names of files come without folders in front of them. An address that could be read in two ways, as `ann@example.com@evil.example`, has an empty `email`, since programs that decide by it who somebody is have been fooled that way. Remember that anyone can write any `From`: it proves nothing.

## Logging in

Port 993 is encrypted from the start, any other must offer `STARTTLS`; certificates are checked. A password never goes unencrypted over the network. Servers that want a token instead of a password take `token: some({ freshToken() })`, which is asked at every connection.

## Not there

- Reading one file of a mail without the rest of it, sorting and threads by the server, quotas and rights.
- Checking signatures (DKIM, S/MIME, PGP), and `winmail.dat` files, which stay files.
- Letters of GB 18030 that take four bytes, where they are not beyond the first 65,536.

## How it was checked

- **Dovecot 2.4**: everything above but tokens. While 150 mails came in, the server was stopped and started four times: `follow` gave each of them once, in their order. The same tests passed when it hid `IDLE`, `MOVE`, `UIDPLUS`, `LITERAL+` and `SASL-IR`, as older servers lack them.
- **184 mails** out of the tests of Stalwart's mail-parser, many of them broken on purpose: people, subject, date, texts and files are the same as it finds in 158. The other 26 are broken in ways where the two choose differently, or have letters without a named set, which are read here. Each was also cut off at 20 places without a crash.
- **45 character sets**: every letter that Python's codecs know, 8,456 lines of text, reads the same.
- **Speed**, on one laptop that was not idle: 1,480 mails (5.4 MB) were read and taken apart in 110 to 176 ms; Python's `imaplib` and `email` took 2,260 ms and more.
- The tests passed on ARM and Intel processors.
- **Not tried:** Gmail, Outlook and other providers, and a login with a real token.
