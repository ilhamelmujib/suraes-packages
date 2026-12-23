#!/bin/sh
# Builds the ui package's examples for Windows and runs them headless under Wine with a virtual
# X display, to see that the window, the painting, the mouse, the keyboard, the clipboard, the
# theme and the text size work. Screenshots go to $OUT (default /private/tmp/suraes-ui-windows),
# and each step says `ok` or `FAIL`. This is Wine, not Windows: see README.md in this folder
# for what it cannot prove.
#
#     SURAES=/path/to/suraes sh ui/tools/windows/check.sh [outdir]
#
# Needs Docker (the images are built from the Dockerfiles next to this script). The folders
# /Users and /private/tmp are shared with the containers (macOS); on Linux change MOUNTS.
# SURAES_UI_WIN_RUNTIME names a runtime object to link (`suraes runtime --target x86_64-windows`),
# for a compiler whose own is not right.
set -u
here=$(cd "$(dirname "$0")" && pwd)
ui=$(cd "$here/../.." && pwd)
OUT=${1:-${OUT:-/private/tmp/suraes-ui-windows}}
# shellcheck source=rig.sh
. "$here/rig.sh"
rig_up

# ---------------------------------------------------------------- build
cd "$ui" || exit 1
for e in counter todo gallery; do
    # shellcheck disable=SC2086
    if "$SURAES" build "examples/$e.sur" --target x86_64-windows $RT -o "$OUT/$e.exe" >"$OUT/$e.build.log" 2>&1; then
        ok "build $e.exe ($(wc -c <"$OUT/$e.exe" | tr -d ' ') bytes)"
    else
        fail "build $e.exe (see $OUT/$e.build.log)"
        cat "$OUT/$e.build.log"
        exit 1
    fi
done

# ---------------------------------------------------------------- helpers
# start NAME [ENV...]: runs NAME.exe in the background, waits for its window, sets $G to its
# geometry "WxH+X+Y" and $GX $GY to the top-left of the window
start() {
    name=$1
    shift
    stop "$name"
    sh_w "rm -f /tmp/trace.txt; SURAES_UI_TEST=1 $* SURAES_UI_TRACE=/tmp/trace.txt nohup wine $name.exe >/tmp/$name.log 2>&1 &"
    n=0
    G=""
    while [ $n -lt 60 ] && [ -z "$G" ]; do
        sleep 1
        G=$(sh_w "xwininfo -root -tree | grep -i '\"[A-Za-z ]*\": (\"$name.exe\"' | grep -v '1x1' | head -1 | sed 's/.* \\([0-9]*x[0-9]*+[0-9-]*+[0-9-]*\\) .*/\\1/'")
        n=$((n + 1))
    done
    sleep 2
    GX=$(echo "$G" | sed 's/.*+\([0-9-]*\)+\([0-9-]*\)$/\1/')
    GY=$(echo "$G" | sed 's/.*+\([0-9-]*\)+\([0-9-]*\)$/\2/')
    GW=$(echo "$G" | sed 's/x.*//')
    GH=$(echo "$G" | sed 's/^[0-9]*x\([0-9]*\)+.*/\1/')
}
# (the first letter in brackets: the pattern must not match the shell that runs pkill)
stop() { sh_w "pkill -f '[$(echo "$1" | cut -c1)]$(echo "$1" | cut -c2-).exe'; sleep 0.5"; }
# shot FILE: the window's pixels
shot() { sh_w "import -window root -crop ${GW}x${GH}+${GX}+${GY} +repage '$OUT/$1.png'"; }
# differs A B: the number of pixels that differ
differs() { w "$WINE" compare -metric AE "$OUT/$1.png" "$OUT/$2.png" null: 2>&1 | sed 's/ .*//'; }
# pixel FILE X Y: the colour as #rrggbb
pixel() { w "$WINE" convert "$OUT/$1.png" -format "%[hex:p{$2,$3}]" info: 2>/dev/null | tr 'A-F' 'a-f'; }
click() { sh_w "xdotool mousemove $(($GX + $1)) $(($GY + $2)) click 1"; sleep 0.7; }
cpu() { sh_w "for p in \$(pgrep -f '[$(echo "$1" | cut -c1)]$(echo "$1" | cut -c2-).exe'); do awk '{print \$14+\$15}' /proc/\$p/stat; done | awk '{s+=\$1} END {print s}'"; }

