#!/bin/sh
# Builds a signed Android App Bundle of the todo example with a throwaway key and checks what
# Google Play would read in it:
#
#     BUNDLETOOL=/path/to/bundletool.jar sh ui/tools/aab-check.sh
#
# the bundle is valid; its manifest has the id, the version, the target API and the link; the
# assets and the symbols are there; the APK made from it for a phone keeps its library
# uncompressed and aligned to 16 KB pages; and the password of the key is in no argument of a
# program that was started and in nothing that was printed.
#
# Needs a JDK, the Android SDK and NDK, and `app` built (ui/tools/app/build/app, or APP).
# Set SURAES to a compiler other than `suraes` on PATH, OUT to keep the bundle.
set -eu
cd "$(dirname "$0")/../.."
ROOT=$PWD
SURAES=${SURAES:-suraes}
export SURAES
APP=${APP:-$ROOT/ui/tools/app/build/app}
JAR=${BUNDLETOOL:?set BUNDLETOOL to the .jar of bundletool}
: "${ANDROID_HOME:?ANDROID_HOME is not set}"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fail() { echo "aab-check: $1" >&2; exit 1; }
has() { grep -q -- "$2" "$1" || { cat "$1" >&2; fail "$3"; }; }

(cd "$work" && "$SURAES" new aab_check >/dev/null)
proj=$work/aab_check
rm -f "$proj/src/greet.sur" "$proj/tests/greet_test.sur"
cp ui/examples/todo.sur "$proj/src/main.sur"
(cd "$proj" && "$SURAES" add ui --path "$ROOT/ui" >/dev/null)
mkdir -p "$proj/assets"
echo hello > "$proj/assets/hello.txt"
cat >> "$proj/suraes.toml" <<T

[app]
name = "AabCheck"
id = "dev.suraes.aabcheck"
version = "1.2.3"
build = 7
[app.links]
schemes = ["aabcheck"]
[app.android]
keystore = "upload.jks"
key-alias = "upload"
T

# java and jarsigner, writing down what they were given (apksigner starts java too)
mkdir "$work/bin"
for t in java jarsigner; do
    real=$(command -v $t) || fail "no $t: install a JDK"
    printf '#!/bin/sh\nprintf "%%s\\n" "%s $*" >> "%s"\nexec "%s" "$@"\n' "$t" "$work/args" "$real" > "$work/bin/$t"
    chmod +x "$work/bin/$t"
done
secret=Pw$(od -An -N8 -tx1 /dev/urandom | tr -d ' \n')
export SURAES_KEYSTORE_PASS="$secret"
keytool -genkeypair -keystore "$proj/upload.jks" -storepass:env SURAES_KEYSTORE_PASS \
    -keypass:env SURAES_KEYSTORE_PASS -alias upload -keyalg RSA -keysize 2048 -validity 10000 \
    -dname CN=aab-check >/dev/null 2>&1

env -u JAVA_HOME PATH="$work/bin:$PATH" "$APP" android --release --aab --project "$proj" > "$work/out" 2>&1 ||
    { cat "$work/out"; fail "the build failed"; }
aab=$proj/build/app/android/AabCheck-release.aab
[ -f "$aab" ] || fail "no bundle"
has "$work/args" "^jarsigner .*AabCheck-release.aab" "jarsigner was not seen: the check of its arguments means nothing"
has "$work/args" "apksigner" "apksigner was not seen: the check of its arguments means nothing"
! grep -q "$secret" "$work/args" || fail "the password is in an argument list"
! grep -q "$secret" "$work/out" || fail "the password was printed"
[ -z "$(find "$proj/build" -name '*.storepass' -o -name '*.keypass')" ] || fail "a password file was left"

bt() { java -jar "$JAR" "$@"; }
bt validate --bundle="$aab" > "$work/validate"
bt dump manifest --bundle="$aab" > "$work/manifest"
has "$work/manifest" 'package="dev.suraes.aabcheck"' "wrong id"
has "$work/manifest" 'versionCode="7"' "wrong versionCode"
has "$work/manifest" 'versionName="1.2.3"' "wrong versionName"
has "$work/manifest" 'targetSdkVersion="36"' "wrong target API"
has "$work/manifest" 'scheme="aabcheck"' "the link is gone"
! grep -q 'debuggable="true"' "$work/manifest" || fail "the release is debuggable"
bt dump config --bundle="$aab" > "$work/config"
has "$work/config" PAGE_ALIGNMENT_16K "the bundle does not ask for 16 KB pages"
unzip -l "$aab" > "$work/files"
has "$work/files" base/assets/hello.txt "the asset is gone"
has "$work/files" 'debugsymbols/arm64-v8a/.*\.so\.sym' "no symbols for the Play Console"
jarsigner -verify "$aab" > "$work/verify" 2>&1 || fail "the signature does not verify"
has "$work/verify" "jar verified" "the bundle is not signed"

echo '{"supportedAbis":["arm64-v8a"],"supportedLocales":["en-US"],"screenDensity":420,"sdkVersion":36}' > "$work/phone.json"
(umask 077 && printf '%s' "$secret" > "$work/pass")
bt build-apks --bundle="$aab" --output="$work/phone.apks" --device-spec="$work/phone.json" \
    --ks="$proj/upload.jks" --ks-key-alias=upload --ks-pass=file:"$work/pass" >/dev/null
unzip -q "$work/phone.apks" -d "$work/phone"
tools=$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -n 1)
"$tools/zipalign" -c -P 16 -v 4 "$work/phone/splits/base-arm64_v8a.apk" > "$work/align" || { cat "$work/align"; fail "not aligned to 16 KB"; }
has "$work/align" 'lib/arm64-v8a/.*(OK)$' "the library is compressed or missing"
[ -z "${OUT:-}" ] || cp "$aab" "$OUT/"
echo "ok: the bundle is valid, 16 KB aligned, target 36; the password was in no argument and no output"
echo "    download for an arm64 phone: $(bt get-size total --apks="$work/phone.apks" | tail -n 1 | cut -d, -f1) bytes"
