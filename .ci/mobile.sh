#!/bin/sh
# Checks `ui` on the machine it runs on: what .github/workflows/mobile.yml runs, done locally so
# it can be run before a commit.
#
#     sh .ci/mobile.sh            all of it
#     sh .ci/mobile.sh tests      format, API list, the package's tests, the packager's tests
#     sh .ci/mobile.sh ios        an iOS simulator build (macOS)
#     sh .ci/mobile.sh android    an Android build; with BUNDLETOOL set, an app bundle too
#
# Without an argument, a Mac without the Android SDK skips Android and says so, and Linux skips
# iOS. Nothing is signed with a real identity and no device or simulator is started: the builds
# stop at the signed app or APK. `OUT` says where they are copied (default .ci/out).
# Set SURAES to a compiler other than `suraes` on PATH.
set -eu
cd "$(dirname "$0")/.."
ROOT=$PWD
SURAES=${SURAES:-suraes}
export SURAES
OUT=${OUT:-$ROOT/.ci/out}
export OUT
mkdir -p "$OUT"
APP="$ROOT/ui/tools/app/build/app"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

tests() {
    echo "== format"
    (cd ui && "$SURAES" fmt --check)
    (cd ui/tools/app && "$SURAES" fmt --check)
    echo "== api"
    sh ui/tools/api.sh --check
    echo "== ui tests"
    (cd ui && sh "$ROOT/.ci/test-parts.sh")
    echo "== packager tests"
    (cd ui/tools/app && "$SURAES" test)
}

# The packager, and a project as a user would make it: a new project that adds `ui` from this
# checkout, with the todo example as its app.
project() {
    PROJ="$WORK/mobile_check"
    [ ! -d "$PROJ" ] || return 0
    echo "== packager"
    (cd ui/tools/app && mkdir -p build && "$SURAES" build src/main.sur -o build/app)
    (cd "$WORK" && "$SURAES" new mobile_check >/dev/null)
    rm -f "$PROJ/src/greet.sur" "$PROJ/tests/greet_test.sur"
    cp ui/examples/todo.sur "$PROJ/src/main.sur"
    (cd "$PROJ" && "$SURAES" add ui --path "$ROOT/ui" >/dev/null)
    printf '\n[app]\nname = "MobileCheck"\nid = "dev.suraes.mobilecheck"\n' >> "$PROJ/suraes.toml"
}

ios() {
    project
    echo "== ios simulator build"
    "$APP" ios --sim --release --project "$PROJ"
    # the line to an app in development (ui/src/appline.sur) must not be in a release
    if grep -aRq SURAES_APP_SECRET "$PROJ/build/app/ios-sim/MobileCheck.app"; then
        echo "the release holds the line of a dev host" >&2
        exit 1
    fi
    rm -rf "$OUT/MobileCheck.app"
    cp -R "$PROJ/build/app/ios-sim/MobileCheck.app" "$OUT/MobileCheck.app"
    plutil -lint "$OUT/MobileCheck.app/Info.plist"
    echo "artifact: $OUT/MobileCheck.app"
}

android() {
    : "${ANDROID_HOME:?ANDROID_HOME is not set: an Android build needs the SDK}"
    project
    echo "== android build"
    "$APP" android --project "$PROJ"
    cp "$PROJ/build/app/android/MobileCheck-debug.apk" "$OUT/MobileCheck.apk"
    echo "artifact: $OUT/MobileCheck.apk"
    if [ -n "${BUNDLETOOL:-}" ]; then
        echo "== android app bundle"
        sh ui/tools/aab-check.sh
    else
        echo "skip  the app bundle: BUNDLETOOL is not set"
    fi
}

"$SURAES" version
case "${1:-all}" in
tests) tests ;;
ios) ios ;;
android) android ;;
all)
    tests
    if [ "$(uname -s)" = Darwin ]; then ios; else echo "skip  ios: it needs a Mac"; fi
    if [ "$(uname -s)" = Darwin ] && [ -z "${ANDROID_HOME:-}" ]; then
        echo "skip  android: ANDROID_HOME is not set"
    else
        android
    fi
    ;;
*)
    echo "usage: sh .ci/mobile.sh [tests|ios|android]" >&2
    exit 2
    ;;
esac