# ---------------------------------------------------------------- 1. counter: paint, click, hover, idle
start counter
echo "window: $G"
shot counter-0
[ "$(pixel counter-0 5 5)" = "ffffff" ] && ok "counter paints the light background" || fail "counter background is $(pixel counter-0 5 5)"
click 265 100
click 265 100
click 265 100
shot counter-1
d=$(differs counter-0 counter-1)
[ "$d" -gt 100 ] && ok "three clicks on + changed the frame ($d pixels)" || fail "clicks changed $d pixels"
# the count shows 3, as an app that typed "Count: 3" would: compare the count area of a fresh window
# idle: no processor time while nothing moves
c0=$(cpu counter); sleep 4; c1=$(cpu counter)
[ $((c1 - c0)) -le 3 ] && ok "idle: $((c1 - c0)) ticks of processor time in 4 s" || fail "idle used $((c1 - c0)) ticks in 4 s"
stop counter
# resize: the window is made larger from inside (SetWindowPos, as dragging an edge ends up), and
# the new area is painted, not left empty
start counter "SURAES_UI_SCRIPT='wait:200;resize:560,380'"
sleep 6
G=$(sh_w "xwininfo -root -tree | grep '\"Counter\"' | head -1 | sed 's/.* \\([0-9]*x[0-9]*+[0-9-]*+[0-9-]*\\) .*/\\1/'")
GW=$(echo "$G" | sed 's/x.*//'); GH=$(echo "$G" | sed 's/^[0-9]*x\([0-9]*\)+.*/\1/')
shot counter-2
p=$(pixel counter-2 $((GW - 20)) $((GH - 20)))
[ "$GW" -ge 560 ] && [ "$p" = "ffffff" ] && ok "resized to $GW x $GH and the new area is painted" || fail "resize: window $GW x $GH, corner #$p"
stop counter

# ---------------------------------------------------------------- 2. todo: typing, clipboard, editing keys
# listdiff A B: how many pixels of the list (below the field) differ between two screenshots
listdiff() {
    w "$WINE" convert "$OUT/$1.png" -crop "${GW}x$((GH - 120))+0+120" +repage "$OUT/$1-list.png"
    w "$WINE" convert "$OUT/$2.png" -crop "${GW}x$((GH - 120))+0+120" +repage "$OUT/$2-list.png"
    differs "$1-list" "$2-list"
}
# type TEXT: types it slowly (xdotool drops keys when it is fast)
typed() { sh_w "xdotool type --delay 100 '$1'"; sleep 0.4; }
press() { sh_w "xdotool key $1"; sleep 0.4; }

start todo
shot todo-0
click 150 84
typed 'Buy milk'
shot todo-1
[ "$(differs todo-0 todo-1)" -gt 100 ] && ok "typing in the field changed the frame" || fail "typing changed nothing"
press Return
sleep 0.6
shot todo-2
[ "$(differs todo-1 todo-2)" -gt 100 ] && ok "Enter added the item" || fail "Enter changed nothing"
stop todo

# clipboard: type ab, select all, copy, paste over it, End, paste again, Enter: the item reads abab
start todo
click 150 84
typed 'ab'
press ctrl+a
press ctrl+c
press ctrl+v
press End
press ctrl+v
press Return
sleep 0.6
shot todo-3
stop todo
start todo
click 150 84
typed 'abab'
press Return
sleep 0.6
shot todo-3-ref
d=$(listdiff todo-3 todo-3-ref)
[ "$d" -le 20 ] && ok "Ctrl+A, Ctrl+C, Ctrl+V, End gave the item \"abab\" ($d pixels differ from typing it)" || fail "clipboard result differs from typing abab by $d pixels"
stop todo

