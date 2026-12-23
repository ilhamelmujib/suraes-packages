# The rig for running `ui` on Linux without a Linux machine: a toolchain to link (the compiler runs on
# the Mac and calls `cc` through a wrapper), a headless Wayland compositor (sway with the pixman
# renderer, no GPU), grim for screenshots, wlrctl and wtype to drive the pointer and the keyboard.
FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libc6-dev binutils \
    sway grim wlrctl wtype wl-clipboard \
    libwayland-client0 libxkbcommon0 libfontconfig1 fontconfig fonts-dejavu-core xkb-data \
    libdecor-0-0 libdecor-0-plugin-1-cairo xdg-utils dbus procps ca-certificates \
    && rm -rf /var/lib/apt/lists/*
