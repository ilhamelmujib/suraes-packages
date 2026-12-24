# ui on Linux (Wayland)

`ui.run(app)` opens a window on a Wayland desktop. The code is `src/linux.sur` (the window and
the input), `src/wl.sur` (Wayland: `libwayland-client` through dlopen, no generated code),
`src/xkb.sur` (keyboard layouts and compose through `libxkbcommon`) and `src/linuxsys.sur`
(fontconfig and the desktop's own tools). Nothing but suraes and C interfaces reached with
dlopen/dlsym: a program built for Linux links only to the C library and runs, with a message, where
there is no Wayland.

## How it works

The design is the one that GLFW, SDL3, winit and Flutter's Linux embedder share, kept small.

| Part | What it does |
|---|---|
| Window | an `xdg_toplevel` on an `xdg_wm_base`; the title and an app id (the title in lower case and dashes, the same as `app linux` writes in the `.desktop` file); the first configure is answered with `ack_configure`, then the first frame |
| Pixels | two `wl_shm` buffers (ARGB8888, one `memfd` pool) take turns: a frame paints into the one the compositor is not showing, only the region that changed (`Flip`, as on macOS), and says the damaged part with `damage_buffer`; the compositor's `release` frees the buffer for the next frame |
| Frames | a frame is painted when something changed; the next only after the compositor's `wl_surface.frame` callback says the last one was shown. With nothing to do the loop sleeps in `poll` (no timer): idle is 0 CPU ticks. While something moves it paints every 16 ms or on the callback |
| Scale | `wp_fractional_scale_v1` with `wp_viewporter` (any scale, e.g. 1.5 or 1.25); else `wl_surface.preferred_buffer_scale` (compositor v6) or `wl_output.scale`, with `set_buffer_scale` |
| Decorations | `zxdg_decoration_manager_v1`, server side, where the compositor has it (sway, KDE, wlroots); else `libdecor` (title bar, buttons, edges drawn by the app side, as GNOME needs). `SURAES_UI_DECORATIONS=client` picks libdecor even where the compositor offers server-side ones |
| Pointer | `wl_pointer`: motion, hover, buttons (left is touch, right is the context action), wheel and touchpad axes added up until `frame`; cursor shapes with `wp_cursor_shape_v1` |
| Touch | `wl_touch`: one finger |
| Keyboard | `wl_keyboard` with the keymap the compositor sends, read by `libxkbcommon`; modifiers; compose and dead keys; key repeat is done here (Wayland leaves it to the client) at the rate and delay `repeat_info` gives. Ctrl is "cmd" for shortcuts (as on Android keyboards) |
| Clipboard | `wl_data_device` text, both ways, with other programs (`wl-copy`, `wl-paste` see it); ours is served when asked (`send`), a pasted offer is read through a pipe |
| Settings | dark mode from the portal's `org.freedesktop.appearance color-scheme` (through `gdbus`) or GNOME's `gsettings`; the text scale and animations from `gsettings`; the languages from LANGUAGE, LC_ALL, LC_MESSAGES, LANG. Read at the start and when the window gets the focus |
| Fonts | `fontconfig` (dlopen) picks the sans, monospace, serif, emoji and per-language CJK fonts the desktop uses; the old fixed paths (DejaVu, Noto) stay as fallbacks |

Everything the protocol needs from outside `libwayland-client` (the interfaces of xdg-shell,
viewporter, fractional-scale, cursor-shape, xdg-decoration, text-input-v3) is built in memory by
`wl.defineProtocols`: a `wl_interface` is a name, a version and, for each request and event, a name, a
signature and the interfaces of its object arguments.

## The other calls of the API

| Call | On Linux |
|---|---|
| `copyText`, `pastedText`, field Ctrl+C/X/V | works (Wayland clipboard) |
| `openUrl` | works with `xdg-open` (in the background); false without it |
| `deviceInfo` | works: platform "linux", the machine's model (DMI), the distribution's name |
| `battery` | works from /sys/class/power_supply (-1.0 on a desktop) |
| `network` | works from /sys/class/net (wifi, ethernet, none) |
| `notify` | works with `notify-send` (now; not delayed); "" without it |
| `secureStorage` | works with `secret-tool` (GNOME Keyring, KWallet); an error without it |
| `pickFile`, `saveFile` | work with `zenity` or `kdialog`, started in the background; "" (cancelled) without one |
| `permission`, `askPermission` | "granted" (a desktop asks for nothing) |
| `haptic`, `share`, `keepScreenOn`, `statusBarStyle`, `requestReview`, `lockOrientation`, `motion`, `openAppSettings` | false, as other platforms answer when they cannot |
| `speak`, `playSound`, `startRecording`, `audioPlayer`, `audioRecorder`, `camera`, `Video` | not available: they answer "no audio player on this system" and the like |
| `pickPhoto`, `takePhoto`, `mediaPicker`, `readVideo` | "" / nil (cancelled) |
| `canAuthenticate`, `authenticate` | false, "unavailable" |
| `locate`, `registerForPush`, `browserSession` | nil, "", a "no browser session" failure |
| `announce`, accessibility tree | nothing (AT-SPI is not done) |

`examples/linux-check.sur` asks for each of these without a person and prints the answers.

## Checking it without a Linux machine

    SURAES=/path/to/suraes sh ui/tools/linux/check.sh

Needs Docker. It builds the image (`Dockerfile`: a linker, sway, grim, wl-clipboard, libdecor), builds
the counter, the todo app, the gallery, `linux-check` and the driver for Linux, starts a headless sway
(`rig-up.sh`: pixman renderer, one 1280 x 720 output, no GPU) and runs the scenarios: a window opens at
the right size; a click changes the frame; an idle app uses no CPU; the window resizes; closing it ends
the program with status 0; typing, other layouts, compose; the clipboard in both directions with
`wl-copy` and `wl-paste`; a fractional scale of 1.5; dark mode and a larger text from a stand-in
`gsettings`; a tour of the gallery; every other API call; client-side decorations. Screenshots are
left in `tools/linux/out/`.

`driver.sur` is the pointer and keyboard of the check: a program in suraes that makes a virtual
pointer and keyboard (`zwlr_virtual_pointer_v1`, `zwp_virtual_keyboard_v1`) and keeps them while it
runs a script (`move`, `click`, `type`, `key ctrl+a`, `layout de`, `scroll`, `wait`, `shot`). (`wlrctl`
and `wtype` make a device for one command and drop it, and a client that binds its pointer when the
seat's capability comes is too late for the click.) The compiler runs on the Mac and links through the
container's `cc` (`bin/cc` is a wrapper).

## Open

- Input methods: `text-input-v3` has its interfaces defined (`wl.defineProtocols`) but is not bound, so
  no composed text from an IME (Japanese, Chinese, Korean, Indic input methods); the xkb compose and
  dead keys work.
- Accessibility over AT-SPI (D-Bus): nothing is exposed to a screen reader.
- X11 (a session with no Wayland, and Xwayland-less setups): not started. It would need a window
  (`XCreateWindow`), `XPutImage` or MIT-SHM for the pixels, the X input events with XKB, selections for
  the clipboard, and `XSetWMProtocols` for closing; about the size of `linux.sur` again.
- Cursor fallback with `wl_cursor` (libwayland-cursor and an Xcursor theme) for compositors without
  `wp_cursor_shape_v1`: the pointer keeps the compositor's shape there.
- Pinch, rotate and two-finger gestures from `zwp_pointer_gestures_v1` and multi-touch.
- A live change of dark mode while the window has the focus (it is read when the focus returns; the
  portal's `SettingChanged` signal needs a D-Bus connection).
- GPU presentation (wl_shm only), GL/Vulkan; the window's idle timer is sixty wake-ups a second while
  a field has the focus (its caret blinks; as on macOS).
- Packaging: `app linux` makes a folder and a `.tar.gz` (program, `assets/`, `.desktop`, icon);
  AppImage, Flatpak, .deb and .rpm are not made.
- Real hardware: GNOME (mutter), KDE (KWin), Weston and X11 sessions were not run; only sway.
