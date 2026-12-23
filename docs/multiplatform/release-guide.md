# From no account to a test build in both stores

For someone with a suraes app that runs on a simulator or an emulator. The app is described in the
`[app]` table of its `suraes.toml`; every setting is in the
[packager's README](../../ui/tools/app/README.md). `app` below is that packager.

> **What this guide rests on.** The commands were run on 23 December 2026 as far as they go without a
> store account. No build made by suraes has been accepted by App Store Connect or by Google Play yet
> (WP-06, WP-07). The steps in the two consoles come from Apple's and Google's own pages, read on the
> same day and linked where they are used. Store rules change: read the linked page before you rely
> on a number.

## Before either store

1. **An id you will never change.** `id = "com.example.todo"` is the bundle id on iOS and the package
   name on Android. After the first upload it is fixed.
2. **A version and a build number.** `version = "1.0.0"` is what people see. `build = 1` must go up
   with every upload, in both stores.
3. **An icon** of 1024 × 1024 without transparency: `icon = "icon.png"`.
4. **A privacy policy** at an address of your own. Google Play asks for one even from an app that
   collects nothing ([Data safety](https://support.google.com/googleplay/android-developer/answer/10787469)).
5. **If people can make an account, they must be able to delete it in the app.** Apple:
   [guideline 5.1.1(v)](https://developer.apple.com/support/offering-account-deletion-in-your-app/);
   switching the account off is not enough. Google asks for the same, and also for a
   [web page](https://support.google.com/googleplay/android-developer/answer/13327111) where someone
   who removed the app can ask for it.
6. **Keep `build/app/symbols`** of every version you send. Without it a crash report has no function
   names (`app symbolicate`).

## The App Store

You need a Mac with Xcode 26 or later; since 28 April 2026 a build must use an iOS 26 SDK or later
([requirements](https://developer.apple.com/news/upcoming-requirements/)).

### 1. The account

Join the [Apple Developer Program](https://developer.apple.com/programs/enroll/): 99 USD a year.
A person needs an Apple Account with two-factor authentication and their legal name. A company also
needs a D-U-N-S number, a website on its own domain and a work address on that domain.

### 2. The app and its papers

In the [developer portal](https://developer.apple.com/account/resources):

1. **Identifiers**: add an App ID with your `id`. Turn on what the app uses: Push Notifications for
   `push = true`, Associated Domains for `hosts` under `[app.links]`.
2. **Certificates**: an *Apple Distribution* one. Xcode makes it and puts it in your Keychain:
   Settings, Accounts, Manage Certificates.
3. **Profiles**: a new one for *App Store Connect*, for that App ID and certificate. Download it.

In [App Store Connect](https://appstoreconnect.apple.com), under Apps, add a new app with the same id.

### 3. `suraes.toml`

```toml
[app]
name = "Todo"
id = "com.example.todo"
version = "1.0.0"
build = 1
icon = "icon.png"
uses-encryption = false

[app.ios]
profile = "Todo_App_Store.mobileprovision"

[app.privacy]
types = ["NSPrivacyCollectedDataTypeEmailAddress"]
linked = ["NSPrivacyCollectedDataTypeEmailAddress"]
```

- `uses-encryption` answers Apple's question about encryption that is **not exempt**. suraes brings
  its own TLS instead of the system's, so do not copy the `false` above: read
  [Apple's page](https://developer.apple.com/documentation/security/complying-with-encryption-export-regulations)
  and decide for your app. This guide cannot answer it for you.
- `types` lists what the app sends off the phone, `linked` those kept with who the person is. The
  App Privacy answers in App Store Connect must say the same.
- Keep the profile out of the repository if the repository is public.

### 4. Build and send

```sh
app ios archive          # build/app/ios-device/Todo.ipa
```

It refuses a development certificate or profile, an icon with transparency, and a missing
`uses-encryption`, and says what to do.

To send it, make a key in App Store Connect under Users and Access, Integrations, and put the file in
`~/.appstoreconnect/private_keys/`. It can be downloaded once.

```sh
export SURAES_ASC_KEY_ID=…  SURAES_ASC_ISSUER=…
app ios upload           # Apple checks the .ipa, then it is sent
```

`upload` uses `xcrun altool`, which Apple still lists for
[uploads](https://developer.apple.com/help/app-store-connect/reference/upload-tools) (only notarizing
with it has ended). The Transporter app from the Mac App Store sends the same `.ipa` if `altool`
gives trouble.

### 5. TestFlight

The build shows up in App Store Connect under TestFlight when Apple has processed it.
[Up to 100 people of your own team](https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/)
can install it at once. Others, up to 10,000, can after a review of the first build. A build works
for 90 days.

### 6. Before the review for the store

- **Age rating**: answer the questions, which changed on 31 January 2026.
- **Trader status**: Apple wants a
  [declaration](https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements/)
  even if you do not sell in the EU. An app without one is taken out of the store in the EU.
- **App Privacy**, screenshots, a description, and a login for the reviewer if the app needs one.

## Google Play

### 1. The account

A [Play Console account](https://support.google.com/googleplay/android-developer/answer/6112435)
costs 25 USD once, and Google may ask for an identity document. **Choose person or company with
care:** a personal account made after 13 November 2023 must first run a
[closed test](https://support.google.com/googleplay/android-developer/answer/14151465) with at least
12 people who stay in it for 14 days without a break, and then ask for access to production. That
answer usually takes seven days or less. The page asks this only of personal accounts.

### 2. The upload key

```sh
keytool -genkeypair -keystore upload.jks -alias upload -keyalg RSA -keysize 2048 -validity 10000
```

`keytool` asks for a password: do not write it on the command line. Keep `upload.jks` and the password
in two safe places outside the repository.

This is the **upload key**: it proves to Google that a bundle is from you. The key people's phones
check is another one, which Google makes and keeps
([Play App Signing](https://support.google.com/googleplay/android-developer/answer/9842756)). So a lost
upload key is not the end: the console has *Request upload key reset*.

### 3. `suraes.toml`

```toml
[app.android]
permissions = ["INTERNET"]
keystore = "upload.jks"
key-alias = "upload"
```

The default target is API 36, which Google Play has asked of new apps and updates
[since 31 August 2026](https://developer.android.com/google/play/requirements/target-sdk).

### 4. Build

Get [bundletool](https://github.com/google/bundletool/releases) (`brew install bundletool`, or the
`.jar` with `BUNDLETOOL=/path/to/it.jar`), then:

```sh
read -rs SURAES_KEYSTORE_PASS && export SURAES_KEYSTORE_PASS   # type the password
app android --release --aab      # build/app/android/Todo-release.aab
```

The password goes to the signing tools through the environment or a file only you can read, never as
an argument. The bundle holds the symbols the Play Console shows crashes with, and asks for libraries
aligned to 16 KB pages, without which
[updates cannot be released from 1 February 2027](https://developer.android.com/guide/practices/page-sizes).

To try on a phone or an emulator what Google would hand out:

```sh
bundletool build-apks --bundle=build/app/android/Todo-release.aab --output=todo.apks --connected-device
bundletool install-apks --apks=todo.apks
```

Without a key of its own, bundletool signs these with a debug key, so remove any other copy of the app first.

### 5. Internal testing, then the rest

1. Create the app in the Play Console.
2. **Testing, Internal testing**: make a release, upload the `.aab`, add the testers' addresses. It
   needs neither the closed test nor the data safety form.
3. **App content**: the privacy policy, the *Data safety* form (every app beyond internal testing,
   one that collects nothing included), the age questionnaire, and a login for the reviewer.
4. The closed test if your account needs one, then production.

An APK given out **outside** Play is affected by
[developer verification](https://developer.android.com/developer-verification), which began in
Brazil, Indonesia, Singapore and Thailand on 30 September 2026.

## When something is refused

| It says | Do |
|---|---|
| `no Apple Distribution certificate in the keychain` | step 2 of the App Store; a development certificate is not enough |
| `is a development or ad hoc profile` | download a profile of the *App Store Connect* kind |
| `the profile is for … not for the bundle id` | `id` and the App ID must be the same |
| `--aab needs bundletool` | step 4 of Google Play |
| the version code was already used | raise `build` |
| the bundle is signed with the wrong key | `keystore` must be the upload key the console knows |

Something else: open an issue with the store's exact words, without account names, ids or tokens.
Refusals are the part of this guide that nobody has met yet.
