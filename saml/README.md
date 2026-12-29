# saml

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/saml-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="protocol" src="https://img.shields.io/badge/protocol-SAML%202.0-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Lets the people of a company sign in to your program with their account there** (single sign-on). The company says who they are; your program sees no password. Who somebody is gets read only from the very bytes that the company signed, so the attacks that let strangers in elsewhere have nothing to work with. No C library, no other package.

```sh
suraes add saml         # or saml@0.1.0
```

Needs Suraes 0.7.

## Signing in

You need two addresses in your program, and the metadata of the provider: a piece of XML that Keycloak, Entra, Okta and the others show or offer for download.

```suraes
import pkg.saml
import std.fs

fun main() fails {
    let app = saml.service(entity: "https://app.example.com/saml/metadata", acs: "https://app.example.com/saml/acs")?
    let company = saml.provider(fs.readText("provider.xml")?)?
    print(app.metadata())                     // for the provider: show this at the first address
    let go = app.signIn(company, relay: "/reports")
    print("send the browser to {go.url}, and keep {go.id} in a cookie")
}
```

The browser comes back with a form posted to `acs`:

```suraes
import pkg.saml.{Person, Provider, SamlError, Service}

fun cameBack(app: Service, company: Provider, form: [String: String], cookie: String?) fails SamlError -> Person {
    let ann = app.accept(company, form.get("SAMLResponse") ?? "", to: cookie ?? "")?
    print("{ann.id} is in {ann.all("groups").join(", ")}")
    ann
}
```

A whole site is in [examples/site](examples/site/src/main.sur).

Three things to get right in your own program:

- **The cookie with `go.id` needs `SameSite=None; Secure`.** The answer is posted from the page of the provider, and with `Lax` or `Strict` the browser leaves the cookie out. It ties the answer to the browser that asked; an empty one is refused.
- **`RelayState` can be written by anyone.** Redirect to `saml.localPath(…)` of it, which gives `/` for everything that is not a path of your own site.
- **Know people by `provider` and `id` together.** Two companies can both have an `ann`. An `id` whose `format` ends in `:transient` is another one each time.

On an error, write `message()` to the log and tell the person only that it did not work.

## What it says about a person

| | |
|---|---|
| `ann.id`, `ann.format`, `ann.provider` | the name there, what kind of name it is, and who says so |
| `ann["mail"]`, `ann.all("groups")` | attributes, by their name, their friendly name, or the last part of an address such as `…/claims/emailaddress` |
| `ann.signedInAt`, `ann.expires` | when they last showed who they are, and when your session should end too |
| `ann.session` | their session there, for signing out |

`signIn(company, again: true)` has them show anew who they are; compare `signedInAt` afterwards. `accept(…, to: nil)` takes an answer that nobody asked for, as when people start from the page of their provider: then somebody can bring another person's browser into an account of their own, so allow it only where that does no harm.

## Signing out

Give `service` an address `signedOut:` too. End the session in your program, then send the browser to `app.signOut(company, ann)`. What comes to that address is read by `signedOut`:

```suraes
import pkg.saml.{Provider, SamlError, Service}
import pkg.saml

fun atTheDoor(app: Service, company: Provider, rawQuery: String) fails SamlError -> String =
    when app.signedOut(company, rawQuery)? {
        .back(relay) -> saml.localPath(relay)
        .asked(l) -> {
            // they signed out in another program: end the sessions of l.id here, then go on
            print("{l.id}, sessions {l.sessions.join(", ")}")
            l.reply
        }
    }
```

## What is refused

- An answer whose signature is not from a certificate in the metadata. Certificates in the answer itself are not even looked at. Certificates count until you take new metadata: that their own date has passed is not checked, as is usual with SAML.
- SHA-1, HMAC, and every way of signing but the one that providers use (exclusive canonicalization over the whole assertion or response).
- Document types, processing instructions, two elements with the same ID, and XML of a depth or with a number of attributes that no provider sends.
- An answer for another program, address or request, from another provider, too old, too new, or used before. Clocks may differ by 60 seconds (`skew:`).

Used answers are remembered in memory. If your program runs on several machines, forget the request's `id` once it has been answered.

## Not there

- Encrypted assertions. The error says so; turn that off at the provider, since https already keeps the answer secret from others.
- Being the provider, and the artifact and SOAP bindings. Requests go by redirect, answers come by form.
- Metadata that is fetched and renewed by itself, and checking a signature on it: take it over https, and take it anew before `validUntil`.
- SHA-1 for old providers, inclusive canonicalization, and RSA-PSS.

## How it was checked

- **Keycloak 26.8.4**, a real one: it read this package's metadata and checked its signed requests, and people signed in and out through its pages, with the assertion, the response or both signed. In a browser, signing out at Keycloak ended the session in the example too. `tests/server.sh` does the part without a browser again.
- **63 answers as attackers and wrong setups make them**, all refused: the eight known ways to wrap a signature, each with a new and with the same ID, a forged second `SignedInfo`, a forged digest in a comment, a signature over nothing, HMAC with the public certificate, and others. They were made with lxml, not with this package.
- **Damage**: an answer changed or cut off at every seventh byte never made anybody somebody else.
- **The signed form of XML**: 20,000 random documents came out the same as with lxml. An `&` in the address of a namespace was left out of those: lxml writes it unescaped there, against the standard.
- **Nobody else has reviewed this code yet.** For a sign-in that much depends on, have somebody do it.
- **Not tried:** Microsoft Entra, Okta, Google Workspace, AD FS and Shibboleth.