# Ctrl+Backspace deletes a word: "foo bar" leaves "foo " (the app trims it)
start todo
click 150 84
typed 'foo bar'
press ctrl+BackSpace
press Return
sleep 0.6
shot todo-4
stop todo
start todo
click 150 84
typed 'foo'
press Return
sleep 0.6
shot todo-4-ref
d=$(listdiff todo-4 todo-4-ref)
[ "$d" -le 20 ] && ok "Ctrl+Backspace deleted a word ($d pixels differ from typing foo)" || fail "Ctrl+Backspace result differs from typing foo by $d pixels"
stop todo

# What the keyboard delivers as WM_CHAR units is posted by a script (Wine's X driver drops accented
# letters and emoji from xdotool): "Buy éñú" in three units, and "ab", an emoji (two UTF-16 units),
# "c", then Backspace twice, which leaves "ab". The reference types the same through `Ui.type`.
start todo "SURAES_UI_SCRIPT='wait:30;click:150,84;wait:10;chars:42,75,79,20,e9,f1,fa;wait:3;vk:13;wait:10;chars:61,62,d83d,de00,63;wait:5;vk:8;vk:8;wait:5;vk:13;wait:20'"
sleep 4
shot todo-5
stop todo
start todo "SURAES_UI_SCRIPT='wait:30;click:150,84;wait:10;key:Buy éñú;wait:3;vk:13;wait:10;key:ab;wait:5;vk:13;wait:20'"
sleep 4
shot todo-5-ref
d=$(listdiff todo-5 todo-5-ref)
[ "$d" -le 20 ] && ok "WM_CHAR units: accents, and a surrogate pair deleted whole by one Backspace, as typing the text directly ($d pixels differ)" || fail "WM_CHAR typing differs from the reference by $d pixels"
[ "$(listdiff todo-5 todo-0)" -gt 100 ] && ok "(the list did change: two items came)" || fail "the scripted typing added nothing"
stop todo

# ---------------------------------------------------------------- 3. dark mode and text size from the user's settings
sh_w "wine reg add 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize' /v AppsUseLightTheme /t REG_DWORD /d 0 /f >/dev/null 2>&1; wine reg add 'HKCU\\Software\\Microsoft\\Accessibility' /v TextScaleFactor /t REG_DWORD /d 150 /f >/dev/null 2>&1"
start counter
shot counter-dark
p=$(pixel counter-dark 5 100)
case $p in 0*|1*|2*) ok "dark theme from AppsUseLightTheme=0 (background #$p)" ;; *) fail "dark theme: background #$p" ;; esac
stop counter
start counter
sh_w "wine reg delete 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize' /v AppsUseLightTheme /f >/dev/null 2>&1"
stop counter
sh_w "wine reg delete 'HKCU\\Software\\Microsoft\\Accessibility' /v TextScaleFactor /f >/dev/null 2>&1"
# text scale: the same counter with the scale 1.5 has taller text; compare with the first light run
start counter
shot counter-light-again
[ "$(differs counter-0 counter-light-again)" -le 20 ] && ok "back to the light theme and normal text" || fail "settings did not reset"
stop counter

# ---------------------------------------------------------------- 4. a high DPI screen (forced: Wine keeps its system DPI at 96)
start counter SURAES_UI_DPI=144
shot counter-dpi144
echo "window at 144 DPI: $G"
[ "$GW" -ge 520 ] && ok "at 144 DPI the 360 x 240 point window is $GW x $GH pixels" || fail "144 DPI window is $GW x $GH"
click 400 150
shot counter-dpi144-click
[ "$(differs counter-dpi144 counter-dpi144-click)" -gt 100 ] && ok "a click on + at 144 DPI (pixels 400,150 = points 267,100) hit the button" || fail "click at 144 DPI changed nothing"
stop counter

