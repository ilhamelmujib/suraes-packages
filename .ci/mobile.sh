#!/bin/sh
# Checks `ui` on the machine it runs on: what the mobile job of
# .github/workflows/ci.yml runs, done locally so it can be run before a commit.
#
#     sh .ci/mobile.sh
#
# macOS: format, the package's tests, the packager's tests, an iOS simulator build.
# Linux: the same tests, and an Android build when ANDROID_HOME has build-tools and a platform.
# Nothing is signed with a real identity and no device or simulator is started: the builds stop
# at the signed app or APK. `OUT` says where the artifacts are copied (default .ci/out).
# Set SURAES to a compiler other than `suraes` on PATH.
set -eu
cd "$(dirname "$0")/.."
ROOT=$PWD
SURAES=${SURAES:-suraes}
OUT=${OUT:-$ROOT/.ci/out}
mkdir -p "$OUT"

echo "== suraes"
"$SURAES" version

echo "== format"
(cd ui && "$SURAES" fmt --check)
(cd ui/tools/app && "$SURAES" fmt --check)

echo "== api"
sh ui/tools/api.sh --check

echo "== ui tests"
(cd ui && "$SURAES" test)

echo "== packager tests"
(cd ui/tools/app && "$SURAES" test && "$SURAES" build)
APP="$ROOT/ui/tools/app/build/app"

# A project as a user would make it: a new project that adds `ui` from this checkout, with
# the todo example as its app.
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
(cd "$WORK" && "$SURAES" new mobile_check >/dev/null)
rm -f "$WORK/mobile_check/src/greet.sur" "$WORK/mobile_check/tests/greet_test.sur"
cp ui/examples/todo.sur "$WORK/mobile_check/src/main.sur"
PROJ="$WORK/mobile_check"
(cd "$PROJ" && "$SURAES" add ui --path "$ROOT/ui" >/dev/null)
printf '\n[app]\nname = "MobileCheck"\nid = "dev.suraes.mobilecheck"\n' >> "$PROJ/suraes.toml"

case "$(uname -s)" in
Darwin)
    echo "== ios simulator build"
    "$APP" ios --sim --release --project "$PROJ"
    cp -R "$PROJ/build/app/ios-sim/MobileCheck.app" "$OUT/MobileCheck.app"
    plutil -lint "$OUT/MobileCheck.app/Info.plist"
    echo "artifact: $OUT/MobileCheck.app"
    ;;
Linux)
    : "${ANDROID_HOME:?ANDROID_HOME is not set: an Android build needs the SDK}"
    if [ -z "$(ls -d "$ANDROID_HOME"/build-tools/* 2>/dev/null)" ]; then
        echo "ANDROID_HOME=$ANDROID_HOME has no build-tools: install them with sdkmanager"
        exit 1
    fi
    echo "== android build"
    "$APP" android --project "$PROJ"
    cp "$PROJ/build/app/android/MobileCheck.apk" "$OUT/MobileCheck.apk" 2>/dev/null ||
        cp "$PROJ"/build/app/android/*.apk "$OUT/MobileCheck.apk"
    ls -l "$OUT/MobileCheck.apk"
    echo "artifact: $OUT/MobileCheck.apk"
    ;;
*)
    echo "unknown system $(uname -s)"
    exit 1
    ;;
esac
