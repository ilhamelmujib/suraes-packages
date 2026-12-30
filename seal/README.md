# seal

Texts, files and columns of a table that only the right people can read.

```sh
suraes add seal                 # writes seal = "0.1" in suraes.toml
```

```suraes
import pkg.seal

// with a password
let locked = seal.lock(bytes, .password(words))
let bytes = seal.open(locked, .password(words))?

// for somebody with a key: sealing needs only the public one
let mine = seal.newKey()                                   // keep mine.secret() where your secrets are
seal.lockFile("backup.sql", "backup.sql.age", .keys([mine.publicKey()]))?
seal.openFile("backup.sql.age", "backup.sql", .keys([mine]))?
```

What comes out are files of [`age`](https://age-encryption.org): its program and its libraries in other languages open them, and this
package opens theirs. `lockText` gives lines that fit into a mail.

`openFile` writes in pieces, so a file may be larger than the memory, and gives the result its name only when all of it was right.

## Values and files of the program itself

```suraes
let box = seal.box([key])                                  // from seal.boxKey(), kept outside of the database
let phone = box.close("0812 3456 7890", "patient.phone {id}")
box.open(phone, "patient.phone {id}")?
```

- **It opens only at its place.** Somebody who can write to the table cannot put the phone number of one row into another. For files
  (`closeBytes`, `openBytes`) the place can be the name.
- **The key can change.** `seal.box([newer, older])` seals with the first and opens with all. When `isOld` is true, open it and close it
  again.
- **To find a value again,** keep `box.mark(phone, "phone")` in a column beside it. It is the same for the same value, so it tells which
  rows are alike; use it only where you search.

## What to know

- A forgotten password or a lost key is final.
- With `.keys`, the file does not say who sealed it: anybody with the public key can make one.
- A password costs about two seconds and 256 MB to try, on purpose. `work:` changes that for sealing, and `most:` says how much you will
  spend on opening a file from a stranger.
- Keys that begin with `AGE-SECRET-KEY-PQ-`, which `age-keygen` makes by itself since `age` 1.4, are not read yet; `age-keygen -pq=false`
  makes the right ones. What is sealed for a key today could be opened by a quantum computer, if one is ever built. A password and a box
  do not have this weakness.
- The passwords of your users do not belong here: keep only a hash of them, as `auth` does.
- **Nobody outside has reviewed this package yet.** It agrees with all 128 test files of the format that do not need those newer keys,
  and with the `age` program in both directions. The ciphers are those of the standard library; scrypt, which that does not have, is in
  [`src/scrypt.sur`](src/scrypt.sur).

[`examples/backup.sur`](examples/backup.sur) seals a backup on a server that cannot read it later.
