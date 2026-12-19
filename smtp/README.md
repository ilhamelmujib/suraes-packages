<h3 align="center">smtp — an SMTP client in pure suraes</h3>

<p align="center">
  Messages with HTML, attachments and inline images, STARTTLS and implicit TLS, PLAIN, LOGIN, CRAM-MD5 and XOAUTH2 logins,<br>
  pipelining and chunking, one connection for many messages, and a pool.<br>
  On <code>std.net</code> and <code>std.tls</code>: no C library, no OpenSSL.
</p>

## Install

```sh
suraes add smtp               # or smtp@0.2.1
```

smtp 0.2 needs suraes 0.4. With suraes 0.3, use smtp 0.1.0:
`suraes add smtp --git https://github.com/ilhamelmujib/suraes-packages.git --tag smtp-v0.1.0 --dir smtp`.

## Quick start

```suraes
import pkg.smtp
import pkg.smtp.message.{Message}

fun main() -> Result[(), Error] {
    let mail = smtp.connect("smtp.example.com:587", username="ani@example.com", password="secret")?

    var m = Message()
    m.setFrom("Ani Putri <ani@example.com>")
    m.addTo("Budi <budi@example.org>")
    m.subject = "Selamat datang"
    m.text = "Halo Budi,\nselamat datang di suraes."
    m.html = "<p>Halo <b>Budi</b>,<br>selamat datang di suraes.</p>"
    m.attach("catatan.txt", "isi catatan".bytes())

    let receipt = mail.send(m)?
    print(receipt.reply)                       // 2.0.0 Ok: queued as 4F1A2
    mail.quit()
    ok(())
}
```

Port 587 means `STARTTLS` (required), 465 TLS from the first byte; the certificate is checked.
More in [examples/](examples/): [send.sur](examples/send.sur), [attachments.sur](examples/attachments.sur),
[bulk.sur](examples/bulk.sur) (a pool), [errors.sur](examples/errors.sur).

## Benchmarks

The same workloads in suraes and in the clients most used elsewhere: **go-mail** and **net/smtp** (Go),
**lettre** (Rust, blocking and tokio), **nodemailer** (Node) and **smtplib** (Python), all sending to one
sink server (a small SMTP server in Go that reads each message as fast as the socket gives it and drops
it, so that the server is never the slowest part). macOS, Apple silicon, 10 cores, a loopback connection.
Median of 3 runs of a process each, every run the best of 3 rounds. [bench/](bench/) has the programs and
how to run them; [bench/RESULTS.md](bench/RESULTS.md) the details.

