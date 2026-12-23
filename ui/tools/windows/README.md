# ui on Windows

`ui.run` opens a Win32 window on Windows (`src/windows.sur`, with the system calls in
`src/winapi.sur`). Build an app with `suraes build --target x86_64-windows` (it links with
MinGW-w64: `apt install gcc-mingw-w64-x86-64`, MSYS2, or `brew install mingw-w64`) or lay out a
folder with `suraes app windows`.

## How it works

The design is the one the established toolkits converged on (GLFW, SDL3, winit and Flutter's
Windows embedder were read for it), kept lean:

| Part | What it does |
|---|---|
| System calls | `LoadLibraryA` and `GetProcAddress` (what `dlopen` and `dlsym` are on the other systems) and `mem.call`; no import library, no other language. The window procedure is a suraes function whose address (`mem.fn_addr`) is the `lpfnWndProc` |
| Window | one window class, `WS_OVERLAPPEDWINDOW`; the content size is given in points and turned into pixels with `AdjustWindowRectExForDpi` |
| DPI | per-monitor aware version 2 (`SetProcessDpiAwarenessContext(-4)`, the older `SetProcessDPIAware` where it is missing); `dpi / 96` pixels to the point; `WM_DPICHANGED` moves the window to the rectangle Windows suggests and the next frame is painted at the new scale. The manifest `app windows` writes says the same, so no flash of a scaled window |
| Painting | a top-down 32-bit DIB section the canvas paints into; only the damage rectangles of the frame are copied with `BitBlt` (`WM_PAINT` copies what Windows invalidated, from the same buffer); `WM_ERASEBKGND` is answered, so nothing flickers |
| Frames | a 16 ms `SetTimer` that runs only while something moves or waits to be painted; idle, the thread sleeps in `GetMessageW` (measured: no processor time in 4 s). `WM_TIMER` and `WM_SIZE` are delivered inside Windows' modal move and size loop, so the window is painted while it is dragged. Other threads wake the loop with `PostMessageW` |
| Mouse | `WM_MOUSEMOVE`, buttons, capture while a button is down, `WM_MOUSELEAVE`, `WM_SETCURSOR` for the arrow, hand, I-beam, open hand and crosshair, the right button, the back button; `WM_MOUSEWHEEL` and `WM_MOUSEHWHEEL` in 120ths of a notch (a precision touchpad sends small steps), Shift for sideways |
| Keyboard | `WM_KEYDOWN` for shortcuts (Ctrl is "cmd", as on Android; Ctrl+Alt is AltGr), Tab, arrows, and the editing keys of a field (Backspace, Delete, Home, End, with Ctrl for words and Shift for a selection, Ctrl+A, C, X, V); `WM_CHAR` for text, after the layout and its dead keys have composed it, with surrogate pairs joined; `WM_UNICHAR` too |
| Clipboard | `CF_UNICODETEXT`, lines CR LF on the clipboard, LF in the app |
| Appearance | `AppsUseLightTheme` and `TextScaleFactor` from the registry, "Animation effects" from `SystemParametersInfo`, the title bar dark with `DwmSetWindowAttribute`; `WM_SETTINGCHANGE` reads them again |
| Fonts | Segoe UI (Arial, Tahoma), Segoe UI Emoji and Symbol, Nirmala UI, Microsoft YaHei, Yu Gothic, Malgun Gothic and the others from `%WINDIR%\Fonts`, mapped with `MapViewOfFile` |

## What works and what does not

| API | Windows |
|---|---|
| window, resize, DPI, mouse, wheel, cursors, keyboard, text, clipboard, dark mode, text scale, reduce motion | works |
| `openUrl` | works (`ShellExecuteW`) |
| `pickFile`, `saveFile` | works (`GetOpenFileNameW`, `GetSaveFileNameW`) |
| `secureStorage` | works (Credential Manager, generic credentials) |
| `storage`, `dataFolder`, `cacheFolder`, `assetBytes` | works (`%APPDATA%`, `%LOCALAPPDATA%`, `assets/` beside the program) |
| `deviceInfo` (platform and Windows version), `battery`, `network` (online or not), `keepScreenOn`, `locale`, `languages` | works |
| `share`, `haptic`, `announce`, `requestReview`, `statusBarStyle`, `lockOrientation`, `openAppSettings` | stub: false (nothing to do on a desktop, or not done) |
| `speak`, `playSound`, `audioPlayer`, `videoPlayer`, `audioRecorder`, `startRecording` | stub: false, or a player that fails (no audio backend yet) |
| `camera`, `takePhoto`, `pickPhoto`, `mediaItems`, `mediaAlbums` | stub: nothing comes |
| `notify`, `registerForPush`, `setBadge`, `onNotification` | stub: "" and nothing |
| `canAuthenticate`, `authenticate` (Windows Hello) | stub: false, "unavailable" |
| `locate` | stub: nil |
| `permission`, `askPermission` | "granted" (a desktop app has no permission model of this kind) |
| `browserSession`, sign-in with a web page | stub |
| `motion` | stub: not available |

## Check it

    SURAES=/path/to/suraes sh ui/tools/windows/check.sh [outdir]

builds `counter`, `todo` and `gallery` and runs them headless in Docker: Wine and Xvfb (the
Dockerfiles are here), xdotool for the mouse and keyboard, ImageMagick for screenshots, and
compares pixels. It checks painting, clicks and hover, idle processor time, resize, typing with
accents, the clipboard, editing keys, a surrogate pair, the dark theme and the text scale from the
registry, a 144 DPI window, the mouse wheel, and `smoke.sur` (every system-dependent call, with no
window). Screenshots go to the output folder.

This is Wine, not Windows. What it cannot prove: a DPI change when a window moves between screens
(Wine keeps one system DPI; `SURAES_UI_DPI=144` forces the scale to test the painting at 1.5);
the dark title bar (Wine ignores `DwmSetWindowAttribute`); a real input method (IME) and the
system's composition window; touch and pen; `WM_MOUSEHWHEEL` and precision touchpads; Windows'
own modal size loop (the script resizes with `SetWindowPos` instead); fonts that only Windows has
(Segoe UI is stood in for by Roboto and DejaVu); the Credential Manager's encryption; ClearType or
any other system painting. The test hooks `SURAES_UI_SCRIPT`, `SURAES_UI_INFO`, `SURAES_UI_TRACE` and `SURAES_UI_DPI` (see
the top of `src/windows.sur`) are read only when `SURAES_UI_TEST=1` is set too, so a variable left
in an environment cannot make a shipped program click, type or log by itself.

## Not done

UI Automation (a screen reader sees one window), the input method's composition drawn inside the
field (the system's own window shows it, placed at the caret; the committed text arrives), touch
and pen (`WM_POINTER`; Windows turns them into mouse messages), GPU presentation (DXGI), the icon
inside the `.exe` (a resource; the compiler cannot link one yet), an installer (MSI or MSIX),
code signing, Windows on ARM, and a run on real Windows.
