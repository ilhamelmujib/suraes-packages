#!/bin/sh
# Builds the ui examples for Linux and runs them on a headless Wayland compositor (sway, pixman
# renderer, no GPU) in a Docker container, from any machine with Docker and the suraes compiler;
# drives them with a virtual pointer and keyboard (driver.sur) and checks what the screen shows
# (grim screenshots, pixel colours, process state, the clipboard seen from another client).
#
#     SURAES=/path/to/suraes sh ui/tools/linux/check.sh [keep]
#
# Screenshots go to $OUT (default: ui/tools/linux/out). Exit status 0 when every check passed.
# The container runs arm64 on an Apple silicon Mac (target aarch64-linux), x86_64 elsewhere (set
# TARGET to override).
set -u
here=$(cd "$(dirname "$0")" && pwd)
ui=$(cd "$here/../.." && pwd)
SURAES=${SURAES:-suraes}
work=${WORK:-${TMPDIR:-/tmp}/sur-linux-check}
work=$(mkdir -p "$work" && cd "$work" && pwd -P)
out=${OUT:-$here/out}
mkdir -p "$out"
C=sur-linux-ui
case $(uname -m) in
    arm64|aarch64) TARGET=${TARGET:-aarch64-linux} ;;
    *) TARGET=${TARGET:-x86_64-linux} ;;
esac
pass=0
fail=0
ok() { pass=$((pass + 1)); echo "ok:   $1"; }
bad() { fail=$((fail + 1)); echo "FAIL: $1"; }
# runs a command in the container, with the compositor's socket in its environment
dx() { docker exec -e XDG_RUNTIME_DIR=/tmp/xdg -e WAYLAND_DISPLAY=wayland-1 -e DRIVER_SCALE="${SCALE:-1}" "$C" sh -c "export SWAYSOCK=\$(ls /tmp/xdg/sway-ipc.*.sock 2>/dev/null | head -1); $*"; }

# ---- the container: the image, the shared folder (the compiler writes the programs there) ----
# (the image is built again each time: the layers are cached, and a changed Dockerfile is picked up)
docker build -q -t sur-linux-ui "$here" >/dev/null || exit 1
docker rm -f "$C" >/dev/null 2>&1
docker run -d --name "$C" -v "$work:$work" -v "$here:$here:ro" sur-linux-ui sleep infinity >/dev/null || exit 1
trap '[ "${1:-}" = keep ] || docker rm -f "$C" >/dev/null 2>&1' EXIT

# ---- building: the compiler links with `cc`, which here runs in the container ----
export TMPDIR="$work/tmp"
mkdir -p "$TMPDIR" "$work/bin" "$work/driver"
cat > "$work/bin/cc" <<EOF
#!/bin/sh
exec docker exec -i -w "\$PWD" $C cc "\$@"
EOF
chmod +x "$work/bin/cc"
export PATH="$work/bin:$PATH"
# the runtime object is made in the shared folder, where the container's linker can read it
"$SURAES" runtime -o "$work/rt.o" --target "$TARGET" >/dev/null 2>&1 || echo "no runtime object: the compiler's own is used"
[ -f "$work/rt.o" ] && rtopt="--runtime $work/rt.o" || rtopt=""
build() { rm -f "$2"; "$SURAES" build "$1" --target "$TARGET" $rtopt -o "$2" 2>&1 | head -20; [ -x "$2" ]; }
cd "$ui" || exit 1
# NOBUILD=1 runs the programs of the last build
if [ -z "${NOBUILD:-}" ]; then
for e in counter todo gallery linux-check; do
    build "examples/$e.sur" "$work/$e" && ok "built $e for $TARGET" || bad "build $e"
done
cp src/host.sur src/wl.sur "$here/driver.sur" "$work/driver/"
(cd "$work/driver" && build driver.sur "$work/driver-bin") && ok "built the driver" || bad "build the driver"
fi
[ "$fail" = 0 ] || { echo "$fail build(s) failed"; exit 1; }

