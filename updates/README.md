# updates

New versions for a program on a computer: it finds them, checks who made them, puts them in place, and has the version before back when the new one does not start. For
programs that people fetch from your own site, with a window or in a terminal; what comes from an app store is brought up to date by that store.

```sh
suraes add updates            # writes updates = "0.1" in suraes.toml
```

```suraes
import pkg.updates.{Updater}

fun main() -> Result[(), Error] {
    let updater = Updater(app: "com.example.ledger", version: "1.4.0",
        feed: "https://example.com/ledger/updates.txt", keys: ["SGk1AJnyLHPYo1+rBPTrStJsPj9d0AbWpJJzUK5VE3k="])
    updater.begin()                              // the first thing the program does

    openTheBooks()?
    updater.well()                               // it works: the version before may go

    if let new = updater.check()? {
        print("There is a version {new.version}: {new.notes}")
        updater.install(updater.fetch(new)?)?    // in use at the next start
    }
    ok(())
}
```

With a window, do `check` and `fetch` in a task, show `fetch(new, onProgress: …)`, ask, and call `updater.restart()` once all is saved.

## Making a version

Once, for each program:

```suraes
let k = updates.keys()
print(k.open)        // goes in the program
print(k.secret)      // stays with you: in a password manager and the secrets of your CI
```

**Keep the secret half safe, and keep a copy.** Who has it can put any program on the computers of all who use yours. When it is lost, none of them gets another version
by itself.

For each version, after it is built (and signed and notarized, for macOS):

```suraes
updates.pack("dist/Ledger.app", "dist/ledger-1.5.0-mac.tar.gz")?
updates.pack("dist/ledger", "dist/ledger-1.5.0-linux.tar.gz")?
let page = updates.page("com.example.ledger", "1.5.0", [
    "aarch64-macos": "dist/ledger-1.5.0-mac.tar.gz",
    "x86_64-linux": "dist/ledger-1.5.0-linux.tar.gz",
], env.var("LEDGER_SECRET").unwrap(), notes: "Faster lists.")?
fs.writeText("dist/updates.txt", page)?
```

Put the files on your site first and `updates.txt` last. Any place that serves files will do. [release.sur](examples/release.sur) is this as a small tool.

## What is checked

1. The page is signed with one of `keys` (Ed25519), is for this `app`, and tells of a newer version. An older one is never taken, whoever signed it.
2. The file is as long as the page says and has the same SHA-256.
3. The new program is started once, where it was unpacked, and has to answer with its name and version: `begin` does that. One that lacks a library, or was made for
   another processor, is not put in place.
4. After that it has two starts (`tries`) to reach `well()`. If it does not, the third start puts the version before back, runs that, and does not offer the bad one again.

So every version has to call `begin()` first and `well()` once it works. A program that is closed before `well()` counts as one that failed: do not call it late.

## Good to know

- `place` is what is replaced: the `.app`, or else the program's file. For a program with files beside it, give its folder: `place: "/Users/ana/ledger"`. All in it is
  replaced, so keep nothing there that people made.
- Its own folder beside the program, `.Ledger.app.updates`, holds the version before and what is being fetched.
- `updater.hindrance()` says why it cannot be done here, in words for people: there is no right to write there, or the program came from Homebrew, Nix, Snap, Flatpak or
  a store, which bring new versions themselves. It never asks for a password.
- A version that goes back finds the data that the newer one left. Change how data is kept only after `well()`, or in a way that the version before can read.
- A file is replaced in one step. A folder takes two, and when the power fails exactly between them the program is in that folder under the name `before`.
- To change keys, bring a version with both the old and the new open half in `keys`, signed with the old; sign with the new one after that.
- Someone between you and the program can hide a new version, but not change one. Those who use it see that only as "no newer version".
- It uses the `tar` that macOS, Linux and Windows 10 and later have.
- Tried on macOS. It compiles for Linux and Windows but was not run there; on Windows a folder that a running program is in cannot be replaced, so give it a single
  file there.

There are no parts of files (every version is fetched whole) and no giving it to some people first.
