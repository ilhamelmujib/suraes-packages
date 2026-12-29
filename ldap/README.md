# ldap

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/ldap-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="protocol" src="https://img.shields.io/badge/protocol-LDAPv3-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Lets people sign in with the account they have at work,** and finds people and groups in Active Directory, OpenLDAP and other directories. The mistakes that other programs were broken into by cannot be made here: an empty password is never right, what somebody types is never read as a part of a search, and passwords do not go over the network unencrypted. No C library, no other package.

```sh
suraes add ldap         # or ldap@0.1.0
```

Needs Suraes 0.7.

## Signing in

```suraes
import pkg.ldap
import std.env

fun main() fails {
    let dir = ldap.connect("ldaps://dc1.example.com", user: "app@example.com", password: env.var("LDAP_PASSWORD") ?? "")?
    when dir.signIn("ann", "what Ann typed") {
        ok(ann) -> print("Welcome, {ann["displayName"] ?? ann.dn}")
        err(.denied(.wrong)) -> print("Wrong name or password.")
        err(.denied(why)) -> print("Not now: {why.message()}.")
        err(e) -> print(e.message())
    }
}
```

`user` is an account for the program, which looks people up. The name that somebody types may be their `uid`, `sAMAccountName`, `userPrincipalName` or `mail` (`signInBy:`). When it fits two people, neither is let in. `people:` says who may come in at all:

```suraes
import pkg.ldap

fun open(password: String) fails ldap.LdapError -> ldap.Directory =
    ldap.connect("ldaps://dc1.example.com, ldaps://dc2.example.com", user: "app@example.com", password: password,
        people: .equals("memberOf", "cn=staff,ou=groups,dc=example,dc=com"))
```

Without an account for the program, `signInAs: "uid=?,ou=people,dc=example,dc=com"` or `signInAs: "?@example.com"` makes the name for the server out of what was typed.

`.denied` says `wrong`, `expired`, `mustChange`, `locked`, `disabled`, `ended` or `notNow`, as far as the server tells: Active Directory does, OpenLDAP with its password policy. After `mustChange`, `dir.setPassword(dn, new, old: old)` changes it as by the person themselves.

Keep `ann.id()` to know somebody again, not the name or the `dn`: those change when people marry or move to another department.

## Finding

```suraes
import pkg.ldap
import std.env

fun main() fails {
    let dir = ldap.connect("ldaps://ldap.example.com", user: "cn=app,dc=example,dc=com", password: env.var("LDAP_PASSWORD") ?? "")?
    let typed = "smi"
    for e in dir.find(.all([.equals("objectClass", "person"), .startsWith("sn", typed)]), attributes: ["cn", "mail"])? {
        print("{e["cn"] ?? ""}: {e.all("mail").join(", ")}")
    }
    let same = ldap.filter("(&(objectClass=person)(sn=?*))", [typed])?
    print("{(dir.find(same)?).count} people")
}
```

A search takes a `Filter`, not a text. In `ldap.filter`, the values for the `?` go beside the text, as with SQL: `*)(uid=*` is then a strange name and nothing more. Do not put them into the text yourself.

| | |
|---|---|
| `find(filter, base:, within:, attributes:, most:)` | all that fit, also more than the 1,000 that a server gives at once |
| `each(filter) { e -> … }` | one by one, without holding all of them |
| `entry(dn)` | one entry, nil when there is none |
| `groups(dn)`, `isIn(dn, group)` | also through groups in groups, and in Active Directory the primary group, which `memberOf` leaves out |
| `e["mail"]`, `e.all("mail")`, `e.bytes("jpegPhoto")` | values; capitals in names do not matter |
| `e.id()`, `e.sid()`, `e.time("pwdLastSet")` | what stays the same for ever, the Windows identifier, and times in both ways to write them |
| `ldap.name`, `parts`, `isSame`, `isUnder` | names of entries, made and compared |

Active Directory gives only the first 1,500 members of a group; `entry` and `find` fetch the others.

## Changing

```suraes
import pkg.ldap.{Directory, LdapError}
import pkg.ldap

fun hire(dir: Directory, name: String, uid: String, team: String) fails LdapError {
    let dn = ldap.name("cn", name, "ou=people,{dir.base()}")
    dir.add(dn, ["objectClass": ["inetOrgPerson"], "cn": [name], "sn": [name], "uid": [uid]])?
    dir.setPassword(dn, "a first password")?
    dir.change(team, [.add("member", [dn])])
}
```

`change` does all of its changes or none. `move` renames or moves an entry, `remove` removes it. When the connection breaks during a change, that is an error and not a second try, since nobody knows whether the first was done; a search is asked again.

## The connection

`ldaps://` is encrypted from the first byte, `ldap://` must take STARTTLS; certificates are checked, a company's own with `roots: "ca.pem"`. Only `ldap://localhost` goes without. In a closed network of containers, `security: .unencrypted` allows it, and passwords can then be read on the way.

Of several servers with commas between them, the next is taken when one does not answer. A `Directory` can be shared by all tasks of a program: it opens up to `connections` (4) and as many for signing in, and makes them again when they break.

## Not there

- Kerberos, NTLM and client certificates (SASL): only a name and a password. Where Active Directory asks for channel binding, that is for those, not for this.
- Going on at another server by itself (referrals): the error names it.
- Following changes as they happen, and schema and LDIF files.
- Finding the servers of a domain in the DNS.

## How it was checked

- **OpenLDAP 2.6** and **Samba 4.22 as the domain controller of an Active Directory domain**: everything above, with accounts that were locked, disabled, expired or had to change their password.
- **The same as `ldapsearch`**: 39 searches on both servers gave the same 46,366 entries, attributes and lengths of values.
- A group with 3,200 members came whole from Samba, 1,200 members and pages of entries from OpenLDAP.
- **A server written to misbehave**: it breaks off, answers 150 damaged messages, repeats itself, refuses STARTTLS or slips something in before the encryption.
- **Speed**, against go-ldap on one laptop: the same 34,000 entries, 2,000 small searches and 500 sign-ins took 1.0 billion instructions (go-ldap: 7.8) and 12 MB of memory (66). The time was the same within what a busy machine lets one see: most of it is the server's.
- The filters and names were not looked at by anybody else yet.
- **Not tried:** a real Active Directory of Microsoft, Entra Domain Services, 389 Directory Server and FreeIPA.