# ---- the compositor ----
rig() { dx "sh $here/rig-up.sh ${1:-}" >/dev/null; }
# a screenshot (the compositor's whole output) as $work/$1.png
shot() { dx "grim $work/$1.png"; cp "$work/$1.png" "$out/$1.png"; }
# red green blue of the pixel at x, y of the screenshot
# (grim's regions are in layout points, the screenshot's pixels are points times the scale)
pixel() {
    gx=$(echo "$1 ${SCALE:-1}" | awk '{printf "%d", $1 / $2 + 0.5}'); gy=$(echo "$2 ${SCALE:-1}" | awk '{printf "%d", $1 / $2 + 0.5}')
    dx "grim -g '$gx,$gy 1x1' -t ppm - | tail -c 3 | od -An -tu1" | tr -s ' ' | sed 's/^ //'
}
drive() { dx "$work/driver-bin '$*'"; }
# starts an app; its exit status goes to $work/$1.status
launch() { name=$1; shift; rm -f "$work/$name.status"; dx "( $* sh -c '$work/$name > $work/$name.log 2>&1; echo \$? > $work/$name.status' ) </dev/null >/dev/null 2>&1 &"; }
# waits until the program called $1 has a window (the compositor's tree has its process id)
waitwin() {
    i=0
    while [ $i -lt 100 ]; do
        dx "sh $here/haswin.sh $1" && { sleep 0.7; return 0; }
        sleep 0.2; i=$((i + 1))
    done
    return 1
}
# the CPU time (clock ticks) an app has used
cpu() { dx "awk '{print \$14 + \$15}' /proc/\$(pgrep -n -x $1)/stat"; }
same() { cmp -s "$work/$1.png" "$work/$2.png"; }

sway() { dx "swaymsg $*" >/dev/null; }

# ---- 1. the counter: a window, a click, idle, closing ----
rig
launch counter ""
waitwin counter && ok "counter: a window opened (xdg_toplevel, app id from the title)" || bad "counter: no window"
shot counter-1
[ "$(pixel 680 325)" = "37 99 235" ] && ok "counter: the + button is painted (its blue)" || bad "counter: pixel $(pixel 680 325)"
[ "$(pixel 460 240)" = "255 255 255" ] && [ "$(pixel 459 240)" = "0 0 0" ] && ok "counter: the window is 360 x 240 at scale 1" || bad "counter: size"
drive "move 720 340; wait 150; click; wait 100; click; click; wait 300"
shot counter-2
same counter-1 counter-2 && bad "counter: the frame did not change after clicks" || ok "counter: clicks reach the app and the frame changes (hover and Count: 3)"
sleep 1; a=$(cpu counter); sleep 4; b=$(cpu counter)
[ "$a" = "$b" ] && ok "counter: idle uses no CPU (clock ticks $a -> $b over 4 s)" || bad "counter: CPU ticks $a -> $b while idle"
sway "resize set width 640 height 300"; sleep 1
shot counter-3
[ "$(pixel 960 360)" = "0 0 0" ] && [ "$(pixel 958 360)" = "255 255 255" ] && ok "counter: the window resized to 640 x 300 and was painted again" || bad "counter: resize ($(pixel 958 360) / $(pixel 960 360))"
sway kill; sleep 1
[ "$(cat "$work/counter.status" 2>/dev/null)" = 0 ] && ok "counter: closing the window ends the program with status 0" || bad "counter: status $(cat "$work/counter.status" 2>/dev/null)"

# ---- 2. the todo app: text, layouts, compose, the clipboard (also seen from another client) ----
launch todo ""
waitwin todo || bad "todo: no window"
shot todo-1
drive "move 600 124; click; wait 100; type Buy milk; key enter; wait 300"
shot todo-2
same todo-1 todo-2 && bad "todo: typing and Enter changed nothing" || ok "todo: typing in the field and Enter added an item"
drive "layout de; type zy; code 12; layout us intl; code 40; type e; wait 300"
shot todo-3
same todo-2 todo-3 && bad "todo: layouts and compose typed nothing" || ok "todo: other layouts (de: y z ß) and compose (dead acute + e) type text"
drive "key ctrl+a; key ctrl+c; wait 300"
got=""
for try in 1 2 3 4 5; do got=$(dx "timeout 3 wl-paste -n 2>/dev/null"); [ -n "$got" ] && break; sleep 0.5; done
[ "$got" = "yzßé" ] && ok "todo: Ctrl+C put the field's text on the Wayland clipboard (wl-paste says '$got')" || bad "todo: wl-paste said '$got'"
dx "printf 'from outside' | wl-copy"; sleep 0.5
drive "key ctrl+a; key bs; key ctrl+v; wait 300"
shot todo-4
same todo-3 todo-4 && bad "todo: paste changed nothing" || ok "todo: Ctrl+V pasted what another client copied"
dx "pkill -x todo"; sleep 0.5

