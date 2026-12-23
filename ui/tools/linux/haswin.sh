#!/bin/sh
# Runs inside the container: succeeds when the program called $1 has a window in sway's tree.
p=$(pgrep -n -x "$1") || exit 1
swaymsg -t get_tree 2>/dev/null | grep -q "\"pid\": $p,"
