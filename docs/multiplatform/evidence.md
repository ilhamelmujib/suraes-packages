# Evidence: store rules and the competition

Part of the [multiplatform PRD](PRD.md). Read on 22 December 2026. **read** means the page itself
was opened; **search** means only a search engine's summary was seen, so open the page before
relying on it. Store rules change: check this file again at each release and every quarter.

## Apple

| Rule | What it means for us | Source |
|---|---|---|
| Uploads must be built with Xcode 26 and an iOS 26 SDK or later, since 28 April 2026 | met: built with SDK 27.3 | [Upcoming requirements](https://developer.apple.com/news/upcoming-requirements/), read |
| The deployment target must be iOS 13 or later, since 9 September 2026 | met: 15.0 by default | the same page, read |
| An app built with the iOS 27 SDK must use the scene life cycle or it does not launch | met: `SuraesSceneDelegate`, and the scene manifest in `gen.sur` | [TN3187](https://developer.apple.com/documentation/technotes/tn3187-migrating-to-the-uikit-scene-based-life-cycle), read |
| With the iOS 27 SDK, `Info.plist` must have a launch screen key (error ITMS-90870) | met: `UILaunchScreen` | [TN3208](https://developer.apple.com/documentation/technotes/tn3208-preparing-your-apps-launch-screen-to-meet-app-store-requirements), read |
| With the iOS 27 SDK an app can be resized on iPhone and iPad; `UIRequiresFullScreen` no longer prevents it | **not tested**: WP-13 | [TN3192](https://developer.apple.com/documentation/technotes/tn3192-migrating-your-app-from-the-deprecated-uirequiresfullscreen-key), read |
| Use of a "required reason" API must be declared in a privacy manifest, since 1 May 2024. Five categories: file timestamps, system boot time, disk space, active keyboards, user defaults | The todo app's iOS build imports none of the C functions in these categories that we looked for (`stat` and its family, `getattrlist`, `mach_absolute_time`, `statfs`). Objective-C calls are made by name and were searched in the source: none found. Still ship a manifest (WP-06) | [Required reason API](https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api), read |
| 2.5.2: no downloading of code that changes features | no code over the air in 1.0 | [Review guidelines](https://developer.apple.com/app-store/review/guidelines/) of 16 October 2026, read |
| 5.1.1(v): an app that creates accounts must let the user delete the account in the app | for app authors; put it in the release guide | the same page, read |
| Trader status is required to distribute in the EU | an account matter; put it in the release guide | Upcoming requirements, read |
| More than the default frame rate needs `CADisableMinimumFrameDurationOnPhone` | **not met**: WP-11 | [ProMotion](https://developer.apple.com/documentation/quartzcore/optimizing-iphone-and-ipad-apps-to-support-promotion-displays), read |
| Software for the Mac outside the store must be signed with a Developer ID, use the hardened runtime and be notarized with `notarytool` | WP-15 | [Notarizing](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution), read |
| The icon: 1024 × 1024 without an alpha channel, in an asset catalog, and `CFBundleIconName` at the root of `Info.plist` | **not met**: WP-06. Reported by developers, not found in Apple's documentation | errors ITMS-90713 and ITMS-90717, search |
| Uploads must use the iOS 27 SDK from April 2027 | met | [one blog](https://ecorpit.com/ios-27-app-teams-api-changes-testing-checklist-2026/), search; not on Apple's page yet |

## Google

| Rule | What it means for us | Source |
|---|---|---|
| New apps and updates must target API 36 since 31 August 2026 | met by default | [Target API level](https://developer.android.com/google/play/requirements/target-sdk), search |
| Updates that do not support 16 KB pages cannot be released from **1 February 2027** (apps that target API 35 or later) | met statically: `zipalign -P 16` passes and every segment is aligned to 0x4000. Not run on a 16 KB device | [Page sizes](https://developer.android.com/guide/practices/page-sizes) of 9 December 2026, read. Older posts give earlier dates |
| Target 36 on Android 16: `KEYCODE_BACK` is not dispatched; `android:enableOnBackInvokedCallback="false"` opts out, "temporarily" | **broken today**: WP-02 | [Android 16 changes](https://developer.android.com/about/versions/16/behavior-changes-16) of 16 December 2026, read |
| The same for a `NativeActivity`: the key is taken in `NativePreImeInputStage`, before the native input queue, and `Activity` registers a default callback that leaves the screen | confirms the row above | [ViewRootImpl.java](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android16-release/core/java/android/view/ViewRootImpl.java), [Activity.java](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android16-release/core/java/android/app/Activity.java), read |
| Target 36 on screens of 600 dp or wider: orientation and size limits in the manifest are ignored | **not tested**: WP-13 | Android 16 changes, read |
| Bad behavior: user-perceived crash rate 1.09%, ANR rate 0.47%, over 28 days; 8% for one phone model | the 1.0 gate | [Android vitals](https://developer.android.com/google/play/vitals), search |
| A frame should take under 16 ms; over 700 ms is frozen | targets | [Slow rendering](https://developer.android.com/topic/performance/vitals/render) of 18 December 2026, read |
| Native symbols can be uploaded, inside the bundle or as a zip | WP-08 | [Native symbols](https://developer.android.com/build/include-native-symbols), read |
| From API 31 an app can read the tombstone of its last native crash | WP-08, with no signal handler of our own | [ApplicationExitInfo](https://developer.android.com/reference/android/app/ApplicationExitInfo), read |
| Personal accounts made after 13 November 2023 need a closed test with 12 testers for 14 days before production | decision 3 | [Testing requirements](https://support.google.com/googleplay/android-developer/answer/14151465), search |
| Developer verification began on 30 September 2026 in some countries, worldwide in 2027. Limited accounts can share with up to 50 devices; `adb` still installs anything | matters for APKs outside Play | [Developer verification](https://developer.android.com/developer-verification), read. The countries (Brazil, Indonesia, Singapore, Thailand) come from a search |

## Accessibility law in the EU

The European Accessibility Act has applied since 28 June 2025 to services such as shops and banking
sold to consumers, their apps included. A microenterprise that provides services is exempt: fewer
than 10 people **and** a turnover or a balance sheet of at most 2 million euros
([Article 4(5)](https://www.legislation.gov.uk/eudr/2019/882/article/4),
[Article 3](https://www.legislation.gov.uk/eudr/2019/882/article/3), read). The standard behind it,
EN 301 549, refers to WCAG 2.1 AA in the version the Official Journal cites; version 4.1.1 of
September 2026 refers to WCAG 2.2 AA (search).

It binds the companies that publish apps, not a toolkit. But a company under it cannot choose a
toolkit whose apps fail, so WP-12 aims at **WCAG 2.2 AA**. This is a reading for planning, not legal
advice.

## The competition

### Versions, from their own release lists (read)

| | Latest stable | Date |
|---|---|---|
| Flutter | 3.50 | 11 November 2026 |
| Compose Multiplatform | 1.13.0 | 1 December 2026 |
| React Native | 0.89.1 | 15 December 2026 |
| Expo SDK | 58 (React Native 0.88) | 15 October 2026 |
| .NET MAUI | 11.0.20 | 7 December 2026 |
| Slint | 1.19.1 | 24 November 2026 |
| Dioxus | 0.7.12 | 10 December 2026 |

### What changed this year, and what it means here

| | What they did | What follows |
|---|---|---|
| Flutter | ffigen and jnigen are documented as the way to call C, Objective-C, Java and Kotlin; Material and Cupertino moved out of the framework into packages ([what's new](https://docs.flutter.dev/release/whats-new), read) | "No second language" is no longer ours alone. Our version is stronger (no generator, no plugin package), so show it with code, not as a slogan |
| Compose Multiplatform | An experimental MCP server in Hot Reload ([1.12](https://kotlinlang.org/docs/multiplatform/whats-new-compose-112.html), read); saving and filling in passwords on iOS, partly working ([1.13](https://kotlinlang.org/docs/multiplatform/whats-new-compose-113.html), read). Hot Reload needs a desktop target ([docs](https://kotlinlang.org/docs/multiplatform/compose-hot-reload.html), read) | An agent driving the app is now expected. Ours works without a window, which theirs does not say. Filling in passwords is a real gap: WP-14 |
| React Native | A release about every two months; the newest makes Swift Package Manager the default and adds support for the folding iPhone ([blog](https://reactnative.dev/blog), read) | Follow each new device: WP-13 |
| Expo 58 | Built for iOS 27; iPhone apps can be resized; Expo Observe records start-up times and crashes from users' phones; home screen widgets on Android; a command-line tool made for agents ([changelog](https://expo.dev/changelog/sdk-58), read) | Crash reports are part of the product now, not an extra: WP-08 |
| Slint | iOS as a technology preview since 1.12, safe areas and keyboard since 1.15 (search) | The nearest in kind: its own drawing, native code, small. Watch its size and start-up time |
| Tauri 2, Dioxus | Phone support through a web view (search) | a different trade; not compared further |

### Gaps the roadmap does not list

`ui/ROADMAP.md` compares widgets and phone services, and is good at that. It has nothing on:
packaging of assets, submission to the stores, privacy manifests, back on Android 16, resizing on
iOS 27, 120 Hz, crash reports, CI, filling in passwords, API stability, upgrades, or macOS
distribution. Those are the difference between a toolkit that draws and one that ships.

**Corrections needed there (WP-05):**

- "What every one of them gives ... and suraes does not have yet" lists animations, gestures,
  themes and more that its own tables mark as done.
- "2.8 MB APK and 1.3 MB macOS binary": now 6.2 MB and 4.1 MB.
- Compose "adds about 23 MB": JetBrains says about 9 MB. Neither was measured by us.
- Compose Hot Reload "on iOS only on the simulator": its documentation describes a desktop target.
- Compose 1.11 and React Native 0.86 are named as current: 1.13 and 0.89 are.
- Its definition of done asks for the simulator and the emulator. W6 and W7 have had neither.

## Testing on phones without owning them

Firebase Test Lab's free plan has 5 runs a day on physical devices; beyond that, 5 dollars per
device hour ([pricing](https://firebase.google.com/docs/test-lab/usage-quotas-pricing), read). AWS
Device Farm gives 1,000 minutes once, then 0.17 dollars a minute
([pricing](https://aws.amazon.com/device-farm/pricing), search). Good for "does it start on this
model"; a person's hand is still needed for touch and scrolling.

## Not looked into

Export rules for encryption (the app contains its own TLS), Play's data safety form in detail,
stores other than Apple's and Google's, accessibility on Linux and Windows, and prices of crash
services.