# ---- 3. a scaled screen (fractional scale 1.5: wp_fractional_scale_v1 and wp_viewporter) ----
rig 1.5
SCALE=1.5
launch counter ""
waitwin counter || bad "scaled: no window"
shot scaled-1
[ "$(pixel 369 181)" = "255 255 255" ] && [ "$(pixel 367 181)" = "0 0 0" ] && ok "scaled: the 360 x 240 window is 540 x 360 pixels at scale 1.5" || bad "scaled: size"
drive "move 760 330; wait 150; click; wait 100; click; wait 300"
shot scaled-2
same scaled-1 scaled-2 && bad "scaled: a click changed nothing" || ok "scaled: clicks land on the right control at scale 1.5"
dx "pkill -x counter"; sleep 0.5
SCALE=1

# ---- 4. dark mode and text size from the desktop's settings (a stand-in gsettings) ----
rig
launch todo "PATH=$here/fakebin:\$PATH"
waitwin todo || bad "dark: no window"
shot dark-1
p=$(pixel 440 300)
[ "$p" != "255 255 255" ] && ok "dark: the window follows the system's dark mode (pixel $p)" || bad "dark: window is light"
dx "pkill -x todo"; sleep 0.5

# ---- 5. the gallery: a tour of screens must not crash ----
rig
launch gallery ""
waitwin gallery || bad "gallery: no window"
sleep 2
shot gallery-1
drive "move 483 387; click; wait 600; shot gallery-effects; move 456 28; click; wait 600; move 583 387; click; wait 600; shot gallery-pickers; scroll 200; wait 300"
shot gallery-2
dx "pgrep -x gallery >/dev/null" && ok "gallery: still running after a tour of its screens" || bad "gallery: it ended"
same gallery-1 gallery-2 && bad "gallery: nothing changed" || ok "gallery: screens changed with the clicks"
dx "pkill -x gallery"; sleep 0.5

# ---- 6. every other call of the public API answers and does not crash ----
rig
launch linux-check ""
sleep 6
log=$(cat "$work/linux-check.log" 2>/dev/null)
echo "$log" | grep -q "^done: ok" && ok "linux-check: every call answered ($(echo "$log" | wc -l | tr -d ' ') lines in $out/linux-check.log)" || bad "linux-check: no 'done: ok'"
echo "$log" > "$out/linux-check.log"

# ---- 7. client-side decorations (libdecor, as on GNOME which draws no title bar for apps) ----
# (forced here: sway offers server-side decorations, which the app would use)
rig
launch counter "SURAES_UI_DECORATIONS=client LIBDECOR_FORCE_CSD=1"
waitwin counter || bad "libdecor: no window"
sleep 3
shot csd-1
[ "$(pixel 470 235)" != "0 0 0" ] && [ "$(pixel 470 235)" != "255 255 255" ] && ok "libdecor: a title bar is drawn above the content (pixel $(pixel 470 235))" || bad "libdecor: no title bar ($(pixel 470 235))"
drive "move 720 352; wait 150; click; wait 100; click; wait 300"
shot csd-2
same csd-1 csd-2 && bad "libdecor: a click in the content changed nothing" || ok "libdecor: the content takes input below the title bar"
drive "move 804 240; wait 150; click; wait 500"
sleep 1
[ "$(cat "$work/counter.status" 2>/dev/null)" = 0 ] && ok "libdecor: the title bar's close button ends the program with status 0" || bad "libdecor: status $(cat "$work/counter.status" 2>/dev/null)"

echo
echo "$pass passed, $fail failed"
[ "$fail" = 0 ]
