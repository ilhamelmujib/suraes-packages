#!/bin/sh
# Runs inside the container: starts a headless sway on wayland-1 (with no GPU and no input device)
# and waits until its socket is there. Usage: rig-up.sh [scale]
export XDG_RUNTIME_DIR=/tmp/xdg
mkdir -p $XDG_RUNTIME_DIR && chmod 700 $XDG_RUNTIME_DIR
pkill -x sway 2>/dev/null; sleep 0.3
rm -f $XDG_RUNTIME_DIR/wayland-* $XDG_RUNTIME_DIR/sway-ipc*
cp "$(dirname "$0")/sway.conf" /tmp/sway.conf
if [ -n "$1" ]; then echo "output HEADLESS-1 scale $1" >> /tmp/sway.conf; fi
WLR_BACKENDS=headless WLR_LIBINPUT_NO_DEVICES=1 WLR_RENDERER=pixman \
  sway -c /tmp/sway.conf >/tmp/sway.log 2>&1 &
i=0
while [ ! -S $XDG_RUNTIME_DIR/wayland-1 ] && [ $i -lt 50 ]; do sleep 0.1; i=$((i+1)); done
ls $XDG_RUNTIME_DIR