**Where suraes is behind**: turning a message with an attachment into bytes, where lettre is 1.5 times as fast
(most of the time is a base64 loop that appends byte by byte); the first message of a process (0.47 ms against
0.36 ms for lettre on tokio, a tie with lettre's blocking transport); the CPU time of a message sent over one
connection, 3–10% above net/smtp and lettre, because suraes spins on the socket for a few microseconds before it
sleeps (that is also why its throughput there is twice theirs); and the memory of a pool (8 MB against 3 MB
for lettre). The small message built at 298,000 a second against lettre's 289,000 is a tie: the difference is
inside the run-to-run spread.

#### Messages per second (higher is better)

| Workload | suraes | go-mail | net/smtp | lettre (sync) | lettre (tokio) | nodemailer | smtplib |
|---|---:|---:|---:|---:|---:|---:|---:|
| one connection, small message | **31,618** | 8,165 | 14,908 | 12,488 | 7,917 | 6,728 | 2,000 |
| one connection, message with 2 bodies and an attachment | **14,276** | 4,645 | — | 7,077 | 5,972 | 1,893 | 718 |
| pool of 8, 16 workers, small message | **62,783** | 15,566 | 27,159 | 31,336 | 30,734 | 11,200 | 2,843 |
| build a small message (no network) | **298,160** | 181,445 | — | 289,360 | — | 11,905 | 4,780 |
| build the message with the attachment | 50,326 | 41,746 | — | **75,798** | — | 2,499 | 1,108 |

#### One message of 10 MB, and the first message (milliseconds, lower is better)

| | suraes | go-mail | net/smtp | lettre (sync) | lettre (tokio) | nodemailer | smtplib |
|---|---:|---:|---:|---:|---:|---:|---:|
| attachment of 10 MB, built and sent | **14.6** | 51.3 | — | 19.9 | 20.3 | 37.8 | 199.3 |
| connect, first message, in the program | 0.47 | 0.56 | 0.41 | 0.49 | **0.36** | 6.88 | 3.42 |
| the whole process, start to exit | **2** | 4 | 4 | 2 | **2** | 39 | 32 |

#### CPU per message (microseconds of user + system time, lower is better) and peak memory (MB)

| | suraes | go-mail | net/smtp | lettre (sync) | lettre (tokio) | nodemailer | smtplib |
|---|---:|---:|---:|---:|---:|---:|---:|
| CPU, one connection, small | 32.6 | 58.5 | **29.2** | 31.3 | 77.9 | 141.6 | 324.6 |
| CPU, pool, small | **54.1** | 197.6 | 108.1 | 94.5 | 91.5 | 102.9 | 509.3 |
| CPU, build a small message | **3.4** | 6.2 | — | 3.5 | — | 52.8 | 212.5 |
| CPU, build the rich message | 20.1 | 39.5 | — | **13.2** | — | 201.4 | 925.5 |
| memory, 10 MB attachment | **25** | 163 | — | 60 | 61 | 196 | 161 |
| memory, pool | 8 | 20 | 19 | **3** | 3 | 212 | 28 |

## What it does

| | |
|---|---|
| `smtp.connect(addr, username=, password=, security=, …)`, `connectUrl(url)` | `smtp://user:pass@host[:port]`, `smtps://…`; a [`Client`](src/lib.sur) is one connection |
| `security=` | `Security.auto` (465 TLS, 587 `STARTTLS`, else `STARTTLS` when offered), `.plain`, `.starttls`, `.opportunistic`, `.tls` |
| `tlsRoots=`, `tlsInsecure=` | a PEM file of the roots to trust (else the system's); skip the check |
| `authMethod=`, `oauthToken=` | `"auto"`, `"plain"`, `"login"`, `"cram-md5"`, `"xoauth2"` |
| `client.send(msg, partial=)` | `MAIL FROM`, `RCPT TO`, `DATA` (or `BDAT`); a `Receipt` with the server's reply, the recipients taken and refused |
| `client.sendEncoded(e)`, `noop()`, `reset()`, `raw(line)`, `quit()`, `close()` | |
| `client.extensions()` | `size`, `eightBitMime`, `smtpUtf8`, `pipelining`, `startTls`, `chunking`, `auth`, … |
| `smtp.pool(addr, size=, …)`, `poolUrl(url)` | `pool.send(msg)`, `with { c -> … }`, `stats()`, `close()` |
| `Message` ([`pkg.smtp.message`](src/message.sur)) | `from`, `to`, `cc`, `bcc`, `replyTo`, `subject`, `text`, `html`, `attach`, `attachInline`, `attachFile`, `headers`; `encode()` |
| `Encoder` | `encode(msg)` many times; what a client uses |

### Messages

```suraes
var m = Message()
m.setFrom("Ani <ani@example.com>")
m.addTo("budi@example.org, \"Putri, Citra\" <citra@example.org>")   // a list is fine
m.addBcc("audit@example.com")                                       // in the envelope, not in the message
m.addReplyTo("support@example.com")
m.subject = "Laporan \u{2013} Desember"                             // sent as an encoded word
m.text = "Laporan ada di lampiran."
m.html = "<h1>Laporan</h1><img src=\"cid:chart\">"                  // text + html: multipart/alternative
m.attachInline("chart", "chart.png", pngBytes)                      // multipart/related
m.attach("ringkasan Desember.csv", csvBytes)                        // multipart/mixed
m.addHeader("List-Unsubscribe", "<mailto:unsubscribe@example.com>")
```

- `Date` (UTC) and `Message-ID` are made when you do not give them (`m.date`, `m.messageId`).
- Non-ASCII subjects and names are RFC 2047 encoded words, bodies are 7-bit when they can be, else
  quoted-printable, or base64 when most of the text is not ASCII (`bodyEncoding`), or 8-bit when
  the client has `eightBit=true` and the server offers `8BITMIME`.
- File names are RFC 2231 parameters when they are not plain ASCII; long headers are folded at
  78 characters; every line break is written as CRLF.
- A value that has a line break (or a NUL) in it, or an address that is not `local@domain`, makes
  `encode()` and `send` return `err(.invalid(…))`: a subject taken from a form cannot add a `Bcc` header.

### Sending, and what goes wrong

```suraes
when mail.send(m, partial=true) {
    ok(r) -> for x in r.rejected { print("{x.address}: {x.code} {x.status} {x.text}") }
    err(e) -> print("{e.code()} {e.enhanced()} {e.isTransient()}")      // 451 4.3.0 true: try later
}
```

`SmtpError` says what failed (`connect`, `tls`, `auth`, `reply(stage, code, status, text)`, `recipient`,
`invalid`, `unsupported`, `io`, `pool`), and `code()`, `enhanced()` (`5.1.1`), `isTransient()` and
`isPermanent()` read the server's reply. With the default `partial=false`, a refused recipient stops the
send (`err(.recipient(…))`, nothing is delivered) and the connection stays usable. Every wait has a timeout:
`timeout` (30 s) for the connection and each reply, `dataTimeout` (120 s) while a message goes out and for
the server's answer to it. After an `io` error the client is closed and every call returns the error.

With `PIPELINING` the commands of one message go out in one write, and for one recipient (or
`partial=true`) the whole transaction is one flight with `DATA` included. With `CHUNKING` the
message is sent with `BDAT`, without dot-stuffing.

### Many messages

A `Client` sends one message at a time and is reused for as many as you like. To send from many
tasks, share a `Pool`; it opens connections as needed (up to `size`), gives a free one to each
`send`, and replaces one that broke, that the server closed while it was idle, or that is older
than `maxLifetime`.

```suraes
let mailer = smtp.pool("smtp.example.com:587", username=user, password=pass, size=4)?
scope {
    for m in messages {
        spawn {
            let _ = mailer.send(m)
        }
    }
}
```

### Not supported

`DSN`, `BINARYMIME` and `REQUIRETLS`; the `GSSAPI` and `NTLM` logins; non-ASCII domain names
(there is no punycode) on a server without `SMTPUTF8`. `CRAM-MD5` needs MD5, which `std.crypto`
does not have, so the package carries its own (for this login only).

## Tests

```sh
suraes test        # the tests that need no server always run
SMTP_ADDR=127.0.0.1:1025 SMTP_API=http://127.0.0.1:8025 SMTP_CA=certs/cert.pem \
    SMTP_USER=suraes SMTP_PASS=secret suraes test
```

`tests/session_test.sur` runs the client against a small server written in the test (the logins,
pipelining, chunking, refused recipients and senders, `SIZE`, timeouts, a pool, …), and the other
files check the encodings byte by byte. `tests/live_test.sur` runs against [Mailpit](https://mailpit.axllent.org)
and reads each message back through its API (headers, bodies, attachments and inline images,
non-ASCII names, 6 MB of attachment, `STARTTLS`, a certificate that is not trusted, a wrong password, a pool);
the top of the file says how to start it. `SMTP_TLS_ADDR` and `SMTP_TLS_API` are a second Mailpit started with
`--smtp-require-tls` for TLS from the first byte. Without `SMTP_ADDR`, or when nothing answers, the live
tests pass without doing anything.

## License

Apache 2.0.
