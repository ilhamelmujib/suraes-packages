# Sourced by check.sh and wintest.sh: the two containers (MinGW-w64 to link, Wine with a virtual
# display to run) and the helpers that talk to them. Containers that are already running under
# the names given (SURAES_UI_WIN_MINGW, SURAES_UI_WIN_WINE) are used and left running; the ones
# this starts are removed when the script ends.
here=${here:-$(cd "$(dirname "$0")" && pwd)}
ui=${ui:-$(cd "$here/../.." && pwd)}
SURAES=${SURAES:-suraes}
OUT=${OUT:-/private/tmp/suraes-ui-windows}
MINGW=${SURAES_UI_WIN_MINGW:-suraes-ui-win-mingw}
WINE=${SURAES_UI_WIN_WINE:-suraes-ui-win-wine}
MOUNTS=${MOUNTS:-"-v /Users:/Users -v /private/tmp:/private/tmp"}
RT=""
[ -n "${SURAES_UI_WIN_RUNTIME:-}" ] && RT="--runtime $SURAES_UI_WIN_RUNTIME"
mkdir -p "$OUT" "$OUT/tmp"
export TMPDIR="$OUT/tmp" PATH="$here/bin:$PATH" SURAES_UI_WIN_MINGW="$MINGW" SURAES_UI_WIN_WINE="$WINE"
fails=0
ok() { echo "ok    $1"; }
fail() { echo "FAIL  $1"; fails=$((fails + 1)); }
w() { docker exec -w "$OUT" -e DISPLAY=:99 -e LANG=C.UTF-8 "$@"; }
sh_w() { docker exec -w "$OUT" -e DISPLAY=:99 -e LANG=C.UTF-8 "$WINE" sh -c "$1"; }
started=""
running() { [ "$(docker inspect -f '{{.State.Running}}' "$1" 2>/dev/null)" = "true" ]; }

# removes the containers this script started (not ones that were already running)
rig_down() {
    # shellcheck disable=SC2086
    [ -z "$started" ] || docker rm -f $started >/dev/null 2>&1
}

rig_up() {
    docker image inspect suraes-ui-win-mingw >/dev/null 2>&1 || docker build -t suraes-ui-win-mingw -f "$here/Dockerfile.mingw" "$here" || exit 1
    docker image inspect suraes-ui-win-wine >/dev/null 2>&1 || docker build --platform linux/amd64 -t suraes-ui-win-wine -f "$here/Dockerfile.wine" "$here" || exit 1
    if ! running "$MINGW"; then
        docker rm -f "$MINGW" >/dev/null 2>&1
        # shellcheck disable=SC2086
        docker run -d --name "$MINGW" $MOUNTS suraes-ui-win-mingw sleep infinity >/dev/null || exit 1
        started="$started $MINGW"
    fi
    if ! running "$WINE"; then
        docker rm -f "$WINE" >/dev/null 2>&1
        # shellcheck disable=SC2086
        docker run -d --name "$WINE" --platform linux/amd64 $MOUNTS suraes-ui-win-wine sh -c 'Xvfb :99 -screen 0 1280x800x24 >/dev/null 2>&1 & exec wineserver -p -f' >/dev/null || exit 1
        started="$started $WINE"
    fi
    trap rig_down EXIT
    sleep 3
    # The settings the checks change start from Windows' defaults.
    sh_w "wine reg delete 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize' /v AppsUseLightTheme /f >/dev/null 2>&1; wine reg delete 'HKCU\\Software\\Microsoft\\Accessibility' /v TextScaleFactor /f >/dev/null 2>&1; wine reg delete 'HKCU\\Control Panel\\Desktop' /v LogPixels /f >/dev/null 2>&1; true"
    # The stand-ins for the fonts a Windows has: Segoe UI (Roboto, which ui ships) and Segoe UI
    # Symbol (DejaVu Sans, which has the ticks and crosses).
    sh_w "mkdir -p /wp/drive_c/windows/Fonts && cp '$ui/fonts/Roboto-Regular.ttf' /wp/drive_c/windows/Fonts/segoeui.ttf && cp '$ui/fonts/Roboto-Bold.ttf' /wp/drive_c/windows/Fonts/segoeuib.ttf && cp /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf /wp/drive_c/windows/Fonts/seguisym.ttf"
}