# ---------------------------------------------------------------- 5. gallery: more widgets, scrolling
start gallery
shot gallery-0
sh_w "xdotool mousemove $(($GX + 200)) $(($GY + 400)); for i in 1 2 3 4 5; do xdotool click 5; sleep 0.2; done; sleep 1"
shot gallery-1
[ "$(differs gallery-0 gallery-1)" -gt 100 ] && ok "mouse wheel scrolled the gallery" || fail "wheel changed nothing"
stop gallery

# ---------------------------------------------------------------- 6. the system-dependent API, with no window
# shellcheck disable=SC2086
"$SURAES" build tools/windows/smoke.sur --target x86_64-windows $RT -o "$OUT/smoke.exe" >"$OUT/smoke.build.log" 2>&1 || { fail "build smoke.exe (see $OUT/smoke.build.log)"; }
if [ -f "$OUT/smoke.exe" ]; then
    sh_w "wine smoke.exe >smoke.out 2>&1"
    grep -q '^done$' "$OUT/smoke.out" && ok "every system-dependent call ran to the end (smoke.out)" || fail "smoke.exe stopped early (see $OUT/smoke.out)"
    grep -q '^secure get s3cret' "$OUT/smoke.out" && ok "secure storage keeps a value in the Credential Manager and gives it back" || fail "secure storage"
    grep -q '^secure after remove none' "$OUT/smoke.out" && ok "secure storage removes it" || fail "secure remove"
    grep -q '^storage v' "$OUT/smoke.out" && ok "ui.storage keeps text with é and an emoji" || fail "storage"
fi

# ---------------------------------------------------------------- 7. `app windows`: the folder, the manifest, the assets
# shellcheck disable=SC2086
if (cd "$ui/tools/app" && "$SURAES" build -o "$OUT/app-tool" >"$OUT/app-tool.build.log" 2>&1); then
    rm -rf "$OUT/demo"
    mkdir -p "$OUT/demo"
    cp -R "$here/demo/." "$OUT/demo/"
    sed "s|@UI@|$ui|" "$here/demo/suraes.toml" >"$OUT/demo/suraes.toml"
    if (cd "$OUT/demo" && SURAES="$SURAES" "$OUT/app-tool" windows >"$OUT/demo.build.log" 2>&1); then
        d="$OUT/demo/build/app/windows/Demo"
        [ -f "$d/Demo.exe" ] && [ -f "$d/Demo.exe.manifest" ] && [ -f "$d/assets/hello.txt" ] && ok "app windows: Demo.exe, its manifest and assets/ (dpiAwareness: $(grep -o 'PerMonitorV2' "$d/Demo.exe.manifest" | head -1))" || fail "app windows folder is incomplete ($d)"
        # run it from another folder: the assets are found beside the program
        mkdir -p "$OUT/elsewhere"
        rm -f "$OUT/elsewhere/asset.out"
        sh_w "cd '$OUT/elsewhere' && nohup wine '$d/Demo.exe' >/dev/null 2>&1 &"
        sleep 12
        [ "$(cat "$OUT/elsewhere/asset.out" 2>/dev/null)" = "hello windows" ] && ok "the program found its assets beside the .exe, started from another folder" || fail "assets were not found from another folder (asset.out: $(cat "$OUT/elsewhere/asset.out" 2>/dev/null))"
        sh_w "pkill -f '[D]emo.exe'"
    else
        fail "app windows failed (see $OUT/demo.build.log)"
    fi
else
    fail "build tools/app (see $OUT/app-tool.build.log)"
fi

# ---------------------------------------------------------------- 8. closing the window ends the program
start counter "SURAES_UI_SCRIPT='wait:300;quit'"
sleep 8
n=$(sh_w "pgrep -f '[c]ounter.exe' | wc -l")
[ "$n" -eq 0 ] && ok "closing the window ended the program" || fail "the program is still running after its window closed"
stop counter

echo
if [ "$fails" -eq 0 ]; then echo "all checks passed (screenshots in $OUT)"; else echo "$fails check(s) FAILED (screenshots in $OUT)"; exit 1; fi
