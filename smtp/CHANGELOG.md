# Changelog

## Unreleased

- A login in a URL may have letters outside ASCII as they are: `ü` in the name or the password made the password wrong.

## 0.2.3

- Runs on Suraes 0.7 too.
- The fields and methods of `SmtpError` that programs use are marked
  `public`. Suraes now refuses the use of a private one from another package, so programs
  need this version with Suraes 0.7. No change in behaviour.
- A text part is searched for a line that starts with a dot with one look at each byte.

## 0.2.2

- Works with Suraes 0.6 too (`suraes = ">=0.4, <0.7"`). No change in the code. The examples are in English.

## 0.2.1

- Works with Suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.2.0

Needs Suraes 0.4.

- Base64 (`encode.base64`, `base64Into`, `unbase64`) is `std.base64`'s now, and the URL's `%xx`
  decoding is `std.url`'s, not copies. `unbase64` still reads sloppy mail (missing or extra
  `=`, stray bits) by falling back to the old lenient loop. Needs Suraes 0.4. No behaviour change.

## 0.1.0

The first release: an SMTP client in pure Suraes, on `std.net` and `std.tls`, with no C
library.

- **Connecting**: `connect` and `connectUrl` (`smtp://`, `smtps://`); plain, implicit TLS
  (`Security.tls`, port 465) and `STARTTLS` (`Security.starttls` required,
  `Security.opportunistic` when offered; `Security.auto` picks by the port); the
  certificate is checked against the system's roots or a PEM file (`tlsRoots`), or not
  (`tlsInsecure`); `EHLO` with a fall back to `HELO`; the extensions of the server
  (`SIZE`, `8BITMIME`, `SMTPUTF8`, `PIPELINING`, `STARTTLS`, `CHUNKING`,
  `ENHANCEDSTATUSCODES`, `AUTH`) in `Client.extensions()`. Data that comes with the reply
  to `STARTTLS` is refused (a downgrade attack).
- **Logins**: `AUTH PLAIN`, `LOGIN`, `CRAM-MD5` (with an MD5 of its own, `std.crypto`
  has none) and `XOAUTH2`; `authMethod="auto"` picks the best the server offers; a
  password in clear text is refused unless the connection is encrypted, on this computer,
  or `allowInsecureAuth` is set.
- **Messages** (`pkg.smtp.message`): `Message` with `From`, `Sender`, `To`, `Cc`, `Bcc`,
  `Reply-To`, `Subject`, text and HTML bodies (`multipart/alternative`), attachments, images
  shown in the HTML (`multipart/related`), `multipart/mixed`, extra headers, `Date` and
  `Message-ID` made when not given; non-ASCII names, subjects and bodies as RFC 2047
  encoded words, quoted-printable or base64 (or 8bit when the server offers `8BITMIME`);
  file names as RFC 2231 parameters; headers folded at 78 characters; every line break
  written as CRLF; a value with a line break in it is refused (no header injection).
- **Sending**: `send` (`MAIL FROM`, `RCPT TO`, `DATA`, with the dots doubled), `sendEncoded`,
  `reset`, `noop`, `raw`, `quit`; `PIPELINING` (the whole transaction in one flight for one
  recipient), `CHUNKING` (`BDAT`), a refused recipient is an `err(.recipient(…))` or, with
  `partial=true`, listed in the `Receipt`; one connection for any number of messages;
  `Pool` (`pool`, `poolUrl`, `with`, `send`, `stats`, `close`) for sending from many
  tasks, replacing connections that broke or are old.
- **Errors**: `SmtpError` with the reply code (`code()`), the enhanced status (`enhanced()`,
  `5.1.1`), `isTransient()` and `isPermanent()`. Every wait has a timeout (`timeout`,
  `dataTimeout`, the pool's `waitTimeout`).
- **Measured** against Go (net/smtp, go-mail), Rust (lettre, sync and tokio), Node
  (nodemailer) and Python (smtplib); see the README.

Not supported: `DSN`, `BINARYMIME`, `REQUIRETLS`, the `GSSAPI` and `NTLM` logins, and
non-ASCII domain names (no punycode) on a server without `SMTPUTF8`.
