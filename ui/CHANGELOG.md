# Changelog

## Next

- `Image(…, otherwise: [ … ])` says what stands there when the picture cannot be read or fetched; `[]` leaves it out, in place of a grey box
  that stays. An `Avatar` shows the initials then, and a `MarkdownView` the description of the picture.
- `shapeText` and `shapedCarets` take `axes`: how wide, how leaning, or how heavy between the hundreds a variable font is to be;
  `FontFace.axes` says what there is to set. The widths of letters are found in `gvar` too, for a font without `HVAR`, and a weight axis that
  does not count in hundreds (Skia) is no longer taken for one that does.
- `misspelt` gives where words stand that the system's dictionaries do not know, `spellings` what one may have been meant to be, and
  `learnWord` teaches it a word (on a Mac).
- On a Mac, keys with Shift are called by the key and not by what it gives: "shift+1" is heard and not "!". Digits and signs are found by
  their place on keyboards that have others there (German, French), letters by what is written on the key.
- `DragSource(…, files: { … })` can be dragged out of the window as files, to the Finder or to another program (on a Mac).

- On Android what an app prints, and what it says when it ends in a panic, is in the system's log (`adb logcat -s suraes`); it went nowhere before.
- An app's icon named `light.png` may have `dark.png` and `tinted.png` (iPhones), `front.png`, `back.png` and `one.png` (Android's layers) and
  `mac.png` beside it.

## 0.2.0

- `FileTarget` takes files that are dragged onto the window from another program (on a Mac), and `clipboard.copyForms` puts several forms of one
  thing on the clipboard, an SVG and its text say; `clipboard.form` reads one.
- `fullScreen` gives the window all of the screen, on a Mac and on Linux, and `isFullScreen` says whether it has it.
- `systemPicture` reads the pictures that `image` does not, an iPhone's HEIC say, through the system (on a Mac), upright and with their colours.
- `FieldRef.writing` lets an input method (Japanese, Chinese, Korean, accents) write on a canvas: it shows what it composes in the text there and its
  choices beside the caret, and has the keys meanwhile.
- `[app.network]` in `suraes.toml` (`why` and `services`) lets an app find others in the local network on iOS and macOS, as the `discover` package does.
- **Fixed:** `CanvasPointer.time` is when a touch happened, not when it was heard: several that came together after a slow frame had one time.
- **Fixed:** an `AudioPlayer` told to `seek` before its sound was ready began at the start all the same. `player.source()` says what is loaded.
- **Fixed:** `announce` ended a program on a Mac that had no window, as a test has none.
- `DressedField` is a field whose text has looks: paragraphs with sizes, marks, boxes to tick, bars and pictures, and pieces of them in bold, leaning, coloured or as
  code. What they are is up to its owner, who hears of each change (from, to, the new text) and says how it looks from then on, in a `Dress`. The `editor` package
  makes a text editor of it. The caret, selection, keyboard, copying and right-to-left text are those of a `TextArea`; a screen reader gets it as a field with its text.
- `code.showsUnseen` shows spaces and tabs in a `CodeEditor`. Letters that only look like a space or like nothing (a no-break space, one without
  width, one that turns the direction of the text round) are always outlined: they change what a program means, and nobody sees them.
- On Linux frames are timed by a clock that is right to the nanosecond; the one before went on only every few milliseconds.
- `try`, asked over the line to an app in development, gives a view on its screen another value (its padding, colour, words, …) until it is taken
  back or new code comes.
- `KeyShortcut("shift shift")` hears a modifier pressed twice by itself, on a Mac, Linux, Windows and in a browser.
- A program that starts an app in development can ask it things: `app dev --lines` and `app preview` tell a port when `SURAES_APP_SECRET` holds a
  secret for that run, and answer there, one JSON object a line, only to who says it. The first questions: `views`, all that is on the screen with its
  box and the line of code that makes it, and `view`, what one was given (`src/appline.sur`). On a Mac so far; a release has nothing of it.
  `gauges` tells what the app costs: its processor time, its memory, and each frame since the last question with how long building, placing and
  painting took. A late one names the places in the code that took longest, and one that was built though nothing changed is marked. Nothing is measured until somebody asks, and ten seconds after the last question it ends by itself.
  `changes` tells how often the screen was built and by what (a press, a key, a timer, …), how many of these builds changed nothing, and which views came
  out other than before, in what.
  `gauges` also tells the start of the app in parts that follow on each other, from its process to the first screen of its own: opening the program, loading its
  code, its own code before the first screen, the window, and the first frame. Of each frame it says how long the thread only waited.
- `ui.mark("harbours read")` names a moment in the code; it is shown on the same time as the frames. Only in development, anywhere else it does nothing.
- An app on a Mac that waits uses less of the processor: its screen is no longer searched for countdowns at each frame, and while only a caret
  blinks or work in the background is waited for, 20 frames a second are asked for in place of 60. Input brings the full pace back at once.
- `suraes app doctor` says what apps need on this computer, what is missing, why, and how to get it: Xcode, a system for the simulator, Java, and the
  Android tools, platform, NDK, `adb` and emulator. `--get ID` gets it from Apple, Google or Adoptium (`--get android` all of it) and holds what it loads
  itself against the fingerprint in their list. A licence is shown with `--licence` and agreed to with `--accept`, by you: nothing says yes to one that was not
  named. It also lists what can be deleted, with sizes (`--sizes`), and `--remove ID` deletes it. Tried with stand-ins for the downloads, not on an empty Mac.
- `installedFonts()` lists the fonts of the computer by family, with the weights, slopes and files of each, for a font menu; `useFont` takes one font of
  a collection (`"/System/Library/Fonts/Avenir.ttc#2"`), and there can be 1,000 families instead of 252. `resetFonts()` lets go of
  those that were added.
- `shapeText` gives the picture of an emoji (`GlyphOutline.picture`, with its `box`).
- `ui.colorProfile(.srgb)` or `.displayP3` says what the numbers of the app's colours mean on a Mac: without it a screen of many colours shows
  them stronger than a browser does. `ui.pickScreenColor { … }` gives the colour of any place on the screen, with the system's loupe.
- `suraes app pictures` draws every function under `@preview` and holds it against its picture in `tests/pictures`, pixel by pixel, without a window:
  it fails when one is another, says how much of it and which line makes it, and `--accept` keeps those of now. By day and by night at first;
  `--looks day,night,large,small,right,contrast,tablet,lang-de` for others. The letters are drawn with this package's own fonts and time stands still,
  so that the pictures are the same on every computer, but for the rounding of its processor: a colour is another from 3 of 255 on.
- `faultsOf(u)` finds what is wrong with a screen for the people who use it: words that do not fit or leave the screen, texts over each other,
  too little contrast (measured in the picture), something too small to press, a control or picture without words for a screen reader, layers read in
  another order than they are seen, words missing in the language. `assertEq(faultsOf(u), [])` in a test is enough. `Accept(view, .contrast, because: "…")` says in the
  code that something is meant to be so. `app preview` tells the same of each look (the lines `faults` and `checked`), with the line of code that makes the view.
- A look of `app preview` can be seen with eyes that tell fewer colours apart (`sight`).
- **Fixed:** `PasswordField` has its label for a screen reader, and a `Button` that is not enabled or that loads says so.
- `app preview` draws the app in many looks at once, beside the one that is used: sizes, dark, text sizes, languages, contrast and less
  motion (the lines `looks` and `wear` on stdin). Nine of a small screen took 26 ms, in the same process.
- **Fixed:** more contrast (`ui` and the system's setting) reaches the code of an app under hot reload.
- **Fixed:** `app ios dev --device` in a project never built for an iPhone before failed at the signing. With the phone locked it said that
  the app was ready; now it waits until the phone is unlocked, and says so.
- `@preview("Empty list", width: 300)` over a function that gives a `Component`, a `Node` or a list of either: `app preview` shows it by
  itself, one of them, those of a file or all, with `--only` or the line `show` on stdin. One that panics is passed over.
  With `app ios dev --only src/list.sur:emptyList` (`run` or `dev`, on any device) it takes the place of the app there.
- `shapeText(systemText(), "Hello", 24.0)` gives a text as shapes: where each glyph stands, not rounded, and its outline; `shapedCarets` where a
  caret goes. For a program that draws text by itself, such as a design tool, or one that writes SVG or PDF.
- **Fixed:** a `Drawing` with `onCanvas` that has the keyboard no longer has the window painted twice a second.
- `pastedPicture()` gives the picture on the clipboard as a PNG file (on a Mac), and Command-V with a picture and no text reaches
  `CodeBuffer.onKey` and `FieldRef.onKey` as "cmd+v".
- **Fixed:** Escape reaches a `KeyShortcut` at once when the field that had the keyboard is not on the screen any more; it took two presses.
- `soundOutput(rate:, channels:)` plays sound the app makes itself: samples written to it, with `play`, `pause`, `clear`, `setSpeed` (the pitch
  kept), and what has been heard and what waits. iOS, macOS and Android (not yet tried on a phone); elsewhere its `error` says there is none.
- **Fixed:** with two `Ui` in one process (two windows, or a test with two devices) work that finished was shown only by the one that
  took it from the queue; the other kept its old screen until something else happened to it.
- `RightClick(child) { [menuCommand("Rename…", keys: "f2") { … }, menuLine(), menuMore("Git", [ … ])] }`: a menu for the second button of a
  mouse, with keys, ticks, dim commands and menus in it. On a Mac it is the system's own menu, elsewhere `ui` draws it; Control and a click
  opens it too. `CodeBuffer.onMenu` says what the menu of a code editor holds, in the text and on its line numbers, and `menuEdits()` stands
  for Cut, Copy, Paste and Select All. The second button on a field, a code editor or a `ContextMenu` opens such a menu as well.
- **Fixed:** the font `"serif"` is easy to read on Apple's systems: it was drawn as it is cut for posters, with lines too thin for a text.
- Leaning text in `"serif"` and `"mono"` is drawn with the font's own leaning letters where the system has them.
- `Pen.text` and `Pen.measure` take `italic: true`, as `Text` does, for a `Drawing` that sets its own text.
- A large picture that is drawn at another size than its own is drawn on all cores (not on the web): two to four times faster for a whole window.
- **Fixed:** a `Checkbox` or `Radio` without a label or a description takes only the room of its mark, not the rest of the `Row` it is in.
- **Fixed:** a `Card` or `Column` with a `width` of its own is as tall as its contents are at that width. It was measured at the width of
  the window, so long text ran out of it at the bottom.
- A picture painted at its own size (as many pixels as it has, square corners, not faded) is copied as it is: a window of
  2560 × 1640 full of pictures takes 3.7 ms where it took 7.
- **Fixed:** `themeFromAccent` keeps a quiet accent quiet. It raised the vividness of a muted colour, so a greyish green came out mint and a
  near white came out blue.
- `MarkdownView(onTask:)` hears a press on the box of a task.
- `isHeld(.command)`, `.shift`, `.option`: whether a key is held with the press an `onTap` hears, for lists where several rows are chosen.
- `Dialog(width: 640)`: a dialog that holds a form or a table is wider than 340 points where there is room.
- For editors with modes, as with Vim keys: `CodeBuffer.hearsText` gives `onKey` what is typed before it reaches the text, `blockCaret` draws
  the caret as a block, and `holdStep(true)` makes all that follows one step of undo, until `holdStep(false)`.
- `CodeBuffer.setFocusBlock(true)` draws the lines outside the block at the caret fainter (a block is what lies between blank lines, with the body of a function whole); `blockAtCaret()` says where the block is. For reading or writing one thing at a time (the focus mode of Surinity).
- `CodeBuffer.setSwatches` puts a thin bar of a colour under stretches of text (a colour written in the text, say), without changing the text or its columns; they move with it, and a press on one (the lower part of its line) goes to `onSwatch`.
- `suraes app preview` answers what is at a place of the app: `look N X Y` gives the views there with their boxes and the places in the
  app's code that make them. An editor goes from a press to the code with it (Surinity). `mark FROM LINE COLUMN PATH` tells where the views are that a line of the code makes. The places need a Suraes that knows
  `SURAES_PLACES`; with an older one the lists are empty.
- An app that runs with `--lines` after `suraes app dev`, `app web dev`, `app ios dev` or `app android dev` finds code too: after a line `find on` on
  stdin the next press in it does nothing in the app and is told as `dev: pressed ["src/main.sur:12:5", …]`, innermost first (on an
  iPhone the app writes it itself, as `ui dev: pressed […]`). Tried in a Mac window and in Chromium; on phones and simulators not yet.
- And the other way round: after a line `mark FROM LINE COLUMN "PATH"` such an app frames, for two seconds, the views that the code
  there makes (`Ui.markCode`). Tried in Chromium.
- `MarkdownView(…, picture: { at -> … })` shows the pictures that stand on a line of their own, from the source given for their
  address. Without it they are their descriptions in brackets, as before.
- **Fixed:** a command of the Mac menu bar with the Tab key (`ctrl+tab`) can be called by it.
- **Fixed:** the lines of a code block in a `MarkdownView` stand under each other wherever the app runs.
- `CodeBuffer.headsOf`: the lines that begin what the text in view is in (its type and function) stay at the top of a `CodeEditor`.
- `CodeBuffer.showsMap`: a small picture of the text beside the scroll bar of a `CodeEditor`, with what is marked, found and changed.
- `CodeBuffer.putFields` writes text with places to fill in, one after the other with `nextField`; those of a group are written together.
- `CodeBuffer.setFlags` puts a small flag by lines, for bookmarks; they move with the text.
- `ui.appMenus` can be called again while the app runs, for menus or keys that change.
- `FieldRef.hearsAll` gives `onKey` every key, letters too: for a field that asks for the keys of a shortcut.
- `ui.toFront()` brings the app's window before those of other apps on a Mac.
- **Fixed:** a view with `flex` that is pressable or draggable, or has an effect such as `clip`, keeps its share of the room:
  `Column(flex: 1) [ … ].pressable { … }` in a `Row` took all of it and pushed the views after it out of sight.
- **Fixed:** a disabled or loading `Button` in a `Row` took all the room that was left, and squeezed the ones after it.
- **`Pen.image`** draws a picture in a `Drawing`, `Pen.scale` says how many pixels a point is, and `Image.fromColors` makes a
  picture from the colours that a program computed: a 3D view, a heat map, a camera's frame.
- **The components speak the app's language.** "Cancel", "Choose…", "Next page", the edit menu, the words of `SignIn`,
  `ErrorPage` and the other blocks, and what a screen reader says ("selected", "Step 2 of 5") are in English, Indonesian,
  Malay, Arabic, Spanish, French, German, Portuguese, Japanese, Chinese (simplified) and Korean. They follow the language of
  the app's texts files, so an app only in English stays English on any phone; an app with no texts files has the one it chose
  with `ui.setLanguage`. A line `pkg.ui.cancel = …` in a texts file says it otherwise, or in one more language; the keys are in
  `src/phrasedata.sur`. The menus of a Mac app take the language it starts in. No native reader has checked the translations.
- **Changed:** in English, a group of one is read as "1 person" (it was "1 people"), and so are one day, hour and minute.
  `Item.value` of the accessibility tree is in the app's language: ask `Item.checked` whether a box is ticked or a switch is on.
- **Breaking: a text style is a value, not a name in quotes.** `Text("Tickets", .title)` for `Text("Tickets", style="title")`.
  An app's own styles are named in an extension, `extension TextStyle { static let price = TextStyle(size=20, bold=true) }`,
  and used the same way: `Text("$9", .price)`; a style may also give the line height, italics and the most lines.
  `setTextStyle(.title, TextStyle(size=30))` changes a built-in one for the whole app; `textStyle(…)` is gone. To move: `style="x"` →
  `.x`, and each `textStyle("x", …)` of your own → a `static let x`. Needs a Suraes with `static let` in types.
- **Breaking: a colour is a value of `Color`, not a text in quotes.** `Text("Late", color: .danger)` for
  `Text("Late", color: "danger")`, `Row(bg: .surface)`, `Image(…, bg: .black)`. The roles of the theme are its names, with
  `.white`, `.black`, `.clear` and `.none` (what `""` was). An app names its own in an extension,
  `extension Color { static let quiet = Color("#74716c|#a5a5a5") }`, and uses them the same way: `color: .quiet`; one that is
  used once is `Color("#5a3e2b")`. A name that is not there is an error when the app is built; before, the text was drawn in
  the usual colour and nobody was told. It holds everywhere a colour is given or taken: views, `Pen`, `TextStyle`, `Palette`,
  gradients, charts, `ColorPicker`, `ColorMixer`, `Swatches`, `ui.accentColor`, `ui.roleColor`, `ui.mixColor`. Beware of a colour
  put into a text, `"{shade}"`: that is `"{shade.code}"` now.
- **`Color.opacity`:** `bg: tint.opacity(0.22)` for a see-through shade of a colour. It works for a role, which goes on
  following the theme (`Color.accent.opacity(0.22)`), and for a pair, in light and in dark; before, one wrote the last two
  digits of `#rrggbbaa` by hand, which only a plain `#rrggbb` can take.
- **`app ios debug`, `app android debug` and `app web debug`** run the app on a simulator, an emulator, an iPhone (`--device`, on a cable), an Android phone or in a browser for a debugger
  (`suraes dap`, with the command as its `runner`): it stops at lines there, with its variables.
- **`CodeBuffer.setNotes`** writes words after the ends of lines that are not in the text, such as what a variable holds.
- **`CodeBuffer.setStops` and `setHere`** for a debugger: the filled numbers of the lines where a program stops, and the line where it
  stands. `onNumber` is told when a number is pressed.
- **A field of type `Load` starts as `.idle`** without `= .idle`.
- **`Box` and `Circle`:** `Box(size=44, radius=12, bg="surface") [ Icon(.photo) ]` and `Circle(8, bg="danger")`, with what is
  in them in the middle, for what was a `Column` with a width, a height and half of it as its radius.
- **`app web dev`** builds the app again at each save, and the page loads itself again at the screen it was on.
  It asks the compiler to keep the code of what did not change: with a Suraes that can, a build after an edit takes a third
  of the time.
- **The page keeps what the app holds** when `app web dev` loads it again: signals, the variables of components, `ui.kept`
  objects, the open screens and the tab. The new program starts from nothing, so it is carried over as text: plain values
  (numbers, texts, lists, maps, structs, enums) come back; functions and objects of a class inside a value start anew, and so does
  everything when you load the page yourself. It needs a Suraes with `unsafe.kept_text`.
- **Fixed:** the state of a named screen was not kept across a hot reload in an app made with `Navigator.make`.
- **`app ios run --device` and `app ios dev --device`** install and start the app on an iPhone, the latter at each save.
  `app devices` lists the iPhones paired with this Mac. Not tried on a real one yet.
- **`app devices`** lists where the app can run from here: this computer, simulators, emulators, phones and the browser
  (`--json` for a program). `app dev`, `app ios dev`, `app android dev` and `app web run` take `--lines`: they say how it goes
  in lines that begin with `dev: `, and end the app when their stdin is closed. `app web run` takes the next free port when
  8080 is taken.
- **The app runs on several devices at once.** `app dev`, `app ios dev` and `app android dev` work in a folder of their own for each
  device, and `app devices` gives each emulator that is off a port of its own.
- **An app needs only `fun main()`.** `fun main() { ui.run(counter()) }` starts it on every platform. The exported
  `suraes_ui_main`, its `unsafe` and the second `main` that called it can go; an app that has them still works.
  Phones need a Suraes with `build --lib --entry`.
- **`Component`** is the type of a part of the screen with a state of its own: `fun counter() -> Component {` for what was
  `fun counter() -> () -> Node {`.
- **A tap goes after the call.** `onTap` is the last parameter of `Pressable`, `.pressable` and `PlainChip` too, so
  `card.pressable(radius=12) { open(p) }` and `ListItem("Profile") { open() }` say it without a name. Give
  `onLongPress` and the others by name, as before.
- **An empty box needs no list:** `Column(width=8, height=8, radius=4, bg="accent")`; also `Row` and `Stack`.
- **Selecting by structure in a `CodeEditor`.** Control-Shift-Right (elsewhere than on a Mac, Alt-Shift-Right) selects more by a
  step: the word, what is in the brackets, the argument, the call, the statement, the function with its comment. Control-Shift-Left goes
  back. `code.selectMore()` and `code.selectLess()` do it from the app.
- **A `CodeEditor` that types along.** A bracket or a quote brings the one that closes it: typing that one steps over it,
  deleting the first takes both, and with text selected they go round it (`code.closesPairs`). The other places of the
  word at the caret show (`code.showsTwins`), so do the steps of the indentation, and `code.setFound(code.find("word"))` shows
  all that a search found.
- **Folding and wrapping in a `CodeEditor`.** What is indented under a line folds away with the mark by its number, or
  `code.fold(line)`, `unfold`, `foldAll` and `unfoldAll`; a search or a jump that goes there opens it. With `code.wraps` a
  long line goes on below. `rowCount()` is how many rows there are then.
- **Markdown in a `CodeEditor`.** `CodeLanguage.markdown()` colours headings, lists, links and code, and what is in a
  block of Suraes as Suraes.
- **Scroll bars.** A `CodeEditor` has one that the mouse can drag, with marks where something is wrong, found or
  changed; `WithScrollBar(list)` gives one to a list of a desktop app. Phones have none.
- **A `Drawing` that hears the mouse and the keyboard.** With `onEvent` it hears what a `Viewport` does, and `ref` gives it
  the keyboard: enough for a terminal, a board game or an editor of your own. The terminal of Surinity is one.
- **The theme's roles in colours of your own.** `ui.roleColor(.background, "#fcfcf9|#101513")` gives a role its colour
  everywhere: in the widgets, in views that name it, and with the `code` roles (`.codeKeyword`, `.codeString`, …) in the
  text of a `CodeEditor`. A system that asks for more contrast still gets it. `ui.titleBarColor` makes a Mac window's title
  bar one with what is under it.
- **Bars beside the lines of a `CodeEditor`.** `code.setBars([CodeBar(line=3, count=2, tone=.success)])` puts a bar by lines 4
  and 5, between their numbers and the text; with a `count` of 0 it stands between two lines, where something was taken
  out, and `isFilled` colours the lines too. They move with the text. Surinity shows with them what changed since
  the last commit.
- **Fixed: a tooltip that says what its button is called was read twice** by a screen reader ("Pull, Pull").
- **An app shown inside another program.** `suraes app preview` runs an app with no window: its picture goes to
  stdout, touches and keys come from stdin, and the app's code is built and loaded again at each save, keeping its
  state (a line of stderr tells of each build; what does not build leaves the app as it was). `ui.Viewport(image) { e -> … }`
  is the other side: a picture that something else draws, which hears presses, the pointer, the wheel and, once
  clicked, the keyboard. `Image.ofPixels` and `image.withRows` make its pictures, `displayScale()` says how many
  pixels a point has (Macs). Surinity shows the app beside its code this way. The command runs on a Mac only, for now.
- **What a desktop app needs, first of all an editor.** On a Mac `appMenus([AppMenu("File", [menuCommand("Save",
  keys="cmd+s") { … }])])` puts the app's own menus in the menu bar, `windowTitle(title, edited=)` changes the title
  while the app runs, `onWindowClose { … }` may keep the window open, and `quit()` ends the app.
  `pickFolder { path -> … }` asks for a folder (macOS and Linux; elsewhere it answers ""). `FieldRef.onKey` hears the arrows, Return
  and Escape before a field does, for a list under it; `CodeBuffer` has `onKey`, `onHover`, `onFollow`
  (a click with Command) and `pointInView`, for what floats over the text. The pointer can be `.resizeAcross` and
  `.resizeDown`, and F1 to F12 are keys for a `KeyShortcut` on a Mac. Surinity, an editor for Suraes projects,
  is made with them.
- **Fixed: letters typed into the wrong field.** A `FieldRef` asked for the focus while nothing else changed was
  heard only at the next change, and could then take the focus from the field that change had opened. It is
  heard at once now, and of two fields asked for the last one has the focus.
- **Fixed: Command-[ in a `CodeEditor` on a Mac** went back a screen; it steps the lines out.
- **`CodeEditor`: an editor for source code.** `let code = codeBuffer(text, language=CodeLanguage.suraes())` holds the
  text and `CodeEditor(code)` shows it: colours, line numbers, several carets, undo in steps a person would
  expect, lines indented, moved, deleted and commented out, marks under the text (`code.setMarks`) and the
  matching bracket. The text is a rope and only the lines in view are laid out, so a key in a file of 50,000 lines takes
  about 0.3 ms to draw (`bench/README.md`). `code.onEdit` tells every change, for a
  language server. Languages: Suraes, JSON, or a `CodeLanguage` of your own. Not there yet: word wrap,
  a scroll bar, folding, brackets that close themselves. On the web, add a monospaced font with `useFont`; none is
  shipped. Tried in tests, and by script in Chromium, Firefox and WebKit; the windows of macOS, Linux and
  Windows, phones and screen readers have not been tried by hand.
- **Room without empty boxes.** `Row(padX=12, padY=8)` and `Column(…)` leave their own room at the sides and
  above and below, where it is not `padding`. `pack` says where the children lie when they leave room:
  `.center`, `.end` or `.between`, in place of a `Spacer()` at each end. `Spacer(16)` is that many points between
  two children; the `Gap` of the components is made of it, and no longer makes a row taller. Tried in tests on
  macOS only.
- **State is a `var`.** `var count = 0` in a screen and `count += 1` in a button do what `signal(0)`,
  `count.get()` and `count.set(…)` did: closures share the variable, and the screen is drawn again after
  every event. Hot reload keeps such variables now, each by its name (with Suraes main after a5fdc6b3; an
  older compiler starts them again), and `ui.kept(Cart())` keeps an object that several screens share. Signals stay, for a
  value that is handed on by itself. `STATE.md`, the README and the `counter` and `todo` examples are written
  this way.
- **What a view is given, written after it.** `Icon(.heart).transform(scale=1.2).opacity(0.8).positioned(align=.topLeft)`
  says what `Positioned(Opacity(Transform(Icon(.heart), scale=1.2), 0.8), align=.topLeft)` says, in the order it
  happens. Every function that takes a view and gives it back changed or wrapped has a method of the same name
  on `Node` (`opacity`, `transform`, `appear`, `clip`, `blurred`, `frosted`, `safeArea`, `align`, `center`,
  `positioned`, `container`, `sized`, `aspect`, `fit`, `pressable`, `tapArea`, `draggable`, `pinchable`,
  `zoomable`, `swipeable`, `swipeActions`, `dragSource`, `dropTarget`, `hoverable`, `pointer`, `contextMenu`,
  `tooltip`, `indicator`, `stickyHeader`, `unspoken`, `testId`); the functions stay. `flex`, `key`, `label`,
  `width`, `height`, `bg`, `radius`, `border`, `shadow` and `disabled` set the property of that name, in place of
  `n.flex = 1` on a line of its own. New: `padded(all, x=, y=)` leaves room round a view, and
  `Pressable(…, shade=false)` does not darken under the finger. `src/chain.sur`; tried in tests on macOS only.
- **The last words that were text are values.** A misspelt one no longer compiles. **These break apps**:
  `Drag.phase` and `Pinch.phase` are a `Phase` (`d.phase == .end`, was `"end"`); `OnLifecycle` gives and
  `lifecycleState()` returns a `Lifecycle` (`.background`); `Themed(.dark)` takes a `ThemeMode`;
  `Appear(from=.up, to=.fade)` takes an `Entrance` (`from=nil` for at once, was `""`); `Pointer(n, .crosshair)`
  takes a `Cursor`; `statusBarStyle(.light)` takes a `BarStyle`; `animated.to(v, curve=.spring)` and `anim.ease`
  take a `Curve`; `Fold.posture` is a `Posture` (`.half`). In text (`"{d.phase}"`) each is still its name.
  Colours, fonts and `Text(style=)` stay text.
- **Dark mode: the background of a navigator.** `Navigator.bg` was a fixed white, so in dark mode a screen
  without a background of its own had the theme's light text on white, on every platform. It is the theme's
  `background` now: still white in light mode, dark in dark mode. An app that set `nav.bg` keeps its colour.
- **The web: `media.js`.** Sound, video, recording and the camera moved out of `web/loader.js` into a second file
  that the page fetches the first time an app uses one of them; an app without media loads about 6 KB less
  (compressed). The first such call waits for the file. A web app has to be built again with
  `suraes app web`; if you copy the page's files yourself, copy `media.js` too.
- **The logic of a screen: `store`, `Load`, `work`.** `ui.store(start, reduce, run)` makes the `Store` of a screen
  whose work is answered later: its state is one value, `reduce` is pure and returns the next state and what is to
  be done, and the store runs that. `latest(name, …)` drops the answer to an older request of the same name,
  `after(name, seconds, intent)` starts its wait again when it is called again, `drop(name)` stops hearing of
  either, and `close()` ends all of it. `Load` is `idle`, `loading`, `ready` or `failed`, with the value from before
  kept. `Work` runs an app's requests with something done after each. A request that is dropped still runs to its
  end. `STATE.md` is now the standard for apps: when signals are enough, when an enum and a `reduce`, when a
  `Store`; a folder for each screen; the layers of a large app; and the rules for naming. `examples/search.sur` shows it, and `voice-feed` uses it
  in place of a `Store` of its own. Tried in tests on macOS only.
- **What several screens show: `changes`, `store.follow`.** `ui.changes({ log.take() })` tells every store that
  follows it what the repositories changed, on the UI thread, in the order it happened; `deliver()` in
  `ui.work` sends it before the screen hears that its own request is done. A store stops following when it is
  closed. `STATE.md`, "What several screens show", says how. Tried in tests on macOS only.
- **The web: SQLite.** A page's program can have the `sqlite` package (its README, "In a browser"): the loader
  gives a database file to one tab at a time (Web Locks), and SQLite's `fsync` waits until the browser's
  database has the file. Nothing is watched for crashes in a page (`crash.sur` asked for calls a page does not
  have, which kept such a program from starting). The web check opens every browser without sound.
- **The web: a screen reader and the keyboard.** The page's tree for assistive technology has structure now
  (`Ui.accessTree()`: groups with depth, `main`, headings with levels, lists with the place of each row,
  tab lists, radio groups, tables, menus, dialogs that are `aria-modal`, navigation, alerts), the right
  WAI-ARIA role and state for each kind of widget, values that change (`aria-valuenow`, `aria-checked`,
  `aria-selected`, `aria-expanded`, `aria-current`), elements at their real boxes (also for what is
  scrolled out of view; a lazy list has the rows it built), and the error under a field as its
  description (`aria-invalid`, `aria-describedby`). It is made once and changed in place. The keyboard
  focus of ui and the page's are one: Tab, a screen reader's cursor or a click on an element moves ui's
  ring (`Ui.focusAt`), and where ui moves it (arrows in tabs and radios, a dialog opening) the page's
  follows; a dialog, sheet or menu keeps the focus in it and gives it back; Tab leaves the page at either
  end; a new screen puts the focus on its heading; the hidden `textarea` is the field, named, while it
  is edited. New: `ui.announceNow` (an assertive live region; `ui.announce` is polite; toasts are said
  once), `theme.setContrast` and `theme.setForcedColors` (`prefers-contrast: more`, Windows high contrast
  in a browser), the browser's default font size as ui's text scale, and `Node.role` (an `AccessRole`:
  `.tab`), `level`, `states` (`[.selected]`), `name`, `readout` for a component that says what it is (the phones and the Mac read `label` as
  before; the flat `Ui.accessibility()` is the same). `Tabs`, `Segmented`, `RadioGroup`, `Slider`, `Table`,
  `ListView`, `Menu`, `Dialog`, `ProgressBar`, `Heading`, `Navbar`, `BottomNav`, `Alert` and the rest say
  their roles. The page's `<div role="application">` is gone (it switched a reader's browse mode off).
  Checked in Chromium, Firefox and WebKit against the browser's own accessibility tree, with axe-core,
  and with keys alone (`tools/web/a11y.mjs`); see `web/README.md`, "Accessibility", for what a person with a
  screen reader still has to judge. A web app has to be built again to get the new loader.
- **Words are values, not text (breaking).** Every option with a fixed set of words is an enum of the new
  module `words`, passed on by `pkg.ui`, so a wrong word does not compile:
  `Button("Delete", tone=.danger, style=.soft, size=.sm, icon=.trash)`, `Column(align=.center)`,
  `Field(keyboard=.email, returnKey=.done)`, `Image(fit=.cover)`, `Align(at=.right)`, `Icon(.heart)`,
  `askPermission(.camera) { s -> if s == .granted { ... } }`, `widthClass(w) == .sm`. To move code:
  `tone="danger"` becomes `tone=.danger`, and so on for `style`, `size`, `shape`, `trend`, `gap` and
  `padding` words, `align`, `at`, `fit`, `keyboard`, `returnKey`, `from`/`to` of `Appear`, `haptic`,
  `theme`, `lockOrientation`, `formatDate(style)`, `ErrorPage`, `FileInfo(kind)`, `Avatar(status)`,
  and the style of `Tabs`, `Panel`, `ListGroup` and `PlainButton`. An option that is not there is `nil`,
  not `""`. Icons are `IconName` (the meanings the components knew and every drawing of the set, so
  `.plus` and `.add` both draw): `Icon(.heart)`, `IconButton(.trash, "Delete")`, `BottomNav([(.home,
  "Home")], ...)`; a name in text (from data, `iconNames()`, an old Material name) goes to the new
  `IconNamed("arrow_back")`. Still text, on purpose: `Text(style=)` (an app adds its own with
  `textStyle`), colours and fonts.
- `PasswordField` with a strength meter keeps the keyboard: the field moved in the tree when the meter
  appeared, so typing stopped after the first letter. `Tabs` that share the width have their titles in the
  middle in every style, and the count of a `ChatRow` is as wide as its number.
- **The web: sound, video, recording and the camera.** The same API as on the phones works in a browser:
  `audioPlayer` (a URL, an asset or a file of the data folder; play, pause, seek, rate, volume, loop, queue,
  `nowPlaying` and the lock screen's buttons through `MediaSession`), `playSound`, `speak` (`speechSynthesis`),
  `videoPlayer` and `Video` (a `<video>` the page puts under the canvas, which has a hole at the box ui reports,
  following scrolls and resizes, with `fit` and `place`), `audioRecorder` and `startRecording` (`.wav` made from the
  microphone's samples; `.m4a` by `MediaRecorder`, mp4 or webm as the browser has it, and `Recording.mime` says
  which), `camera`/`CameraPreview` (`getUserMedia`, front and back, `takePhoto` as a JPEG, clips, the torch where
  there is one) and `permission`/`askPermission` for the camera and microphone. The page part is one marked section
  of `web/loader.js` (`web_call` 40; now `web/media.js`) and the app part is the `!macos`/`!android` branch of `audio`, `sound`,
  `recorder`, `livecamera` and `permissions`; the canvas is no longer opaque (`alpha: true`) so that a hole shows
  the video. `Rec` has `mime` and `dropped`, `Camera` a `clipMime`. See `web/README.md` ("Media") for what each browser does.
- A loaded audio player that stands still no longer has the whole screen painted again five times a second.
  On a realme RMX3561 (Android 14) an app with paused stories went from 65% of a core at rest to under 20%.
- `Pressable(isOn:)`: a control of your own that turns something on and off is told to screen readers as a
  switch with its state. On Android switches and checkboxes are a `Switch` and a `CheckBox` to the system now
  (they were buttons with the state in their name), so TalkBack says what they are; not heard with TalkBack.
- **Names for UI tests.** `TestId(child, "SendButton")` gives a node a name that people never see or hear, and
  `ui.showTestIds()` (for a build that tests drive) tells the system those names: as the `resource-id` that
  UiAutomator reads on Android, with no Java code and no resources made at build time (Android 11 and later;
  before that elements have no name), and as the accessibility identifier on iOS and macOS. Containers with a
  name and the named parts of a card that is read as one are elements of their own then, and Android keeps its
  elements there between two looks. Looked at with `uiautomator dump` on an Android 16 emulator, names that came
  later and names after a new activity included, and in the iOS simulator; macOS was only built. The web tells them as the
  elements' `id` (see the accessibility entry); Windows and Linux do not tell the names yet. `examples/ids-check` shows them.
- Android: text that a service writes into a field (Voice Access, UiAutomator's `setText`) reaches the app; it
  stayed in the view the system sees. Seen with Appium on an emulator only.
- **The web: the device services.** In a browser `pickFile`, `saveFile` (the Save dialog where there is one,
  else a download), `pickPhoto` (a JPEG at `maxSize`), `share`, `locate`, `permission` and `askPermission`
  (location, camera, microphone, notifications; a refusal is `blocked`), `notify` and `cancelNotification`
  (the Notification API; no scheduled ones, no push), `setBadge`, `keepScreenOn` (Screen Wake Lock, taken again
  when the page is shown), `battery` (Chromium), `network` (the kind where the browser tells it), `deviceInfo`
  (browser and system by name, the app's version), `lockOrientation` and `browserSession` (a sign-in pop-up that
  comes back to an address of the site, for the `oauth` package; `http://localhost` callbacks are accepted in a
  page) answer as on the phones. A page opened with `?link=...` opens that link. Things a browser starts only
  from a tap are started from the tap the app is handling. `canAuthenticate` stays false (WebAuthn is not an
  owner check), `secureStorage` and the media grid stay not available. `app web` writes
  `manifest.webmanifest` and icons (`sips`), and `version`/`build` into `files.json`. A web app has to be built
  again with `suraes app web`. `web/README.md` has the table, the limits and what a service worker would add.
- The web: a file written to the data folder goes to the browser's database as soon as the program
  gives way, not 300 ms later. A page reloaded within those 300 ms lost the write in Chromium, Firefox
  and WebKit (the flush at `pagehide` did not get through); now a reload 50 ms after a 5 MB write keeps it.
- **The web: tasks.** A program in a page has real tasks now (a compiler with tasks in WebAssembly, Suraes
  main from 9d9f2588; the loader has had `task_start`, `task_wait`, `task_wake` since the entry below).
  `Background` runs its work in a task there too, as on every platform: several pieces of work wait for
  the network at the same time while the screen paints. The one-job queue of the browser's loop and the
  yield hook are gone (`work.takeLater`, `webpage.setYieldHook`, `webpage.PUMP`). `ws_wait` of the loader
  takes a time limit. A web app has to be built again with `suraes app web` to get this loader.
- `suraes app` on Windows (the packager, `tools/app`): paths with a drive letter and `\\` are understood for `--project`, the tool and the ui folder; `app web`, `app windows`, `app build` and `app run` go on, and `ios`, `macos`, `linux`, `android`, `dev` and `mcp` stop with a message that says why. Not run on Windows yet: the proof is the windows job, with the next compiler.
- **The web: WebSocket.** The `websocket` package works in a browser through the page's own `WebSocket`
  (`ws_*` host calls in `web/loader.js`): connect, send and receive text and binary messages, close
  codes, subprotocols, several sockets, an HTTP request while one is open. A browser cannot set handshake
  headers or send pings, and says so. See the package's README.

- `KeyShortcut` knows "backspace" and "delete" (Windows codes not run on Windows).
- **The web: the network.** `http.get`/`post`/`request` and `std.httpclient` work in a browser through `fetch`
  (needs a compiler whose std has the browser's http, `docs/web-host.md` there; CORS, cookies and headers as
  a browser has them). The `anthropic` and `openai` clients stream through it, and `ui.background` work
  waits for the network while the loop keeps painting. `webpage.fetch` is gone (`http.get` does that now).
- **The web: storage that lasts.** What an app writes under its home folder (`ui.storage`, `dataFolder`,
  `cacheFolder`) is kept in IndexedDB, one database for each app (`app web` writes the project id into
  `files.json`), and is there after a reload; a refused or full store leaves the app running and fails
  `fsync` (so `storage().set` returns an error). `ui.secureStorage` stays not available.
  `web/README.md` has the limits.
- `Themed("dark") { … }`: a part of the screen in a colour scheme of its own, whatever the app's is (a
  photo viewer that is always dark). Roles, colour pairs and `isDark()` follow it in all of the part,
  in what it builds later (list rows, menus) and in its dialogs and sheets too.
- `Pressable(onDoubleTapAt:)`: a double tap that is told where it was, from the top left of the view.
- `Unspoken(child, on:)`: a part that screen readers and the keyboard's focus pass by, such as the page
  under one that covers it.
- `HoldPicker(onOpen:)`: told when its bar opens and closes, so that what plays behind it can wait.
- `TapArea(label:)`: an empty area with a label is read by screen readers as a button.
- `Video(place:)`: where the picture lies in its box (`VideoPlace`: its middle, its size, a turn and
  mirrored), for an editor that crops, turns or tilts a video while it plays. On iOS and macOS the
  layer's geometry was checked without a window; on Android it was only compiled, no device yet.
- A drag past the end of a view goes on to what is around it: past the last (or first) of `Pages` to a
  `Draggable(axis: "x")`, and past the end of a long text to the `VerticalPages` it is in. A wheel does
  the last too, once it has rested: the glide to the end turns no page.
- **Breaking: one module and one rule of names.** `import pkg.ui.{Node, Button, Column, Text}`: the
  building blocks and the styled components are in one module now (`pkg.ui.components` and `pkg.ui.kit`
  are gone), and what draws something is named like a type, what answers or does something like a
  function. Every function that returns a `Node` is `PascalCase`: `column(` is `Column(`, `text(` is
  `Text(`, `list(` is `ListView(`, `image(` is `Image(`; `signal`, `run`, `theme`, `haptic`, `after`,
  `byWidth` and the rest keep small letters. Special cases:
  - the 18 building blocks that share a word with a styled component get `Plain` before it
    (`PlainButton`, `PlainDivider`, `PlainAvatar`, `PlainCheckbox`, `PlainRadio`, `PlainRadioGroup`,
    `PlainSegmented`, `PlainChip`, `PlainPagination`, `PlainCountdown`, `PlainDropdown`, `PlainTooltip`,
    `PlainEmptyState`, `PlainFormField`, `PlainIconButton`,
    `PlainLineChart`, `PlainBarChart`, `PlainPopover`), and the styled one keeps the short name;
  - where the two only share a word, the block is named for what it is: `hero` is `SharedElement`,
    `shortcut` is `KeyShortcut`, `section` is `RowGroup`, `badge` is `CountBadge`; `tabs` (it returns a
    render function) is `tabScreens`;
  - the types `Text` and `Image` are `TextEngine` and `ImageData`; `navigator(root)` is
    `navigatorFrom(root)` (the type `Navigator` stays);
  - `TOUCH`, `READING`, `FORM` and `BAND` are `TOUCH_SIZE`, `READING_WIDTH`, `FORM_WIDTH`, `BAND_WIDTH`;
  - no name is the same as one of the language: the list is `ListView` and the labelled slider
    `RangeField`, since `List` and `Range` are types of Suraes.

  The building blocks moved from `src/lib.sur` to `src/foundation.sur`; `src/lib.sur` is a few lines
  of `public import` that pass on the names of the foundation, of the eleven modules of `src/parts`
  and of `partdata` (and the theme and tokens as `chooseTheme`, `spacePoints`…), and `src/components.sur`
  is gone. The helper `initials` of `parts.display` is `internal`. Every
  old and new name is in [docs/names.md](docs/names.md); `python3 tools/rename/pascal.py path/to/app`
  (`--dry-run` shows the change) rewrites an app, and the older names of the week before with it
  (`pkg.ui.components`, `look=`, lowerCamel parts, `SignIn`/`SignUp`/`CartLine`, width classes
  `narrow`…`ultraWide`).

- **Windows, a first step.** `ui.run` opens a Win32 window on `x86_64-windows` (`src/windows.sur`,
  system calls in `src/winapi.sur`, through `LoadLibraryA` and `GetProcAddress`): per-monitor DPI v2,
  a DIB section painted with only the damaged rectangles, a 60 Hz timer that stops when idle, mouse,
  wheel (also sideways), `WM_KEYDOWN` shortcuts and editing keys with Ctrl as "cmd", `WM_CHAR` text with
  dead keys and surrogate pairs, the clipboard, dark mode, text size and animation setting from the
  registry, the dark title bar, Segoe UI and the other system fonts. `openUrl`, `pickFile`, `saveFile`,
  `secureStorage` (Credential Manager), `deviceInfo`, `battery`, `network` and `keepScreenOn` work;
  speech, sound, camera, notifications, Windows Hello and location answer "not available". `suraes app
  windows` makes a folder with the `.exe`, a side-by-side manifest and `assets/` (no icon yet).
  Checked only under Wine (`tools/windows/check.sh`, and headless tests through `wintest.sh`); Wine
  cannot show DPI changes between monitors, the dark title bar, a real input method, touch, pen,
  precision touchpads, the modal size loop or Segoe UI. The test hooks (`SURAES_UI_SCRIPT`, `_INFO`,
  `_TRACE`, `_DPI`) need `SURAES_UI_TEST=1` too.
- **The web.** `ui.run` shows the app in a browser tab (`suraes app web run`): `src/web.sur` runs the
  app's loop in a `wasm32-wasi` module and `web/loader.js` (one file, the same for every app) gives it a
  canvas, events, a hidden text field for typing and input methods, the clipboard, the address
  (`#/screen/argument`), and a tree for screen readers. Painted with ui's own rasteriser: the pixels
  equal a native render. Fonts and `assets/` are fetched into the module's file system; pictures from a
  URL through `fetch`. It needs WebAssembly JavaScript Promise Integration (Chrome and Edge 137,
  Firefox 153, Safari 27 by MDN's data; a browser without it gets a plain message). Checked in
  Playwright's Chromium, Firefox and WebKit only; not on a phone or with a real screen reader. The
  size class follows the window (`widthClass`, `twoPane` react to a resize). `Ui.busyFrames`,
  `Ui.shortcutList` and `Navigator.topArg` are new. See `web/README.md`.
- Fixed: newer emoji (🥹, 🫶, 🫠) were blank at some text sizes on macOS. Apple's font leaves them out
  of some of its sizes, and `ui` looked only in the size it liked best; now in the best that has them.
- `ui.holdPicker(child, labels, onPick:) { i, isUnder -> … }`: a bar of options over a control, as for
  reactions. A tap opens it; so does holding, from where the finger slides on to an option and lets go.
- `ScrollRef.row`: the first row of a list that shows, as `offset()` says how far it is scrolled.
- `ui.hscroll`: what is `ui.fit` in it, also inside `ui.pressable` (a chip), is as wide as what is in it, as
  in a row; it filled the view before.
- `ui.toast(message, now=true)` takes the place of the toast on show in place of waiting for it to go.
- Tests that call `device.recordOnly()` no longer touch the clipboard of who runs them: what is copied
  stays in the test (`clipboard.copy("")` lets it go at the end).
- `draggable`: a finger that held something in it (`onLongPress`) and lets go without having moved is
  told as the phase `release`, so that what began with the hold can end (a voice message sent on letting
  go).
- **Full pages one above the other.** `ui.verticalPages(count, page, onPage:) { i -> … }`: a swipe up
  or down, one turn of a mouse wheel, or an arrow or page key goes to the next page. `onRefresh` when
  the first one is pulled down; with `onPull` it draws no indicator and says how far it is pulled, for
  an indicator of your own or a viewer that is dragged away. A page stays on show when the window is
  resized.
- `draggable(…, axis="x")` (or `"y"`) takes only drags along that axis, so that a slider can lie in
  pages or in a list that move the other way.
- `ui.tapArea(child) { … }`: a tap anywhere in `child`, without the shade and the single spoken label
  of a button; what is in it is still read one by one.
- `richText(…, align:, maxLines:, lineHeight:)`, as `text` has them.
- `Pen.lights([ui.Light(…)], opacity:)` paints shapes of light that add up where they overlap (the
  waves of a voice), each a band between two lines, with a soft edge.
- `nav.windowHeight()`, beside `nav.windowWidth()`.
- `app android`: a debug build plays sound and video from `http://` addresses too (a server on your own
  computer); Android refused them. Release builds still play only `https://`.
- Gradients are painted in runs of one colour: a round one over a whole phone screen (1080 x 2400)
  takes 4 ms in place of 29 on an M-series Mac. The pixels are the same, but for exact rounding ties (one step of colour).
- Fixed: a `text` with a `label` was read by its text, not its label, when it was in a `pressable`.
- Verified 23 December 2026 with headless tests and in pictures. Not yet tried under a real finger on
  a phone.

- **Something around the navigator's screens.** `nav.around { screens, width -> … }` puts views
  beside, over or under the screens of a `Navigator` that stay still while the screens slide: a side
  bar on a wide window, a player at the bottom. It gets the window's width, so one function can lay
  out a phone and a desktop, and the screens keep their scroll positions when the width changes.
  The slide stays inside the screens' own box. `nav.topName()` and `nav.windowWidth()` tell it where
  the app is.
- `ui.popover(…, beside=true)` opens its bubble next to what was tapped, their tops level, on the
  other side when there is no room; `bg` and `radius` give the bubble its colour and corners.
- `ui.fit(child)`: a row or column as wide as what is in it, in a `row` or as a `positioned` layer (a
  tag, a name on a pill).
- Fixed: a layer placed with `ui.positioned(child, x=…, y=…)` was still cut by the margin (16 points
  on each side unless told otherwise), so a badge in a small stack got no size at all. The margin
  now counts only for a side without a place of its own.
- The picture cache tells small pictures given as bytes (up to 4 KB) apart by every byte; it looked at
  128 of them, so one SVG icon in two colours could have been taken for the other.

- **Colour emoji on iOS.** Apple Color Emoji on iOS keeps its pictures as `emjc`, not as the PNG
  of macOS (the iOS 26.5 and 27.0 simulators alike), and `ui` read only PNG: no emoji had ever
  shown on iOS.
  - New module `lzfse`: an LZFSE decoder (the `bvx2`, `bvx-` and `bvx$` blocks; LZVN blocks,
    which only inputs under 4096 bytes get, are refused), after Apple's reference implementation
    (BSD licence, `tools/emjc/LICENSE-lzfse.txt`).
  - New module `emjc`: the picture itself (alpha, a filter for each row, a base and two
    differences for each pixel). Apple has not published the format. The parts and filters are
    as cc4966's emjc-decoder describes them; its colours were one off in about one pixel of
    eight, so the colour transform was worked out here from macOS's PNG of the same emoji.
  - `sbix` glyphs of the kinds `emjc` and `flip` (another glyph's picture, mirrored) are read;
    `ColorGlyph` says so (`emjc`, `flip`).
  - Fixed on the way: "☑️", "✔️" and "❤️" (with U+FE0F) drew nothing on iOS once text characters
    kept the text font. `systemText()` leaves out an emoji font that cannot paint "😀"
    (`Font.paintsColor`); with the pictures read, iOS's font is taken again.
  - Verified 23 December 2026: 4745 emoji pictures of the iOS 27.0 simulator's font (all four
    sizes: 160, 96, 64 and 40 pixels) are the same in every byte as the PNG in the font of
    macOS 26; the LZFSE decoder gives the bytes of macOS's own library for 508 pictures; by eye
    in the iOS 27.0 simulator: faces, flags, skin tones, a keycap, a family, and "☑️ ✔️ ❤️ ⭐"
    in colour, with symbols, Chinese, Japanese, Korean, Arabic and Devanagari as before.
    The same by eye in the iOS 26.5 simulator, with the symbols, the three CJK scripts and
    Devanagari, which the first entry on them had not run there.
  - Not verified: a phone; the 108 mirrored (`flip`) pictures against a reference (a test with
    a font made for it covers the mirroring). A family joined by zero width joiners still shows its
    people side by side, as on macOS (Apple's `morx` shaping is not read).
  - The fixtures are made by `tools/emjc/make.py` (a pattern, text and noise of its own; no
    picture of Apple's is in the repository).

- **Colour emoji drawn as layers (COLR) on Android 14 and later.** Noto Color Emoji there is a
  `COLR` version 1 font (paint graphs, no pictures), which `ui` could not draw: no emoji showed.
  - New module `colr` reads `COLR` (version 0 layers and version 1: layers, solid colours, linear,
    radial and sweep gradients with pad, repeat and reflect, glyph shapes, other colour glyphs,
    matrix, translate, scale, rotate and skew with or without a centre, and all 28 composite modes)
    and `CPAL`; `font` draws a glyph's paint into the same `Bitmap` with an `image` that PNG
    emoji use, at the size asked, in its clip box. So `Typeface` and the canvas needed no change.
    `Font.hasColor` is true for such a font and `Font.drawsColor(glyph)` says whether a glyph
    has colours.
  - Emoji sequences (skin tones, families, keycaps) go through the font's GSUB
    ligatures as before. Android keeps its flags in a second font (`NotoColorEmojiFlags.ttf`,
    CBDT pictures): `systemText()` maps it after the emoji font and a sequence is looked up in
    every colour font.
  - A character that is text unless a variation selector says otherwise (Emoji_Presentation=No: "☑",
    "✔", "✖", "★") now keeps the text fonts' glyph even if the emoji font has a picture for it;
    the emoji font draws it when no text font has it or when U+FE0F follows. Before, Apple Color
    Emoji's "✔" would have come before the symbol font's. Emoji by default are unchanged.
  - Verified 23 December 2026: all 57 glyphs of a font made for the test (every paint kind and
    all 28 composite modes) and 16 emoji of the real font (including a skin tone, a family and a
    keycap), against Skia through BlackRenderer: the mean difference of a glyph is
    under 1 of 255, the worst pixel at an antialiased edge (the sheets are the tests' references, `tests/colr_test.sur`); on the Android 16
    emulator, by eye: the todo example with emoji, flags, a skin tone, a ZWJ family, a keycap, and
    "☐ ☑ ✔ ✕" in the text colour, regular and bold. About 0.4 ms for an emoji at text sizes.
  - Not verified: a phone or tablet; Android 14 and 15 (their emoji fonts were not looked at); composite modes and gradients in fonts other than the
    two in the tests.
  - Limits: the variable forms of the paints (`PaintVar…`, with a `VarStore`) are drawn at their
    default values; gradient colours are interpolated before they are premultiplied, as Skia does; the text colour (palette entry 0xFFFF) is black, since an emoji is a picture.
    Android before 14 has the `CBDT` emoji font and worked before.

- **Variable PostScript (CFF2) fonts: Chinese, Japanese and Korean in Noto Sans CJK on Android 16.**
  Android 16's `NotoSansCJK-Regular.ttc` (Japanese, Korean, Simplified and Traditional Chinese, 65 000
  glyphs each) is a variable font with CFF2 outlines, which `Font` refused, so those languages showed
  in the serif stand-in.
  - `cff.Cff.read` reads `CFF2`: 32-bit INDEX counts, FDArray and FDSelect (formats 0, 3 and 4),
    global and local subroutines, charstrings with no width and no `endchar`, `vsindex` and `blend`
    with the ItemVariationStore. Nothing is read per glyph at load (a glyph's program runs when it
    is first drawn), so mapping the font costs what it did before.
  - `font.varied(w)` sets a CFF2 font's weight: the region scalars come from `fvar`/`avar` the way
    the glyf fonts' do, `HVAR` gives the advances, and `hasWeightAxis` is true, so `Typeface.make`
    draws the bold of Noto Sans CJK from the font's own 700, not by thickening.
  - `systemText()` takes the sans first again (the serif stays behind it for a font that cannot be
    read); its comment is corrected.
  - Verified 23 December 2026: against FreeType (areas of 12 glyphs at 40 px, regular and the weight
    700 FreeType gets from fontTools' instancer; all within 1%, the tests pin that; a pixel area
    check of five glyphs differs by under 0.5%), on the font itself through a 12-glyph subset
    (`tests/data/NotoSansCJKsc-Subset.otf`, cut by `tools/cjk/make.py`, SIL OFL 1.1) and on
    Android 16's real collection (the four fonts mapped, one test); by eye on the Android 16
    emulator: the todo example's Chinese, Japanese and Korean in the sans, regular and bold. All 65
    test files pass.
  - Not verified: a phone or tablet; Android before 16; the weights between 400 and 900 against
    FreeType (the test checks they lie between); CFF2 fonts with more than one ItemVariationData
    or several axes (the blend code reads them, nothing here has one).
  - Limits: no hinting; the cubic curves become quadratic ones within a tenth of a font unit, as
    for CFF.

- **Symbols and Chinese, Japanese and Korean text in the system's font.** "☐" and "✕" drew nothing
  on iOS and macOS, so `examples/todo.sur` had no tick box and no delete mark: SF has "☑" but
  neither of the two, and `systemText()` asked only the Arabic, Hebrew and Devanagari fonts for
  what SF lacks. No Chinese, Japanese or Korean character had a font on any platform.
  - `systemText()` now also maps (not reads) the system's symbol fonts (Apple Symbols and Zapf
    Dingbats; Noto Sans Symbols on Android and Linux) and its Chinese, Japanese and Korean fonts
    (PingFang, Hiragino Sans, Apple SD Gothic Neo; Noto Sans CJK). They come after the emoji font,
    so every character that drew before draws as before. The font of the user's own language is
    asked first for the Han characters the three share (`lang.cjkOrder`, `lang.systemTags`).
    Opening the six fonts takes about 0.1 ms on a Mac.
  - Fixed: Devanagari drew nothing on iOS 26 and 27, where Kohinoor is under `LanguageSupport`,
    not `Core`.
  - Verified 23 December 2026: the todo example in the iOS 27.0 simulator, by eye, with "☐", "☑",
    "✕", "✓ ★ →", Chinese, Japanese, Korean, Arabic and Devanagari, regular and bold; on macOS the
    same example through `app mcp`'s screenshot and a test that paints with `systemText()`.
  - On Android 16 the system's Noto Sans CJK is a variable PostScript (CFF2) font, which `ui`
    could not read when this was written (see the entry above: it reads it now, and the sans
    is used; Noto Serif CJK stays behind it). Fixed with it: "☑" and "✔" drew nothing on Android 14 and later, because the emoji
    font there (COLR, which `ui` could not draw then) took them with empty glyphs before the
    symbol font was asked; such an emoji font was left out. Emoji show there now (see the entry
    above) and "☑" comes from the symbol font again, as a text character.
  - Verified 23 December 2026 on an Android 16 emulator, by eye: the same texts as on iOS.
  - Verified 23 December 2026 on Ubuntu 26.04 (arm64, in Docker) with its packages
    `fonts-dejavu-core`, `fonts-noto-core`, `fonts-noto-cjk` and `fonts-noto-color-emoji`: a
    program that paints the same texts with `systemText()` into a picture, seen by eye, regular
    and bold. `ui` has no window on Linux, so no app was run. An emoji that DejaVu Sans has
    itself, such as "😀", is drawn by it, in one colour.
  - Not verified: a phone or tablet (the simulator's paths without its root are assumed); the
    macOS window itself by eye (a screen capture was refused); `app ios dev`; Android before 16; a
    Linux other than Ubuntu (the other paths are Arch's and Fedora's, from memory).
  - Limits: the fallback fonts have no bold of their own (it is thickened, or the font's weight
    axis); the order of the three is chosen when the app starts, and on Android before the
    system's languages are known, so Simplified Chinese shapes come first there.

- **Hot reload in 1.8 s, from 8.1 (alterians S-03, WP-03).** Most of it is the compiler, which now uses
  every core. In `ui`:
  - The dev host on macOS and in the iOS simulator maps the new library itself (`devload`), because
    macOS scans every new library for 0.5 to 0.8 s when `dlopen` first opens it. When a library
    does not look as expected it still goes through `dlopen`.
  - `app mcp`'s `reload` answers as soon as nothing on the screen moves.
  - `bench/reload/soak.py`: 50 reloads, each with another shape of the app's type, end on the screen a
    fresh build shows; the host's memory goes from 9.0 to 11.0 MB.
  - Verified 23 December 2026: the todo example, `examples/helpdesk-mobile` and an app of 60,000 lines
    (5.2 s) headless; todo in the iOS simulator. Not verified: `app dev` in a window, Android.
- **Carets and lengths by Unicode's rules (alterians S-01).** Fields move, delete and count
  (`maxLength`) with `std.unicode` instead of a table of `ui`'s own: a Hindi conjunct with its vowel
  sign is one character, and so are the marks of scripts the table did not know. `edit.isExtend` is gone.
  Needs a Suraes main with `std.unicode` (`3cfddf21` or later).
- **An app of 200 screens (alterians S-04).** `bench/large/make.py` writes one of 60,213 lines. It
  builds in 4.9 s; the iOS program is 20.9 MB, the APK 23.5 MB ([bench/README.md](bench/README.md)).
- The library of the todo example grew 6.3% since 22 December: audio, video, camera, gallery, browser login, push, crash reports and Unicode's tables.

- **App bundles checked, store builds signed right, CI for phones (alterians S-19).**
  - `app android --aab` was run for the first time and works. The bundle now also says that
    libraries stay uncompressed and aligned to 16 KB pages. `tools/aab-check.sh` builds one with a
    throwaway key and checks it.
  - Fixed: `app ios archive` signed with the first certificate in the Keychain, usually the
    development one. It takes an Apple Distribution certificate, or stops and says how to get one.
  - Fixed: the iOS privacy manifest said of all collected data that it is not linked to a person.
    `linked = [...]` in `[app.privacy]` names what is.
  - `app ios upload` uses `altool --upload-package`; `--upload-app` is deprecated.
  - [release-guide.md](../docs/multiplatform/release-guide.md): from no account to TestFlight and
    Play's testing.
  - Verified 23 December 2026 with bundletool 1.18.3: the bundle's manifest, assets and symbols; the
    password in no argument and no output; the APKs made from it on an Android 16 emulator.
  - Not verified: anything with a store account (a signed `.ipa`, both uploads, the guide itself),
    a phone, and the phone builds on GitHub's machines, which wait for a published build of Suraes main.

- **Push notifications on iOS (alterians S-17).** The device token was there; the rest is new.
  - `push = true` in `[app.ios]`: the app tool gives a simulator build the entitlement, and refuses
    a device build whose profile does not allow push, saying what to turn on.
  - `ui.onNotification { n -> … }` hears each notification that comes while the app is in front and
    each one that is tapped, a server's and the app's own alike, with its title, text, `link` and
    all of its payload as JSON (`n.data`). It answers whether to go on as usual: show it, or open
    its link.
  - `ui.pushService()` says whether the token is for Apple's `sandbox` or `production` service, which
    the server must know. `ui.setBadge(count)` (iOS) and `ui.clearNotifications()`.
  - Fixed: `registerForPush` gave the old answer at once when it was asked again, so one refusal
    stayed a refusal; and it kept frames coming until the system answered, for ever without a
    connection. The app's change of state after an answer is now drawn at once.
  - Verified 23 December 2026 on the iOS 26.5 simulator with `examples/push-check`: a token from
    Apple's sandbox service; pushes handed over with `simctl push`, shown or kept quiet in front; a
    tap opened the right screen with the app in the back and closed.
  - Not verified: a phone; a push sent by a server through Apple (it needs an Apple account's key);
    a device build with a push profile; the badge by eye. Silent pushes, buttons in a
    notification and pictures in one are not there. Android has no push.

- **What the first whole app needed (alterians S-20, [examples/voice-feed](../examples/voice-feed)).**
  - `nav.onClose { … }` in the function that makes a screen: runs once when that screen is gone
    for good (popped, replaced, or the navigator disposed), to end what it started.
  - `ui.dataFolder()` and `ui.cacheFolder()`: where an app keeps its own files, and files the
    system may clear. `ui.assetBytes(name)`: a file of `assets/`. `android.javaVM()`: for
    packages that need Java before Android 12, as sqlite does.
  - Fixed: a `list` whose rows size themselves took each row for 48 points tall before it had
    measured any, so a feed of tall posts built 15 rows at the start where 6 were enough, and
    fetched the photos of all of them. It now stops when the measured rows fill the view.
  - Fixed: buttons inside a tappable card could not be reached by a screen reader. They are items
    of their own now, after the card. Checked in the accessibility tree by tests, not yet with
    VoiceOver or TalkBack.
  - Fixed: the title of an `appBar` without a back button stood 4 points from the edge; it is 16
    now, where the text of a screen begins.
  - Not fixed: a task that `ui.background` waits for keeps the app looking for its answer, about
    1.4 % of one core on the Android emulator for as long as it waits.

- **Crash reports (alterians S-18, multiplatform WP-08): `ui.onCrash`.**
  - A panic, a stack overflow or a fatal signal is written to a file in the app's folder as it
    happens, by the Suraes runtime (`suraes_crash_fd`, which needs the compiler of 23 December
    2026 or later), with the calls that led to it. The next start makes a report of it and gives
    it to `ui.onCrash`, until the app says with `ui.forgetCrash` that it was sent; the last
    twenty are kept. Nothing is sent by the package.
  - `ui.crashNote`, `ui.crashUser` and `ui.reportError` add notes, an opaque user id and errors
    the app got over. On Android 11 and later an app that did not answer, or that crashed before
    it was watched, is read from `ApplicationExitInfo`.
  - A report has no text of a field and no path of the machine the app was built on. The message
    of a panic is the program's own text: do not put what a user wrote in one.
  - The app tool keeps the names of the functions of each release build in `build/app/symbols`
    (a debug build replaces the one before), and `app symbolicate report.json` prints a report
    with them: functions, and the source line of a panic only. An `.aab` carries its symbols for
    the Play Console.
  - A panic ends the app with exit code 101, which the stores do not count as a crash: such
    crashes are in these reports only.
  - Fixed: `ui.deviceInfo()` before `ui.run` had no system version on iOS.
  - Verified 23 December 2026: `tests/crash_test.sur` (five headless tests), two tests of the
    app tool, and `examples/crash-check`, which crashes in every way and starts again: 9 of 9 on
    the Android API 36 and 34 emulators, 8 of 8 on the iOS 26.5 simulator, with crashes while
    starting twice in a row; the names were read by eye on both systems.
  - Not verified: a phone; an x86-64 device; Android below 14; an `.aab` with its symbols (no
    bundletool here) and the Play Console's use of them; an app that iOS stops for not answering or for memory (there is no report of that).

- **Signing in through the system's browser (alterians S-16): `ui.browserSession(url, callback)`.**
  - It shows a page over the app until the page goes to `callback`, an address of the app's own,
    and answers with that address, a cancel, or why it failed. Only the callback itself counts:
    another scheme, host or path does not. The `oauth` package (0.2.0) makes the page's address
    and turns the answer into checked tokens.
  - iOS and macOS use `ASWebAuthenticationSession`; Android a Custom Tab of the user's browser,
    asked for with a plain intent.
  - On Android the app goes on after the callback as it was. The browser closes the app's
    activity as it sends the link, and the link starts a new one; the new one now takes over the
    running app (its screens, its state, what it waits for) instead of starting it again. The
    keyboard's field and the screen reader's layer are made anew for it. Other links still start
    the app at the linked screen, as before.
  - Verified 23 December 2026: `tests/browser_test.sur` (three headless tests);
    `examples/signin-check`, which signs in with the oauth package's fake provider: 6 of 6 in
    Chrome on the Android API 36 and 34 emulators (signed in, state kept, refused, closed by the
    user, again after that), touches and typing tried after it; 4 of 4 on the iOS simulator
    (a cancel cannot be pressed there).
  - Not verified: Google or any real provider (that needs a client id of the owner's); a phone;
    a browser other than Chrome; an `https` callback on either system; the app stopped by
    Android while the page shows (the link then starts it afresh, and the user signs in again).

- **The device's photos and videos, several at once (alterians S-15): `ui.mediaPicker` and
  `ui.mediaGrid`.**
  - The grid shows the library newest first and reads more as it is scrolled. A tap chooses, up
    to `most`, and shows each one's number; a video shows its length. `files()` copies what was
    chosen into the app's cache, in order. The app draws its own bar, albums and button around.
  - Under it, for a gallery of another shape: `mediaAlbums`, `mediaItems` (a page of an album),
    `mediaThumb` and `mediaFile`. With `webOnly` an iPhone's HEIC becomes a JPEG. A file is
    copied in pieces, so a video of 200 MB does not go through memory.
  - A new permission kind, `media`: photos and videos. Its status may be `partial`, when the
    user shares only some (iOS, Android 14); asking again shows the system's chooser. The app
    tool writes its manifest and Info.plist entries. `photos` stays as it was.
  - iOS uses Photos, Android MediaStore, both from one thread of the module's own. Reading
    without permission answers with nothing on both (Photos would show its dialog by itself).
  - Verified 23 December 2026: `tests/gallery_test.sur` (four headless tests);
    `examples/gallery-check`, 6 checks, on the iOS 26.5 simulator and the Android API 36 and 34
    emulators: the albums, the list, every picture, ten photos and a video chosen and copied,
    and every photo as one a server takes (HEIC, PNG, a JPEG turned by its EXIF, 12-megapixel
    ones). Screenshots of the grid were looked at. `partial` was seen on Android with nothing
    shared.
  - Not verified: a phone, and so a library of thousands; the chooser of shared photos on
    either system; photos kept in iCloud; Android before 14.
- `videofile` and `gallery` share their Java calls (`jthread`) and the drawing of a `CGImage`
  (`cgimage`).

- **Reading a video file, and writing JPEG (alterians S-14, first part): `ui.readVideo` and
  `Image.toJpeg`.**
  - `ui.readVideo(path)` gives a video's upright size, its length and whether it has sound.
    `still(seconds, maxSize:, exact:)` reads a picture from it: the nearest key frame, or with
    `exact` the very frame. It runs on a thread of its own, one request at a time, and answers
    on the UI thread. A closed file answers what is left with nil.
  - iOS and macOS use `AVAssetImageGenerator`, Android `MediaMetadataRetriever` with
    `libjnigraphics`.
  - `Image.toJpeg(quality)` is a baseline encoder in Suraes (4:2:0, the standard's tables, on
    white where the picture is transparent). At quality 95 it is as large and as close to the
    picture as libjpeg: 3,189 bytes and 1.30 off on average for a 160 x 96 picture, against
    libjpeg's 3,229 and 1.32. A 1080p still takes about 65 ms on an Apple silicon Mac.
  - Verified 23 December 2026: `tests/videofile_test.sur` and `tests/jpegenc_test.sur` (five
    headless tests); `examples/video-check`, now 10 checks, on the iOS simulator and the
    Android API 36 and 34 emulators; three clips read on macOS, one of them filmed sideways and
    turned by its file. There a small still took 8 to 14 ms once warm and an exact 1080p one 40
    to 75 ms.
  - Not verified: a phone; HDR and HEVC video; Android before 8.1 (another call is used); an
    Intel Mac (drawing a still passes its rectangle in another way there).
  - Not here: writing video.

- **A live camera (alterians S-13): `ui.camera()` and `ui.cameraPreview(cam)`.**
  - What it does: the back or front camera (`start(front:)`, `flip`), the flash (a torch while
    a clip records), JPEG photos (`takePhoto(path)`), and MP4 clips of H.264 and AAC, 720p
    where the camera has it (`startRecording(path, sound:)`, `stopRecording`). `state` is a
    signal: idle, starting, running, recording or failed (with why), which cameras there are,
    the preview's size, the seconds recorded.
  - The preview is a layer under the canvas, as a video is, so a shutter button or a
    half-transparent bar over it stays over it.
  - Android: the NDK's Camera2, reached through dlopen. The preview goes to an OpenGL texture,
    photos to an `AImageReader`, clips to a `MediaRecorder` fed from a surface.
  - iOS and macOS: `AVCaptureSession` with its preview layer, photo output and movie output.
  - In the background the camera is let go at once, not at the next timer turn (Android stops
    those there, and the camera stayed on). It is taken again when the app returns. A clip cut
    short by that is finished and handed to the next `stopRecording`.
  - A photo or a clip asked for is always answered, also when the camera is lost or a photo
    never comes (10 seconds).
  - Fixed on the way: a camera started, or a video loaded, before Android had made the app's
    window failed with a message about OpenGL. Both now wait for the window.
  - Verified 23 December 2026:
    - `tests/camera_test.sur`: six headless tests.
    - `examples/camera-check`, 7 checks (preview, photo, photo with flash, a 3-second clip with
      sound, the clip played back, the front camera, stop and start again) on the Android API
      36 and 34 emulators with their emulated cameras. The preview, the photo and the clip are
      upright in screenshots, and the system lists no camera client while the app is in the
      background.
  - Not verified:
    - **iOS and macOS capture has never run.** The simulator has no camera, and the Mac's was
      not opened. The code builds, its selectors exist in AVFoundation with the types used, and
      without a camera or permission the app says so and goes on.
    - a phone of either kind: real sensors, focus, the flash, sound in a clip by ear;
    - the picture of the front camera (its check only sees that it runs), and whether its
      preview, photos and clips are mirrored as people expect;
    - a phone held sideways: photos and clips are upright for a phone held upright only;
    - `seconds` of a clip is from the app's clock, up to 0.2 s off the file's length.

- **Video (alterians S-12): `ui.videoPlayer()` and `ui.video(player)`.**
  - What it is: a video player is the audio player with a picture. It has the same `load`
    (a file or an `https://` URL), `play`, `pause`, `seek`, `setRate`, `setVolume`, queue and
    `state`, plus `setLoop(on)` and the picture's size in `state` (`videoWidth`,
    `videoHeight`). `ui.video(player, fit:, radius:, poster:, onTap:)` shows it: cover,
    contain or fill, rounded corners, a poster or a background until it is loaded.
  - How it is drawn: on a layer under the canvas. The canvas paints a hole where the video is
    (`Canvas.hole`), so the picture shows through, and whatever is painted over it (a caption
    in a `stack`, buttons, the bar it scrolls under) stays on top. No frame passes through
    the program.
    - iOS and macOS: the player's `AVPlayerLayer` goes under the view's layer (`videolayer`).
    - Android: `MediaPlayer` plays into a `SurfaceTexture`, which `androidgl` draws after the
      screen, only where the screen's alpha is 0. This needs the OpenGL presenter, which is
      chosen when the window is made: call `ui.prepareVideo()` or make the first video player
      before `ui.run`. Otherwise the player fails with a message that says so. At most eight
      videos are loaded at once.
  - Why not through the canvas (measured 23 December 2026, Android API 36 emulator, a 1080p
    30 fps H.264 clip): turning a frame into canvas pixels took 8.5 to 16 ms at 1080 x 608
    (2.7 ms at 540 x 304, 1.3 ms at 360 x 202), and a picture of that size in the view tree
    cost about 11 ms more per frame, against the 16.7 ms a frame has. With the layer, the
    app's processor use while the clip plays was 4 to 8% of a core on the emulator. The same
    app on the iOS simulator used 28 to 39% of a core, where the simulator decodes the video
    inside the app's process.
  - Fixed on the way in the player (sound too): a seek in a video goes to the very place on
    Android 8 and later (the plain seek went to the key frame before, seconds away); a player
    asked to play that stays still is asked again after 1.5 s (Android's can stay paused when
    started while a seek is on its way).
  - The Android frame loop draws the window again on each refresh while a video on screen
    plays, without building or comparing the views on those frames.
  - Verified 23 December 2026:
    - `tests/video_test.sur`: three headless tests (a picture until it loads, then a hole
      with the caption and the rounded corners kept; the box follows a list and goes when
      scrolled out; a loop starts again).
    - `examples/video-check`, 8 checks: a 1080p clip fetched with `std.httpclient`, played
      from its file with its size and length, paused, sought to 4 s, looped; the same clip
      streamed over HTTPS; a file that is no video. All pass on the iOS simulator and on the
      Android API 36 and 34 emulators.
    - Screenshots of all three show the picture with rounded corners, the caption over it,
      and the video going under a bar when its list is scrolled. On the API 36 emulator the
      video also plays on in its place after the app went to the background and came back.
  - Not verified:
    - a phone, and so a frame rate: the emulator's graphics go through a pipe to the host,
      which says nothing of a phone's;
    - a feed of several videos playing at once;
    - macOS (it builds; nothing was run, so that no window or sound appears);
    - sound in step with the picture by ear (the platforms' players keep them in step);
    - a blurred or frosted view over a video (it would blur the hole, not the picture).

- **A recorder with a live level and pause (alterians S-10): `ui.audioRecorder()`.**
  - What it does: an `AudioRecorder` records into a `.wav` file (16-bit PCM, one channel, at
    22 050 Hz by default, as alterians' stories send) or an `.m4a` (AAC). It pauses and resumes
    in the same file. `stop` hands over the finished recording (path, seconds, `audio/wav` or
    `audio/mp4`) on the UI thread; `cancel` deletes it.
  - `state` is a signal: idle, recording, paused, stopping or failed (with why), the seconds
    recorded, and a level from 0 to 1 about twenty times a second. The level is a peak mapped
    from -50 dB to full scale, as alterians' waveform does.
  - iOS and macOS: `AVAudioRecorder` with its meters. On iOS the session records and plays
    through the speaker.
  - Android `.wav`: `AudioRecord` is read on a thread of the recorder's own. The samples go
    straight into the file, and its header is written at the end. The level comes from the
    samples.
  - Android `.m4a`: `MediaRecorder` and its `getMaxAmplitude`, with `pause`/`resume` (API 24).
  - `levelOfPeak`, `levelOfDecibels`, `peakOf` and `wavHeader` are public for apps that draw
    or write their own.
  - Verified 23 December 2026:
    - `tests/recorder_test.sur`: four headless tests. They cover levels twenty times a second,
      pause, resume, stop, failures, nothing recorded, M4A, the level scale, the WAV header and
      the peak of real samples.
    - `examples/record-check` passes 6/6 on the Android API 36 and 34 emulators, with no JNI
      errors. It records a WAV with a pause and checks the time, the header, and the file's
      length against the time recorded (2.9 s and 3.2 s takes). The WAV plays back through
      `audioPlayer` with the same length. An M4A recorded with a pause plays back at
      1.86 s/1.90 s and 1.93 s/1.95 s. A cancelled recording leaves no file.
  - Not verified:
    - a level from real sound on a device: the emulators run without audio, so their
      microphone gives silence;
    - recording on iOS or macOS: it builds for the simulator, but running it would make
      macOS ask for the Mac's microphone;
    - a phone;
    - an upload that plays in the Kotlin build.

- **An audio player for streams and files (alterians S-09): `ui.audioPlayer()`.** An
  `AudioPlayer` loads a file path or an `https://` URL, or a queue that goes on by itself. It
  plays, pauses, seeks, skips, changes speed (0.5 to 2, the pitch kept) and volume. Its
  `state` is a signal the UI reads: loading, playing, paused, buffering, ended or failed (with
  the reason), the position and the length, and whether it is a live stream. `nowPlaying(title,
  artist:)` shows it on the lock screen and in the Control Centre of iOS and macOS, and their
  buttons (play, pause, next, previous, a position dragged) work the player. No Swift, Kotlin
  or Java: a timer on the UI thread reads the platform's player a few times a second.
  - iOS and macOS use `AVPlayer`. On iOS the audio session is set to playback, so the silent
    switch does not mute it, and a call pauses it.
  - Android uses `MediaPlayer`, prepared on a thread of its own, so that a stream that cannot
    play is an error and not a wait without end. That thread first asks the server for one
    byte, because MediaPlayer keeps trying again on an HTTP error and gives up only after
    about 50 seconds; now a 404 fails in under 3 seconds. The player asks for audio focus and
    pauses when a call starts (the phone's mode is read, since a focus listener is Java code).
    "Buffering" is a playing position that stands still for 0.6 s.
  - Verified 23 December 2026:
    - `tests/audio_test.sur`: four headless tests of the queue, the ends, failures, limits,
      seeks and the lock-screen buttons.
    - `examples/audio-check` (15 checks against the platform's player): files it writes, a
      file that is not sound, a missing file, a 6-minute MP3 over HTTPS with a seek to 200 s,
      an HTTPS 404, a redirect to a 403, a live radio stream, a queue, the lock screen's
      pause, closing a player while it loads, speed 2, pause holding the position.
    - All 15 pass on the iOS simulator and on the Android API 36 emulator, with no JNI
      errors. The API 34 emulator passed the 14 checks that came before the lock-screen one.
  - The gallery has an "Audio" screen: a 6-minute MP3 over HTTPS with a position slider,
    ±15 s, play/pause and three speeds. It compiles; nobody has looked at it on a screen.
  - Not verified: a phone; a real call; the lock screen as it looks (the buttons were tried
    only through the same slot they use); macOS run by hand (it builds; the check app was not
    run, so that no window or sound appears); playing on in the background.

- **Mixed directions in rich text (W10, WP-22): bidi across the spans of `richText`.** A
  rich text with right-to-left characters, or in views laid out from the right, is put in
  order line by line: the spans are joined into paragraphs, the bidi algorithm gives each
  character its level, and once the words are broken into lines each line's words (and the
  spaces between them, which may go apart from their word) are drawn in the bidi order. An
  Arabic paragraph, or any rich text in an app written from the right, lines up on the right.
  Links are tapped where they are drawn. Text from left to right in views from the left is
  laid out as before. Verified headless 22 December 2026 (`tests/richbidi_test.sur`, four tests,
  all failing with the reordering taken out); builds for macOS, iOS and Android; the benchmark
  gate passes. Not verified: a word holding both directions with no space between them is
  ordered inside by the shaper but placed as a whole by its first strong letter; a line's
  direction is its paragraph's, not its own; nothing was looked at on a device.

- **Indic scripts, part 1 (W10, WP-22): Devanagari shaped as HarfBuzz shapes it.**
  `src/indic.sur` is an Indic shaper after HarfBuzz's: text is cut into syllables by HarfBuzz's
  grammar (broken ones get a dotted circle), the base consonant is found from the font's own
  forms, reph, half, below and post-base forms are marked, pre-base matras and the reph are
  moved, and the font's `dev2` (or `deva`) features run syllable by syllable (`shape.sur`
  learned to keep a lookup inside a syllable). Zero width joiners and non-joiners keep their
  meaning and draw nothing. The system's fonts now include Devanagari (Kohinoor on macOS and
  iOS, Noto Sans Devanagari on Android and Linux), and fallback fonts are mapped, not read
  into memory. Verified headless 22 December 2026: 120 texts (conjuncts, reph, matras, nukta,
  joiners, broken clusters, sentences) give HarfBuzz 15.2.0's glyphs and positions exactly in
  Noto Sans Devanagari Regular and Bold (`tests/indic_test.sur`, data from
  `tools/devanagari/make.py`; the fonts are in `fonts/`, OFL), and in Apple's Kohinoor on this
  Mac (checked once, not in the suite); Hindi text measured through `systemText` on macOS; builds
  for macOS, iOS and Android; the benchmark gate passes. Not verified: the iOS path of
  Kohinoor is a guess; Android's Devanagari font is variable and is read at its default
  weight; nothing was looked at on a device or by a Hindi reader. Bengali, Tamil and the
  other Indic scripts are not shaped yet.

- **Languages, part 3d (W9, WP-22): the caret in multi-line right-to-left text.** In a
  multi-line field each line is placed as a text of its own: it starts at the right when it is
  written from the right (or the views are), and its carets go by the bidi order
  (`paint.lineCaretAt`). Taps, the caret's place for an input method, the selection and the
  composing underline follow; up and down keep to the place on screen; the left and right
  arrows move along a line the way they point and, past its end on screen, go on to the next
  or the last line. Verified headless 22 December 2026 (two more tests in
  `tests/caret_test.sur`); builds for macOS, iOS and Android; the benchmark gate passes. Not
  verified: a line takes its direction from its own first letter, not from its paragraph, so a
  wrapped line of an Arabic paragraph that starts with English lines up on the left; nothing was
  typed by hand or looked at on a device.

- **Languages, part 3c (W9, WP-22): sideways rows and menus from the right.** Laid out from the
  right, `hscroll` and the lazy `hlist` start at the right end of their content and scroll on
  as the content moves right: a finger, a sideways wheel, a fling and the edge of a drag all go
  that way, while the scroll offset an app reads (`scrollOf`) still counts from the start.
  `node.acrossShift` turns it into how far the content is drawn moved, in painting, hit testing,
  damage, accessibility and heroes; scrolling to a child counts from the right. A menu (a
  dropdown, `menuButton`, a context menu) lines up with the right edge of what opened it, or
  opens to the left of the finger. Verified headless 22 December 2026 (three more tests in
  `tests/mirror_test.sur`; the menu test fails with the change taken out); builds for macOS,
  iOS and Android; the benchmark gate passes. Not verified: snapping rows (`snap`) from the
  right were not tested; nothing was looked at by eye or on a device.

- **Languages, part 3b (W9, WP-22): the caret in right-to-left text, and helpdesk-mobile in
  three languages.** In a one-line field whose text has right-to-left characters, the caret
  goes by the bidi order (`font.Typeface.carets`: before a character is its leading edge,
  after the last its trailing edge), the text starts at the right of the field when it fits,
  a tap puts the caret at the nearest of those places, and the left and right arrows move it
  the way they point on screen (word by word, the other way in a right-to-left paragraph). A
  selection is drawn from one caret to the other, so in mixed directions it covers the span
  between rather than the characters picked. `ui.resetLanguages()` forgets texts and the
  chosen language (for tests). The gallery's System screen switches the gallery to English or
  Arabic and shows a date, money and a number as the language writes them.
  `examples/helpdesk-mobile` has its words in `assets/texts/` in English, Indonesian and Arabic,
  counts its conversations with plurals, and uses a chevron icon that turns in Arabic.
  Verified headless 22 December 2026 (`tests/caret_test.sur`, four tests; two in
  helpdesk-mobile's `tests/languages_test.sur`); builds for macOS, iOS and Android; the Android
  APK of helpdesk-mobile holds the three files, and `suraes app` refused it with one key taken
  out. Not verified: multi-line fields still place the caret from the left; no field was typed
  in Arabic by hand; the Arabic texts were written without a native reader; the app was not run
  on any phone in any language.

- **Languages, part 3a (W9, WP-22): layout from the right.** When the language is written from
  the right (Arabic, Hebrew, Persian, Urdu and others), one flag (`node.fromRight`, set by the
  screen from `locale().rtl`) makes layout place every child where its mirror image would be:
  rows start at the right, padding, gaps and corners swap sides, columns hug the right, a
  split's sidebar is on the right, pinned children and badges move across. Text starts at the
  right of its box (an English text too), the arrows that point a way turn round
  (`chevron_left` and `chevron_right`, back and forward, first and last page), progress bars
  fill from the right, a switch's knob is on at the left with its label to its right, a
  checkbox stands at the right of its label, sliders run from the right (by finger and by the
  arrow keys, which move as they look), and rows with `swipeActions` open toward the right. The
  calendars are mirrored with the rest. Not mirrored yet: rows that scroll sideways
  (`hscroll`, `hlist`), menus and popups (placed where they are asked), what an app draws in
  `drawing`, and the caret in fields. Verified headless 22 December 2026
  (`tests/mirror_test.sur`, five tests); builds for macOS, iOS and Android. Not verified: no
  screen was looked at mirrored (the gallery in Arabic, by eye or by a native reader), on any
  device or on this Mac.

- **Languages, part 2 (W9, WP-22): numbers, money, dates, times, the week's first day.**
  `ui.formatNumber(x, decimals:)`, `ui.formatMoney(amount, currency)`, `ui.formatDate(day,
  style:)` ("long", "short", "month"), `ui.formatTime("HH:MM")` and `ui.firstWeekday()`
  (`formats.sur`) write them as the user's language and region do: the marks of numbers
  (Spanish groups from five digits, Indian groups in English in India, Arabic-Indic digits in
  Arabic outside the Maghreb), where the money symbol goes, the order of a date's parts and the
  names of months, twelve or twenty-four hours. The tables are copied by hand from CLDR for
  English, Indonesian, Malay, Arabic, Spanish, French, German, Portuguese, Japanese, Chinese and
  Korean; other languages are written as English is. `tn` writes `{n}` the same way. The
  calendars of `dateField`, `dateRangeField` and `calendar` start the week on the region's
  first day (Sunday in the United States and Indonesia, Saturday in Egypt, Monday with no
  region) and name the month, the weekdays and the days in the language; the fields show the
  day picked as the language writes it, not as "YYYY-MM-DD". The system's language is now
  read when the app starts rather than on the first question, so that tests are English with
  no region on any machine. Verified headless 22 December 2026 (`tests/formats_test.sur`, five
  tests; one more in `tests/pickers_test.sur`); builds for macOS, iOS and Android. Not verified:
  the tables were not checked against CLDR's data or ICU's output by a program, only by reading;
  rupiah are shown without cents (CLDR's cash digits), while ICU shows two; Arabic money and
  dates have no marks of direction beyond those in the short date; no screen was looked at in
  any of these languages.

- **Languages, part 1 (W9, WP-22): the system's language and texts by language.**
  `ui.locale()` gives the language and region in use (`tag`, `language`, `region`, `rtl`),
  `ui.languages()` the user's languages in order, and `ui.setLanguage(tag)` lets an app choose
  one ("" goes back to the system's). They come from `NSLocale` on iOS and macOS (read again
  when the system says the locale changed) and from the configuration's `LocaleList` on
  Android (read again with the other settings). A change builds, lays out and paints every
  view again. `ui.t(key, args)` and `ui.tn(key, n, args)` give an app's texts from
  `assets/texts/<tag>.txt` (lines `key = text`, `{name}` filled from `args`, plural forms as
  `key.one`, `key.few`, `key.other` and the rest), in the first of the user's languages that has
  a file, else the base language (English), else the key itself; `ui.useTexts(tag, content)`
  gives them from code. Plurals follow CLDR's rules for whole numbers, written by hand for
  English, Indonesian and the other languages with one form, Arabic, Hebrew, Russian,
  Ukrainian, Polish, Czech, Slovak, French, Portuguese, Hindi and others like them. `suraes app`
  refuses to package an app when a texts file lacks a key that `en.txt` (or the first file) has,
  and names each missing key. Verified headless 22 December 2026 (`tests/i18n_test.sur`, six
  tests; one more in `tools/app`); builds for macOS, iOS and Android; on this Mac a program read
  en-ID with id-ID after it. Not verified: no language was changed while an app ran, on any
  device or on this Mac; the plural rules were not generated from CLDR's data, and were checked
  by the tests only for English, Indonesian, Japanese, Arabic, Russian, Polish, Czech and French; nothing is
  mirrored yet for right-to-left languages.

- **Recording sound (W8).** `ui.startRecording(path = "")` records from the microphone into an
  `.m4a` file (AAC, one channel, 44.1 kHz; by default in the app's cache folder) and returns
  its path; `ui.stopRecording()` finishes it. `AVAudioRecorder` (on iOS after setting the audio
  session to play and record), Android's `MediaRecorder`. It needs the `microphone` permission.
  Verified headless 22 December 2026 (one more test in `tests/services_test.sur`); builds for
  iOS and Android. Not verified: nothing was recorded on any device or on this Mac.
- **Phone services, part 3 (W8): speech, sound, motion, orientation.** `ui.speak(text,
  language:, now:)` and `stopSpeaking()` (`AVSpeechSynthesizer`; Android's `TextToSpeech`, made
  with no listener: what is said while the engine starts is tried again for five seconds),
  `ui.playSound(path)` and `stopSound()` (`AVAudioPlayer`; `MediaPlayer`; files only, not
  Android assets), `ui.motion()` and `stopMotion()` (the accelerometer in g as iOS gives it,
  read when asked: CoreMotion with no handler; the NDK's `ASensorManager` queue on the main
  looper, drained to its newest event; none on a Mac), and `ui.lockOrientation("portrait" |
  "landscape" | "any")` (our iOS view controller's supported orientations;
  `Activity.setRequestedOrientation`). None needs a permission. The gallery's System screen
  reads aloud, locks portrait and shows the tilt. Verified headless 22 December 2026 (one more
  test in `tests/services_test.sur`); builds for macOS, iOS and Android. Not verified: no
  sound was made and no sensor read anywhere (this Mac has no accelerometer, and nothing was
  read aloud on it); on Android a queue with no callback is assumed to keep its events until
  they are read.
- **Phone services, part 2 (W8, WP-14): files and saved passwords.** `ui.pickFile(types) { path
  -> }` and `ui.saveFile(name, bytes) { at -> }` (`files.sur`): on iOS through
  `UIDocumentPickerViewController` (a copy in the app's folders when opening; the file written
  to the app's temporary folder and exported when saving), on macOS through `NSOpenPanel` and
  `NSSavePanel`; on Android both answer "" for now (the system's pickers answer through an
  activity result, which a NativeActivity never gets). `field(autofill:)` says what a field
  holds ("username", "password", the default for a password field, "newPassword",
  "oneTimeCode", "email", "name", "phone", "address", "postalCode"): the hidden iOS input gives
  UIKit's `UITextContentType…` constant, Android's hidden `EditText` its autofill hint.
  `helpdesk-mobile`'s sign-in marks its email as the username. Verified headless 22 December
  2026 (two more tests in `tests/services_test.sur`); builds for macOS, iOS and Android.
  Not verified: no panel or picker was opened (they need a person), and no password was
  offered or saved on a phone; with one hidden input, iOS fills the field that has the focus,
  not both at once.
- **Phone services, part 1 (W8, WP-14).** `ui.deviceInfo()` (platform, model, system version,
  the app's version and build), `ui.battery()` (level and charging), `ui.network()` (online,
  and over wifi, cellular, ethernet or other) with `ui.networkChanges()`, `ui.keepScreenOn(on)`,
  `ui.statusBarStyle("light" | "dark" | "auto")` and `ui.requestReview()`, in the new
  `services.sur`. iOS and macOS: `UIDevice`, `NSBundle`, `sysctlbyname`, `NWPathMonitor` on the
  main queue (a change builds the views again and wakes the frame loop, through
  `host.systemChanged`), IOKit's power sources and a no-display-sleep assertion, a root view
  controller of ours for the status bar's style, `SKStoreReviewController`. Android: system
  properties, `PackageManager`, `BatteryManager`, `ConnectivityManager` (asked on each call; it
  needs `ACCESS_NETWORK_STATE` in `[app] permissions`, and says "unknown" without it),
  `ANativeActivity_setWindowFlags`, the bars' icons, and the Play Store page (Play's in-app
  review needs Java). With `device.recordOnly()` each answers with fakes
  (`services.fakeNetwork`, `fakeBattery`) and notes what it would do. The gallery has a
  System screen. Verified headless 22 December 2026 (`tests/services_test.sur`, 5 tests), and
  on this Mac by a small program: the model, system version and battery level were read, and
  `NWPathMonitor` answered "online over wifi" once the main run loop ran. Builds for macOS, iOS
  and Android. Not verified: anything on a phone, a simulator or an emulator; keepScreenOn and
  requestReview were not called for real anywhere; Android does not tell of network changes
  (`networkChanges()` stays 0 there).
- **The keyboard everywhere, and shortcuts (WP-21, part B; WP-21 is written).** `Ui.key(name,
  mods)` takes a hardware keyboard's keys on all three platforms (a Mac's `keyDown:`, an iPad
  keyboard's `pressesBegan:` with `UIKey`, Android's key events; names and modifiers in
  `keys.sur`). Tab and Shift-Tab go through every control, not only fields, with an accent ring
  round the one the keyboard is on (a click or a touch takes the ring away); Space and Return
  press it; the arrows move within its row or column (the segments of `segmented`, a set of
  radios) or change a slider (`Node.onAdjust`); Escape closes a menu or a dialog, or goes back;
  without a ring the arrows, the page keys, Home and End scroll. `ui.shortcut("cmd+s") { }` is a
  node that takes no room: the dialog on top's shortcuts win, and with Command, Ctrl or Option
  they work while a field is typed in ("cmd" is Ctrl on Android). Form errors are said by the
  screen reader when they come, and the app bar's back arrow is read as "Back". The gallery's
  Pointer screen has a shortcut and says how to go without a mouse. Verified headless 22
  December 2026 (`tests/keyboard_test.sur`, 9 tests, one of them a gallery-shaped app used with
  keys alone; one more in `tests/menus_test.sur`); builds for macOS, iOS and Android; frames
  and paint benchmarks within the gate. Not verified: keys typed on a real Mac, iPad or
  Android keyboard, or the gallery by hand without a mouse. While a field is typed in on an
  iPad, only Tab leaves it (other keys go to the field).
- **Size.** WP-21 (gradients, blur and frosted glass, the wheel picker and day ranges, moving
  lists, less motion, the pointer, spoken words, shortcuts and the keyboard) makes the todo
  example's macOS library 6,091,488 bytes, 5.8% more than the 5,759,664 of the baseline.
- **The mouse pointer, and words said aloud (WP-21, part B).** On a Mac the control under the
  pointer shows it (a lighter shade than a press), the pointer takes the shape of what it is
  over (a hand on what a click presses, an I-beam on fields, an open hand on what is dragged,
  or a view's own with `ui.pointer(child, shape)`), `ui.hoverable(child) { inside -> }` hears it
  come and go, and a tooltip opens when the pointer rests on its control for 0.6 seconds and
  stays while it does (`Ui.hover(x, y)`, `Ui.cursor()`; an `NSTrackingArea` and `NSCursor`).
  `ui.announce(text)` has VoiceOver or TalkBack say something now
  (`UIAccessibilityPostNotification`, `NSAccessibilityAnnouncementRequested`,
  `View.announceForAccessibility`), and snackbars and toasts are said as they come. The
  gallery has a Pointer screen. Verified headless 22 December 2026 (`tests/hover_test.sur`, 4
  tests; one more each in `tests/device_test.sur` and `tests/menus_test.sur`); builds for
  macOS, iOS and Android. Not verified: the cursor and the spoken words on a real Mac, phone,
  simulator or emulator. Not done: the iPad pointer (`UIPointerInteraction`) and Android mouse
  hover and pointer icons; `announceForAccessibility` is deprecated from Android 16 (it still
  speaks).
- **Less motion when the system asks (WP-21, part B).** `ui.reduceMotion()` says whether Reduce
  Motion is on (iOS: `UIAccessibilityIsReduceMotionEnabled` and its notification; macOS:
  `accessibilityDisplayShouldReduceMotion`, read at launch, on a change of appearance and on
  the workspace's display-options notification; Android: `animator_duration_scale` is 0, read
  with the configuration). It is part of the theme, so views are built again when it changes.
  Then a view that appears or goes only fades, `animateChanges` jumps (new rows still fade), a
  pushed screen fades in over the one under it, dialogs, sheets, drawers and menus fade
  without moving, and skeletons stop shimmering (and ask for no frames). The dev host carries
  it in bit 1 of its answer (the text scale moved up a bit). Verified headless 22 December
  2026 (`tests/reducemotion_test.sur`, 5 tests); the gallery builds for macOS, iOS and
  Android. Not verified: the three system settings themselves, on a phone, a simulator, an
  emulator or a Mac by hand.
- **Lists that move smoothly (WP-21, part A).** `ui.animateChanges(container, time)` follows the
  children with a `key`: one whose place changed slides from where it was (caught halfway, from
  where it shows, with no jump), a new one fades in, and one taken out fades out where it was,
  taking no taps, while the container stays. In a lazy list only moves show (rows come and go
  as it scrolls); nothing moves when the window changes size, or in a `reorderableList` while a
  row is dragged. Repainting during the slide matches a full repaint. The gallery's Pickers
  screen shuffles a list. Verified headless 22 December 2026 (`tests/motion_test.sur`, 6
  tests). Not verified: on a phone, a simulator, an emulator or by hand.

- **A wheel picker and a range of days (WP-21, part A).** `ui.wheelPicker(options, selected,
  rows, itemHeight)` turns up and down under a band in the middle and comes to rest with a row in
  it (a drag held still, a fling that goes on, a mouse wheel that stops, a tap on a row), never
  past either end; the rows fade above and below the band. Snapping lists now work up and down
  as well as across (`startSnap` with the stride `itemHeight + gap`). `ui.dateRangeField(from,
  to, earliest, latest)` opens the month: the first tap is the first day, the second the last
  (an earlier day starts again), across months; the days between show in the new `accentTint`
  role, and a screen reader says "first day", "last day", "in the range". `dateField` gains
  `earliest` and `latest` too: a day outside them is read as "not available" and cannot be
  tapped, and with nothing picked the calendar opens at the first month allowed. **Changed:**
  `earliest` and `latest` come before `label` in `dateField`; a call that names its arguments is
  unchanged. The gallery example has a Pickers screen. Verified headless 22 December 2026
  (`tests/wheel_test.sur`, 7 tests; 3 more in `tests/pickers_test.sur`). Not verified: on a
  phone, a simulator, an emulator or by hand; the wheel's feel next to iOS's own, and a screen
  reader turning it (it offers its rows as buttons, not as one adjustable control).

- **Gradients, clipping, blur and frosted glass (WP-21, part A).** `ui.linearGradient(colors,
  angle, stops)` and `ui.radialGradient(colors, centerX, centerY, radius, stops)` give
  `column` and `row` gradients of any number of colours, at an angle (as in CSS) or round; the
  old `ui.gradient(from, to, across)` reads as before. Each pixel looks its colour up in a table
  of 256 made once, mixed premultiplied, so a fade to a see-through colour shows no grey.
  `ui.clip(child, radius, oval)` cuts a view to rounded corners or an oval with a smooth edge,
  and touches outside the shape do not reach it. `ui.blurred(child, radius)` blurs a view (three
  box blurs each way, about a Gaussian); a change inside it repaints all of it and its spread.
  `ui.frosted(child, radius, tint, corner, border)` blurs what is under it: any damage that
  touches it grows to its whole box, so the blur never comes out different at the edge of what
  was painted, and a list sliding under it still slides (on Android the platform's own scroll
  layer is not used under it). A wide blur works on a copy 2 to 8 times smaller, scaled back up
  bilinearly: a frosted bar of 390 x 90 points at 3x over a scrolling list costs 2.4 ms a frame,
  median (`frames_frosted_scroll` in `ui/bench`; the box blur at full size cost 33 ms). The
  gallery example has an Effects screen. Library: todo's macOS object 5,759,664 to 5,929,704
  bytes (+2.95%), for these and the work since the baseline. Verified headless 22 December 2026
  (`tests/effects_test.sur`, 14 tests: pixels, shapes, touches, damage against a full repaint,
  at 1x and 3x). Not verified: on a phone, a simulator or an emulator, or by hand on a Mac; the
  look of the blur next to iOS's own materials.

- **Review fixes (22 December 2026).** A minimized macOS window now counts as `"background"`
  (no frames, no timer) and coming back from the Dock says `"active"` or `"inactive"` as the
  application is; the executable folder that `ui.asset` uses on macOS and iOS is found by one
  function that frees its buffers (the two copies leaked 4 KB each call); the mobile CI
  workflow is skipped, not failed, until `SURAES_COMPILER_URL` and `SURAES_COMPILER_SHA256`
  are set, and now passes them to the job. Verified: 42 test files (451 tests), the packager's
  37, and `helpdesk-mobile` built for the iOS simulator and Android. Not verified: minimizing
  by hand, and the workflow on GitHub (Actions are blocked by billing).
- **Packager: Play signing passwords.** The files that hand the keystore and key passwords to
  `jarsigner` are now created empty with mode 600 before the password is written, not narrowed
  after it (they could be read by another user for a moment). Verified with a small program
  that the file ends 600 with the text in it, and the packager's tests pass. Not verified:
  `signAab` itself, which needs `bundletool`.

- **Life cycle and resizing (WP-13).** `ui.onLifecycle { state -> }` (a node, like
  `interceptBack`: put it in the tree while it is needed) hears `"active"`, `"inactive"` and
  `"background"`; `ui.lifecycleState()` says where the app is. iOS calls it from the scene delegate's
  active/background callbacks, macOS from the application's (active, resign active, hide),
  Android from `onStart`, `onPause` and `onStop`;
  no frame is drawn and no timer runs while the app is in the back. Android's manifest now keeps
  the activity through `smallestScreenSize|screenLayout|density|layoutDirection|locale|keyboard|navigation`
  as well as theme and text size, so a split screen, fold, resize or density change restarts
  nothing. `Ui.onKeepState { … }` / `Ui.onRestoreState { … }` keep the app's own state beside
  the navigator's screens in `stateText`, separated by `\n--suraes-ui--\n`; `Ui.lifecycle`
  marks the next frame whole. Verified headless 22 December 2026: resize 390 → 320 → 844 keeps
  focus, caret, scrolled row and open sheet; the scrolled layer scales with density; a
  gallery-like page fits 320 to 1,200 points; listener order and background frames as above.
  Not verified: on a phone, a simulator or an emulator (device runs wait for the owner), Android's
  "Don't keep activities", dragging an iOS window edge, and the macOS states by hand.
- **macOS: `app macos`.** `app macos [run] [--release] [--dmg] [--identity NAME]
  [--keychain-profile PROFILE]` builds a universal `.app` in `build/app/macos/<Name>.app`:
  `aarch64-macos` and `x86_64-macos` joined with `lipo`, an AppKit `Info.plist` (the same usage
  keys as iOS, `LSMinimumSystemVersion` 11.0), the icon through `sips` and `iconutil` into
  `<Name>.icns`, and the project's `assets/` in `Contents/Resources` — which is where
  `ui.asset` and `useFont` read them when the program is inside a bundle; a plain desktop build
  still reads `./assets`. Signing is the first Developer ID Application certificate in the
  keychain, or `--identity` / `SURAES_MACOS_IDENTITY`; a Developer ID also gets the hardened
  runtime and a timestamp, and with no certificate the build signs ad hoc and says that
  `spctl` will reject it. `--dmg` writes `<Name>.dmg` (the app and a link to `/Applications`,
  checked with `hdiutil verify`) and `--keychain-profile` notarizes and staples the app and the
  image with the password in a Keychain profile, never on the command line. Verified 22
  December 2026: universal binary, `plutil -lint` OK, an app launched with `/` as its folder
  read `assets/images/note.txt` from `Contents/Resources`, `hdiutil verify` OK. Not verified:
  Developer ID signing, notarization, stapling, and opening the app on a Mac that never had
  Suraes (no Apple account here); the disk image is made with `hdiutil makehybrid` + `convert`
  because `hdiutil create` cannot mount its image in this sandbox.

- **Docs corrected (WP-05):** `ui/README.md`, `ui/tools/app/README.md` and `ui/CHANGELOG.md` no longer claim reload is "well under a second" or that the APK is 2.2 MB; both give measured figures (todo example: 8.1 s median hot reload, 6.26 MB debug APK, 22 December 2026; `docs/multiplatform/benchmarks.md` explains how to repeat every measurement). `ui/ROADMAP.md` drops the Compose "23 MB" figure (JetBrains: about 9 MB, May 2025) and old Compose/React Native versions, lists what is actually missing instead, and says how far the widget waves have really been tried. `ui/bench` now asks for Suraes 0.7 so `sh run.sh` works without `SURAES_ALLOW_NEWER` (verified). Not checked: anything on a phone.

- **Fixed: files in `assets/` never reached a phone.** The packager (`tools/app`) now copies the
  project's `assets/` into the iOS app, the APK and the AAB (hidden files left out; a symbolic
  link or a name the bundle uses itself is an error), so `ui.asset` and `useFont` find them.
  Checked by building an app with nested files, a name with a space and a 5 MB file, and
  comparing the bytes in the `.app` and the APK; not run on a simulator or an emulator, and
  the AAB was not built (no `bundletool` here).
- **Fixed: back would leave the app on Android 16.** An app that targets API 36 is not sent the
  back key there; the manifest now opts out of that (`enableOnBackInvokedCallback="false"`), so
  back closes the keyboard, a dialog or a screen first again. Not yet seen on an Android 16
  emulator.
- **The basics (W6)**, found missing next to Flutter, Compose Multiplatform and React Native
  (see ROADMAP.md). `text` takes `align`, `maxLines` (cut with an ellipsis, never inside a
  character; a screen reader still reads all of it), `lineHeight`, `italic`, `underline` and
  `strike`; `span` takes `italic`, and `markdownView` shows emphasis. The italic is the upright
  font leaning 12 degrees, not the font's own italic. `field` takes `autofocus`, `ref` (`fieldRef`: `focus`,
  `selectAll`, `blur`), `onFocus`, `maxLength`, `filter` (shapes the text on each edit and keeps
  the caret in place) and `enabled`; a "next" return key without an `onSubmit`, and Tab on a Mac,
  go to the next field. `scroll` and `list` take `ref` (`scrollRef`: `to`, `toStart`, `toEnd`,
  `toItem`, exact also in a list whose rows size themselves) and `onScroll`. `adaptive` builds a
  view for the width it gets. `interceptBack` lets a screen ask before it is left. `after` and
  `every` are timers; a hot reload stops the old code's. Checked with headless tests and
  builds for iOS and Android, not yet run on a phone, a simulator or an emulator (the Android
  keyboard with `maxLength` and `filter` above all).
- **Selecting text and dragging sheets (W7, first part).** A long press or a double tap in a
  `field` or a `selectableText` selects a word; the finger, or one of the two grips, takes more;
  a menu over it cuts, copies, pastes and selects all (an empty field pastes, a password is
  never copied). Until now a field on a phone had no way to paste. On a Mac the mouse selects,
  and a right click opens the menu, a `contextMenu`'s too. `selectableText` is now a text to
  select from, not a button that copies all of it (right-to-left texts still are). `field`
  takes `readOnly`. A `sheet` follows the finger: down closes it, and with `stops=[0.4, 0.9]`
  it rests at those parts of the screen's height, its list scrolling once it is at its tallest;
  its handle does the same for screen readers. Checked with headless tests and builds, not yet
  on a phone, a simulator or an emulator, nor by hand on a Mac.
- **The app's own fonts, and drag and drop (W7, second part).** `useFont("Lora", files)` adds a
  font from the app's `.ttf` or `.otf` files (PostScript outlines are read now too): each file
  says its weight and whether it is an italic, a variable font has every weight in one, a
  missing bold is thickened, a missing italic leaned, and letters it lacks come from the
  system. `text`, `span`, `textStyle` and a drawing's `Pen` take `font` ("mono", "serif" and
  "system" are always there), `weight` (100 to 900) and `letterSpacing`; `defaultFont` sets the
  font of the whole app. `markdownView` shows code in the monospaced font. `dragSource` and
  `dropTarget` drag a view onto another: held to lift (a mouse at once), it follows the finger,
  the place that takes it is outlined, edges scroll down and across, and it slides back when
  nothing takes it; a screen reader does it with two activations. `TextEngine`'s `measure` and
  `draw` take a look (`fonts.look`) where they took bold. Checked with headless tests and
  builds, not yet on a phone, a simulator or an emulator, nor by hand on a Mac; the `.otf`
  reader was checked with macOS's STIX fonts only.
- Fixed: the caret of a field did not move when a space was typed, until the next letter.
- Fixed: a screen reader's activate did nothing on a dropdown, a menu button, a date or time
  field and what they open.
- Fixed: a toast on screen could leave a trace when the content under it scrolled.
- Fixed: a rich text whose spans changed only their look (a colour, bold) with the same words
  was not painted again.
- **Pictures and emoji**: colour emoji, drawn from the system's emoji font (Apple Color
  Emoji on iOS and macOS, Noto Color Emoji on Android and Linux), mapped from disk rather
  than read into memory; each sequence is one picture when the font has it (skin tones,
  flags, keycaps, professions, families joined by zero width joiners), its parts side by
  side when not. WebP: lossy, lossless, with alpha, animated; the pixels are libwebp's own,
  checked against `dwebp` and libwebp's animation decoder. GIF: animated, with transparency,
  interlacing and every kind of disposal. SVG: shapes and paths, groups, `use`, transforms,
  viewBox, fills and strokes (caps, joins, miter limits, dashes), linear and radial
  gradients, opacity and a `<style>` sheet; drawn at 3 pixels a point. A JPEG photo is turned
  upright as its EXIF orientation says. Animated images play in the `image` view (and
  repaint only when their frame changes). `Image` has `frames`, `delays`, `loops`,
  `frameAt(t)` and `density`.
- **Finishing touches**: `skeleton` shimmers (a light sweeping over every placeholder of
  the screen together; `shimmer=false` keeps it still). `colorMixer` picks any colour (a
  saturation and brightness square over a hue bar, the code beside it), with `hsvOf` and
  `hexOfHsv`. `drawerSwipe` lets a swipe in from the left edge open a drawer (the edge goes
  back a screen where the navigator can). `reorderableList` scrolls the scroll view it is in
  when a row is dragged near its top or bottom, and a screen reader moves rows with the
  handles ("Reorder row 3": activate to pick up, then "Move here" on another). `lineChart`
  and `barChart` take `picked` and `onPick`: a finger reads them, with a line down and a box
  of values. `list(headers:)` pins section headers in a lazy list, built even when far above
  the view. A `carousel` or `pages` snaps after a trackpad or wheel scroll too. Not run on a
  device yet: the drawer swipe and the screen-reader moves.
- **Views apps are made of (W5)**: `chatView` and `ChatMessage` (bubbles, the user's own on
  the right, names over the first of a run, a line for each day; it opens at the newest
  message and stays there as messages come, unless scrolled up), `chatComposer` (a field up
  to five lines and a send button; sends the trimmed text), `kanban` with `KanbanCard`,
  `KanbanColumn`, `KanbanDrag` and `KanbanMove` (cards dragged within and between columns,
  the column under the card lit; `kanbanMoved` applies a move), `countdown` (time left,
  ticking each second, `onDone` once at zero; `nowSeconds()`). A scroll view with style "end"
  keeps to its end; a row or column with style "fit" is only as wide as what is in it.
- **Views for finding your way (W5)**: `calendar` (a month, today, the picked day, dots on
  days with events, arrows with `onMonth`), `timeline` (steps done, current and to come),
  `treeView` and `TreeItem` (folders that open, `toggled` for the open ones), `pagination`
  (first, last and the pages round the current one), `breadcrumbs`, `avatarGroup` (faces
  overlapping, "+3").
- **Inputs (W5)**: `rating` (tap or slide along the stars) and `stars` (shows a score, halves
  too); `pinField`, a code in boxes (digits only with the number keyboard, dots with
  `secure`, `onComplete` once full); `tagsField`, tags typed into one box (a comma or return
  makes a tag, its cross takes it away); `signaturePad`, strokes drawn with a finger. A
  `chip` without `onTap` now keeps its cross inside it in a `wrap` (it took the whole width).
- **Right-to-left text and Arabic shaping**: the Unicode Bidirectional Algorithm (module
  `bidi`: explicit embeddings, isolates, numbers, paired brackets, line-end whitespace; it
  passes all 91,707 cases of Unicode's BidiCharacterTest), lines drawn in visual order with
  mirrored brackets, and right-to-left paragraphs against the right edge. The shaper (module
  `shape`) runs a font's OpenType tables: GSUB single, multiple, alternate, ligature,
  contextual, chained, extension and reverse lookups, in the Arabic stages (joining forms by
  ArabicShaping.txt, `rlig`, `rclt`, `calt`, `liga`), and GPOS kerning and marks on bases,
  ligatures and marks; marks are sorted as HarfBuzz sorts them. Noto Sans Arabic, SF Arabic
  and SF Hebrew come out glyph for glyph and unit for unit as HarfBuzz 15.2 shapes them
  (a test holds HarfBuzz's output). `ui.systemText()` adds the system's Arabic and Hebrew
  fonts; a `text` whose paragraph reads right to left lines up on the right of its box. The
  Unicode data comes from `tools/unicode/make.py` (Unicode 17). Not yet: Indic scripts, a
  mirrored layout, the caret in right-to-left fields.
- **An MCP server for the running app**: `app mcp` builds the app with no window and serves
  the Model Context Protocol on stdio (`ui.runAgent`): `screen`, `tap`, `type`, `scroll`,
  `back`, `screenshot`, `wait`, `resize`, `reload` (hot reload through `app mcp-lib`). The
  app's own output goes to stderr. `Navigator.dispose` now also lets go of the named routes
  (a route that opens others held the navigator).
- **Device owner**: `ui.canAuthenticate()` and `ui.authenticate(reason) { r -> }`: Face ID,
  Touch ID or the passcode through LocalAuthentication on iOS and macOS; on Android the
  screen-lock confirmation, read back through a Keystore key bound to the owner's
  confirmation for 3 seconds. The app tool's `[app.permissions] biometrics` writes
  `NSFaceIDUsageDescription`. Not yet run on a phone.
- **Location**: `ui.locate { l -> }` (module `geo`): a fresh CoreLocation fix on iOS and
  macOS; the newest known fix on Android, with its age. Not yet run on a phone.
- **Photos**: `ui.pickPhoto { path -> }` and `ui.takePhoto { path -> }` give a JPEG file,
  upright and at most `maxSize` pixels on its longer side. iOS through
  `UIImagePickerController` (library and camera); Android's camera through
  `ACTION_IMAGE_CAPTURE` into a MediaStore entry, read back when the app resumes (decoded at
  a smaller sample, turned by its EXIF orientation), then removed. The Android library is a
  grid the runtime shows over the app (`Ui.showPhotos`) with the 60 newest photos from
  MediaStore; it needs the `photos` permission. Back now closes a runtime menu, picker or
  grid first. Not yet run on a phone.
- **Notifications**: `ui.notify(title, body:, link:, after:, id:)` and
  `ui.cancelNotification(id)`; a tap opens the app at the notification's link. iOS through
  UserNotifications (now or after a delay, shown while the app is in front too); Android
  through `NotificationManager` (now only), with a channel, the app's icon and a tap that
  starts the app at the link. `ui.registerForPush { token -> }` gives the iOS APNs token.
  No delayed notifications or FCM push on Android: both need Java code. Not yet run on a
  phone.
- **Permissions at run time**: `ui.permission(kind)` and `ui.askPermission(kind) { status -> }`
  for camera, microphone, location, photos, contacts and notifications (`granted`, `ask`,
  `denied`, `blocked`), `ui.openAppSettings()`. Android: `checkSelfPermission`,
  `requestPermissions`, the answer read when the activity resumes; iOS and macOS: the
  frameworks' own status and request calls (AVFoundation, Photos, Contacts, CoreLocation,
  UserNotifications). The app tool's `[app.permissions]` writes the manifest entries and the
  Info.plist usage reasons. `permissions.useFake()` keeps tests off the system. Not yet run on
  a phone.
- **Deep links**: a link's first part names a screen (`route`): `helpdesk://note/7` and
  `https://help.example.com/note/7` open `note` with `7` (`ui.linkRoute`, `nav.openLink`);
  `nav.onLink { url -> }` sees each link first. The link that opens the app comes from the
  Android intent or the iOS scene's connection options; on iOS links while running too
  (`scene:openURLContexts:`, universal links through `scene:continueUserActivity:`). The app
  tool's `[app.links]` `schemes` and `hosts` write the Android intent filters (App Links
  verified) and the iOS URL types and Associated Domains entitlement. Not yet run on a phone.
- **State restoration**: the screens opened by name on each tab, and the tab on show, are kept
  when the system stops the app (Android's saved instance state, iOS's scene restoration
  activity) and opened again at once when it comes back (`nav.stateText`, `nav.restoreState`).
- **Share sheet**: `ui.share(text, subject:)` and `ui.shareButton(text)`: `UIActivityViewController`
  on iOS (a popover from the view on an iPad), an `ACTION_SEND` chooser on Android,
  `NSSharingServicePicker` on macOS. Not yet run on a phone.
- **Haptics**: `ui.haptic(kind)`: light, medium, heavy, selection, success, warning, error;
  the iOS feedback generators, `View.performHapticFeedback` on Android (Android 11's CONFIRM
  and REJECT, with older ones before it), `NSHapticFeedbackManager` on a Mac. Not yet run on
  a phone.
- `device.recordOnly()` notes shares and haptics instead of doing them, for tests.
- **Rich text**: `ui.richText(spans)` with `ui.span(text, bold:, size:, color:, bg:, underline:,
  strike:, link:)`: spans of several styles wrapped as one text, a line's words on a shared
  bottom; a tapped link goes to `onLink` (opened outside the app by default). A screen reader
  reads it as one text: its links are not yet reachable one by one. There is no italic face.
- **Selectable text**: `ui.selectableText(s)`: a long press offers Copy, which puts all of it
  on the clipboard and says so. No range selection yet.
- **Clipboard**: `ui.copyText(s)` and `ui.pastedText()`, on iOS (`UIPasteboard`), Android
  (`ClipboardManager`) and macOS (`NSPasteboard`); `clipboard.useOwnClipboard()` keeps tests
  off the system's. Not yet run on a device.
- **Tables**: `ui.table(columns, rows, sortColumn:, ascending:, onSort:, onRow:, widths:)`: a
  header row, cells as text, columns of numbers on the right; a header tap sorts (numbers as
  numbers, "1,204" and "12%" included); fixed `widths` wider than the screen scroll sideways.
- **Markdown**: `ui.markdownView(src, safe:)` shows Markdown through the markdown package
  (now a dependency of ui): headings, paragraphs with bold, struck and code text and links,
  numbered and dotted lists, task boxes, code blocks, quotes, rules and tables. Emphasis shows
  plain and pictures as their description.
- **Drawing**: `ui.drawing(height:) { p -> }`: the `Pen` draws lines, polylines, rectangles,
  circles, filled polygons, arcs, wedges and text in the drawing's box, in theme colours or
  codes. The canvas fills polygons smoothed at their edges (`Canvas.polygon`, with the glyph
  rasterizer's coverage: `font.polygonCoverage`). A drawing is painted again with the screen.
- **Charts**: `ui.lineChart(series, labels:, names:)`, `ui.barChart(values, labels:)` and
  `ui.pieChart(values, labels:, donut:)`, with round values up the side, labels that are
  thinned to fit, and a key; a screen reader reads each label and value.
- **Gauge**: `ui.gauge(value, min:, max:, title:, unit:)`: a three-quarter dial.
- **Colour picker**: `ui.colorPicker(selected) { code -> }`: swatches (20 by default), the
  chosen one ringed and ticked.
- **Pinch and rotate**: `ui.pinchable(child) { p -> }` gets two-finger gestures (`Pinch`: start,
  move, end; `scale`, `turn` in radians clockwise, `dx`, `dy`, and the point between the
  fingers). The platforms now pass a second finger (Android pointers, iOS multiple touches)
  and the macOS trackpad's pinch and turn: `Ui.fingers` and `Ui.trackpad`. What one finger
  was doing stops when the second comes down. Not yet run on a device.
- **Zoom**: `ui.zoomable(child, maxZoom:)`: two fingers zoom about the point between them (1 to
  `maxZoom` times); zoomed in, one finger moves the content, kept covering the view; a double
  tap zooms two and a half times on the finger, or back out. The runtime keeps the zoom of
  each view.
- **Shared elements**: `ui.hero(tag, child)`: when the navigator pushes or pops, a view tagged
  the same on both screens flies from its place on one to its place on the other.
- A `draggable` without a drag handler no longer takes a finger from the scroll view around it.
- **Pages**: `ui.pages(count, page, onPage:)`: full pages that a sideways swipe turns one at a
  time (a quick swipe of any length, or a slow one past half way), built as they come near;
  a new `page` from the app slides there. `ui.pageDots(count, page)` shows where you are.
- **Carousel**: `ui.carousel(count, itemWidth:)`: a lazy sideways list that comes to rest with
  a card at its start (a fling goes on over several). A trackpad scroll does not snap yet.
- **Sticky headers**: `ui.stickyHeader(child)` in a `scroll` stays at its top while its
  section scrolls under it, until the next header pushes it up; it takes taps there. A scroll
  view with sticky headers is painted whole as it moves, not slid as a layer.
- **Large title**: `ui.largeTitleScreen(title, content, leading:, actions:, search:)`: the large
  title scrolls with the content, and the bar's small title and line fade in as it goes under.
- **Reorderable list**: `ui.reorderableList(rows) { from, to -> }`: drag a row by its handle
  (three lines at its end); the others make room, and the row is lifted with a shadow. It does
  not scroll the list at its edges yet, and a screen reader cannot move rows yet.
- **Split view**: `ui.splitView(list, detail, showDetail:, minWidth:, listWidth:)` shows a list
  and its detail side by side (a line between) when there are at least `minWidth` points (720)
  and, narrower, the detail while `showDetail`, else the list.
- **Navigation rail**: `ui.navigationRail(items, selected)`: side tabs, an icon on a pill over
  its title, for tablets and desktops.
- **Drawer**: `ui.drawer(content)` slides in from the left (four fifths of the width, at most
  320 points) over a dimmed screen; a tap off it calls `onDismiss`.
- **Full-screen sheet**: `ui.fullScreenSheet(content, title:, actions:)` slides up over all of
  the screen with a close button, the title and actions across the top.
- **Popover**: `ui.popover(child, content:)`: a tap on `child` opens a bubble under it (above
  when there is no room) as wide as what `content` builds; the runtime closes it on a tap off
  it, or after a tap on something in it.
- **Wizard**: `ui.wizard(steps, current, content:)`: numbered steps (ticked when done), the
  step's content, and Back and Next (Done on the last).
- **Date and time pickers**: `ui.dateField(value)` shows a day ("YYYY-MM-DD") in a box; a tap
  opens a calendar of its month (this month when empty; weeks from Monday; today in the accent
  colour) with arrows to the months around it, and the day tapped comes to `onChange`.
  `ui.timeField(value, step:)` opens a picker of the hour and the minute (arrows up and down,
  round the clock), Cancel and OK, and gives "HH:MM". The runtime runs both dialogs.
- **Search**: `ui.searchBar(query, suggestions:, onPick:, onSubmit:)`: a rounded bar with a
  magnifier and, while there is a query, a cross that clears it; suggestions listed under it.
- **Autocomplete**: `ui.autocomplete(value, options)` lists under the field the options that
  hold what is typed (any case, at most `limit`, none once one is typed out); the field keeps
  its focus. The list sits under the field, not floating over the screen.
- A field with `style` "bare" paints no edge of its own (the search bar's).
- **Sliders**: `ui.slider(value, min:, max:, step:)` and `ui.rangeSlider(low, high, …)`: drag a
  knob or tap the track (a range slider moves the knob nearer the finger). A `Drag` now says
  where the finger is in the view (`x`, `y`) and the view's size (`w`, `h`), and a tap that
  does not move comes to a `draggable` as the phase "tap".
- **Menus**: `ui.dropdown(options, selected)` (a box that opens a menu of its options under it;
  `select` is a word of the language), `ui.menuButton(options)` (three dots by default) and
  `ui.contextMenu(child, options)` (a long press opens it at the finger). The runtime opens,
  places (kept on screen, above the box when there is no room under it) and closes the menu;
  the app only gets the index picked.
- **Tooltips**: `ui.tooltip(child, message)` shows the message over the view on a long press
  for two seconds; the view's own tap stays, and a screen reader says the message with it.
- **Action sheets**: `ui.actionSheet(options, title:, destructive:)` from the bottom with
  Cancel.
- **Snackbars**: `ui.snackbar(message, action:, onAction:, seconds:)` at the bottom of the
  screen; taps elsewhere go on to the screen (and screen readers read both), and after its
  time it calls `onDismiss` once.
- **Links**: `ui.link(text, url)` and `ui.openUrl(url)` open the browser, or the app for
  `mailto:` and `tel:`, on iOS (`UIApplication.openURL`), Android (an `ACTION_VIEW` intent)
  and macOS (`NSWorkspace`). Built for all three, not yet run on a device.
- Chips are 40 points tall, to hit with a finger.
- **Form inputs**: `ui.radio` and `ui.radioGroup` (one of several), `ui.segmented` (one of a
  few, side by side), `ui.stepper` (minus and plus round a number, dimmed at its ends) and
  `ui.chip` (picked with a tick, or taken away with a cross; put several in a `wrap`). Each
  is read by screen readers with its state ("Email, radio button, selected").
- **Forms**: `ui.formField(label, field, error:, help:)` puts a label over a field and, under
  it, an error (and a red edge on the field) or a quiet help line; the field keeps its focus as
  the error comes and goes. The checks themselves are the app's. `ui.section(rows, title:,
  footer:)` groups rows on a card with dividers between them; `ui.form(sections)` scrolls them.
- **States**: `ui.emptyState(icon, title, message:, action:)` and `ui.errorState(message) {
  retry }` in the middle of a screen; `ui.skeleton` and `ui.skeletonItem` grey placeholders
  while loading (still, no shimmer yet); `ui.expandable(title, open:, children:)` opens with a
  short slide and closes at once.
- **Layout**: in a row, a pressable row (a chip) is as wide as what is in it, instead of taking
  all the room left (a pressable row with a `flex` child still fills).
- A field's edge takes the node's `border` colour when it has one (an error), even while it has
  the focus.
- **Rotation**: `ui.transform(child, rotate:)` turns a view by degrees, clockwise, about its
  middle (with its shadow), smoothly: it is painted at rest on a layer of its own and drawn
  turned, which costs more than moving or scaling, so it suits icons, badges and cards.
  Repaints reach as far as its corners sweep.
- **Taps follow transforms**: a view moved, scaled or turned by `transform` now takes taps,
  presses and drags where it is painted, not where it was laid out. Screen readers still find
  it where it was laid out.
- **Drawing under the bars**: `ui.drawUnderBars()` (before `run`) makes the UI fill the whole
  screen, under the status bar, the notch, the home indicator and the navigation bar; only the
  keyboard still takes room. `ui.safeArea(child, top:, bottom:, left:, right:)` pads a view by
  how far the bars reach on the edges it names (the bottom one is zero while the keyboard is
  up). Without `drawUnderBars` nothing changes. Checked on the Android 16 emulator (bars,
  keyboard, typing) and on the iOS simulator (bars; the keyboard there was not tried). On
  Android it needs Android 11 or later; before that the bars keep their room.
- **Tabs with a stack each**: `ui.tabNavigator(titles)` is a navigator with a tab bar, each tab
  with its own stack of screens (`nav.root(i, screen)` sets the first). `push`, `pop`, the back
  key and the edge swipe work on the tab on show; a tab keeps its screens, scroll positions and
  focus while another shows; picking the tab on show takes it back to its first screen, and
  back on the first screen of another tab goes to the first tab. `nav.showTab(i)` and
  `nav.selectedTab()` switch and tell from code.
- **Size and place helpers**: `ui.center(child)` and `ui.align(child, at:)` put a view at its
  own size in the middle, or at a side or corner, of the width it is given (and of the rest of
  a column with `flex`); `ui.sized(child, width:, height:)` sets its size; `ui.aspect(child,
  ratio)` makes its height follow its width.
- **Infinite lists**: `ui.list(onEnd:)` is called when the list has built its last row (a few
  rows before the end comes into view, or at once when it is empty), once for each count:
  load the next page there.
- **Views that come in**: `ui.appear(child, from:, duration:)` fades a view in the first time it
  shows, or fades it while it slides in ("up", "down", "left", "right") or grows ("scale"); one
  that goes and comes back comes in again. With `to:` it also goes out when it leaves the tree
  (fades, slides or shrinks), painted where it was last over what is there now and taking no
  taps; the space it took closes at once.
- **Lazy grid**: `ui.lazyGrid(count, columns:, itemHeight:, gap:) { i -> … }` builds only the
  rows in view, however many cells there are.
- **Baseline rows**: `row(align: "baseline")` puts texts of different sizes on one baseline and
  centres the rest.
- **Buttons behind a row**: `ui.swipeActions(row, actions, actionWidth:)`: swiped left, the
  row opens on its buttons and stays open; a tap on one runs it, a touch anywhere else closes
  the row, and a short swipe closes it again. A row grabbed again goes on from where it is.
- **Lazy sideways list**: `ui.hlist(count, itemWidth:, height:, gap:, padding:) { i -> … }`
  builds, lays out and paints only the items in view and a few more, however many there are.
- **Layers at a place of their own**: `positioned(child, x:, y:)` puts a stack layer that many
  points from its left or top edge.
- **Transforms**: `ui.transform(child, dx:, dy:, scale:)` paints a view moved and scaled about
  its middle without changing the layout around it, for motion with `animated` (a card that
  slides in, a button that shrinks while held). Taps and screen readers still find it where
  it was laid out; rotation is not offered yet. Repaints reach as far as the moved view.
- **Text styles**: `ui.text(s, style:)` takes its size, weight and colour from a named style:
  display, title, heading, subtitle, body (the default, as before), small or caption.
  `ui.textStyle(name, size:, bold:, color:)` changes a built-in style for the whole app or
  adds one of its own. A text's own `size`, `bold` and `color` still go first. `text`'s `size`
  now defaults to the style's.
- **Opacity**: `ui.opacity(child, value)` paints a view and all in it see-through (0 paints
  nothing; it still takes taps).
- **Shadows**: `column`, `row` and `card` take `shadow` (points of depth): a soft shadow, a
  little lower than the box, lighter in the dark theme. A raised card has no border. A fab
  has a shadow. Repaints reach as far as shadows do, so a shadow that changes or moves
  leaves nothing behind.
- **Gradients**: `column` and `row` take `gradient`, made with `ui.gradient(from, to,
  across:)` (colours or roles): top to bottom, or left to right, with rounded corners.
- **Row alignment**: `row(align: "top" | "bottom")` keeps every child at its own height at the
  top or bottom of the row. `card` takes `flex`, to share a row.
- **Wrap**: `ui.wrap(children, gap:, runGap:)` lays children side by side at their own width
  and goes on to a new line when one is full; a row or column in it is only as wide as what
  is in it, so a chip built as a row stays a chip.
- **Grid**: `ui.grid(children, columns:, minWidth:, gap:)`: equal columns, `columns` of them
  or as many as are `minWidth` wide (`ui.gridColumnsFor` tells how many), filled row by row,
  each row as tall as its tallest cell and every cell of it that tall. Not lazy yet: for
  thousands of cells, a lazy grid is still to come.
- **Layers**: `ui.stack(layers, flex:)` puts views one over the other, the last on top, as
  big as the biggest; a tap goes to the top layer under the finger.
  `ui.positioned(child, align:, margin:)` keeps a layer at its own size at a side or corner
  (topLeft … bottomRight, or center). A list scrolling under a pinned layer repaints right.
- **Floating action button**: `ui.fab(icon, label, text:)`: a filled, rounded square 56
  points across, or a wider one with text, to pin over a screen with `stack` and `positioned`.
- **Button styles**: `ui.button` takes `style` ("text", the default and the look it had;
  "filled"; "tonal"; "outlined"), `icon` (shown before the text) and `enabled` (false: dimmed,
  taps and screen readers' presses do nothing, read as "unavailable"), and `radius`.
- **List rows**: `ui.listItem(title, subtitle:, leading:, trailing:, onTap:)`: a title, a
  quieter subtitle, and an icon or avatar and an end part, centred across the row; with
  `onTap` the row is pressable and read as one button.
- **Row alignment**: `row(align="center")` keeps every child at its own height, centred,
  instead of stretching columns and rows to the row's height.
- **Badges**: `ui.badge(child, count:, dot:, label:, color:)` puts a count ("99+" past 99)
  or a dot in a pill on the top right corner of `child`, inside the box it lays out (on an
  icon button, on the glyph's corner, and the button keeps its size). A screen reader says it
  after `child` ("Inbox, 3 unread"), also on a button.
- **Progress**: `ui.progress(value, ring:, size:)` is a bar 4 points high, or a ring, filled to
  `value` (0 to 1) in the accent colour; a screen reader says the percentage.
- **Cards, dividers, avatars, borders**: `ui.card(children, onTap:)` is a panel on the
  surface colour with rounded corners and a thin border (pressable with `onTap`).
  `ui.divider(vertical:, inset:)` is a one-point line across a column or up a row.
  `ui.avatar(name, source:, size:)` is a round picture, or, without one, the initials of
  `name` in white on one of eight colours that the name picks (`ui.initials`,
  `ui.avatarColor`); a screen reader says the name. `column` and `row` take `border`. A
  labelled image is a picture to screen readers.
- **Repaints**: icons and avatars count as painted when a scroll view slides under them.
- **Icons**: `ui.icon(name, size:, color:, label:)` draws one of 126 Material Symbols
  (outlined, weight 400; Apache 2.0), from a 19 KB subset of the font kept in the program, in
  a square as large as the text of its size. A role or a colour gives its colour, and an
  unknown name shows an empty square. With a `label` a screen reader says it as a picture
  (AXImage on macOS, the image trait on iOS), and without one it is decoration.
  `ui.iconButton(name, label) { … }` is a round target 44 points across (it grows with the
  system's text size), and `ui.iconNames()` lists the names. `tools/icons/make.py` makes the
  subset from `tools/icons/names.txt`.
- **Secure storage**: `ui.secureStorage()` keeps secrets by key (`get`, `set`, `remove`). On
  iOS and macOS they are Keychain generic passwords of the app's bundle id
  (`AfterFirstUnlockThisDeviceOnly`). On Android each value is encrypted with AES-GCM under a
  key that the Android Keystore makes and never lets out, and kept in the app's `no_backup`
  folder; use it on the UI thread there. Tests use `secure.useMemory()`.
- **Simulator builds carry Keychain entitlements** (an application identifier and access group
  in the program's `__TEXT,__entitlements` section, as Xcode does), for `app ios run --sim`
  and the iOS dev host; without them the simulator's Keychain refuses the app.
- **Pictures from the web**: `ui.image(ui.imageUrl("https://…"))`. The picture is fetched on a
  task of its own the first time it is shown, while the image shows its `bg` or the grey
  placeholder; the screen is built again when it arrives. It is kept in memory (the LRU cache)
  and in the app's cache folder (`Library/Caches` on iOS and macOS, the cache folder on
  Android), so it shows at once the next time the app runs, also offline; the oldest files go
  past 500 (`ImageCache.maxFiles`). A fetch that fails is tried again 15 seconds later.
  `ImageSource.url`; `ImageCache.dir`, `fetches`, `fetched`, `fetching()`.
- **HTTPS on Android** needs no setup: `std.http` (Suraes 0.7) checks servers against
  Android's own root certificates.
- **Rows**: a child with its own height, and any image or spinner, keeps its height and is
  centred in the row instead of being stretched to it.
- **Light and dark, and the system's text size**:
  - The app follows the system's appearance, also when it changes while the app runs:
    macOS's appearance, iOS's, and Android's dark mode. `ui.theme("light" | "dark" |
    "system")` picks one; the window's title bar (macOS) and the status bar icons go with it.
    `ui.accentColor(c)` replaces the blue accent, `c` may be a light|dark pair.
  - Colours may name roles that follow the theme: "background", "surface", "text", "muted",
    "faint", "border", "divider", "accent", "onAccent", "danger", "success", "warning". A pair
    "#light|#dark" gives a colour of the app's own for each. A plain `#rrggbb` stays the same in
    both. The widgets (fields, switches, checkboxes, tabs, app bars, dialogs, sheets, swiped
    rows, the pull-to-refresh disc, toasts) use the roles.
  - Text is drawn at the system's text size (iOS Dynamic Type, Android's font size), up to
    twice normal, and a one-line field grows with it. `ui.isDark()` and `ui.textScale()` tell
    the app. The Android manifest now keeps the activity through `uiMode` and `fontScale`
    changes. The macOS test script has `dark:0|1` and `textscale:k`.
- **Gestures**:
  - `pressable(child, onTap:, onLongPress:, onDoubleTap:)` makes any view take taps. It
    shades while held, and screen readers read it as one button labelled by its texts. A long
    press (half a second held still) is not followed by a tap. With a double tap handler, a
    single tap waits 0.3 s.
  - `swipeable(row) { … }` slides a row sideways over a red `Delete` background (or your own
    `behind`). Let go past 40% of its width, or flung, it slides out and the handler removes it;
    otherwise it slides back.
  - `draggable(child) { d -> … }` reports `Drag` steps (start, move, end; distance and speed).
  - `hscroll(children)` is a row that scrolls sideways, with fling, and with a trackpad on
    macOS (`Ui.wheel` takes `dx`).
  - The innermost view that takes the direction the finger first moves in gets the touch, so a
    carousel inside a page scrolls sideways while the page scrolls up and down.
  - `column` and `row` take a `width`. `Ui.swipeOf(path)` is for tests. The macOS test
    script has `down:`, `move:` and `up:`.
- **Animations**: `ui.animated(v)` makes a number that eases to a new value with `to(v,
  duration:, curve:)` (curves `easeOut`, `easeIn`, `easeInOut`, `linear`, `spring`). The screen
  is drawn every frame while something moves and not after; it also works in a hot-reloaded
  library. `ui.mixColor(a, b, k)` gives the colour in between, and colours may be `#rrggbbaa`.
  Switches slide and checkboxes fill when flipped. Dialogs fade in and rise; sheets slide up.
  Both leave the same way: a closed one stays over the screen for 0.16 s, taking no taps.
  `Canvas.fade`/`unfade` paint at an opacity, images included. `Ui.motionOf(path)` tells
  how far a transition is. Tests use `anim.useTestClock()`, which `Ui.tick` moves on.
- **Needs Suraes 0.7** (`>=0.7, <0.8`), for keeping signals across reloads.
- **Edge to edge and the keyboard**: the field being typed in stays in view. When the soft
  keyboard comes up (or the screen gets shorter under a focused field), the scroll views
  around the field scroll just enough to show it. On Android 11 and later the app is drawn
  edge to edge, which Android 15 forces and Android 16 no longer lets an app turn off. The
  bars are see-through with dark icons over the app's background. The bars, the camera cutout
  and the keyboard come from the window's insets (`WindowInsets`, through JNI), so the UI
  stays clear of them on every version. On Android, a tap on a focused field brings back a
  keyboard put away with the back key. iOS keeps out of the left and right safe areas too (the
  notch in landscape). The strips outside the UI are painted in its background on both
  platforms.
- `suraes app`: Android apps target SDK 36 by default (`app.android.target-sdk`). Google Play
  has asked this of new apps and updates since 31 August 2026.

- **Named screens**: `Navigator.route(name) { arg -> screen }` and `go(name, arg, replace:)`.
  After a hot reload the new code opens the same named screens again, so the app stays on the
  screen it was on (it used to go back to the first one).
  `restore(old)` does this. examples/helpdesk-mobile opens its screens by name.
- **Signals keep their values across hot reloads.** A signal made while the app sets
  itself up, or while a named screen is built, gets back the one the code before made at
  the same place, as long as its type (down to its fields, `mem.type_key`) is the same. From
  the first signal that changed, that screen's signals start again. Outside a dev host
  `signal` costs one lookup at the first call. The dev host's entry (`suraes_ui_dev_host`)
  now answers with a number. This needs Suraes 0.7 (generic `mem.transmute`).
- **Widgets**: `checkbox(checked, label)` and `toggle(on, label)` (a switch), both drawn
  here, flipped by a tap anywhere on them, read by screen readers with their state
  (VoiceOver and macOS as checkboxes, TalkBack with the state after the label); `spinner()`,
  which keeps frames coming only while it is on screen and repaints only itself.
- **Tabs**: `tabs([(title, screen)])` puts screens under a bottom navigation bar (or tabs at
  the top with `top=true`); each tab's state and scroll positions stay while another shows.
  `tabBar(titles, selected, onSelect)` is the bar alone.
- **Dialogs and sheets**: `dialog(title, message:, content:, actions:, onDismiss)` and
  `sheet(content, onDismiss)` go over everything, on a dimmed backdrop, from wherever they are
  in the tree. A tap outside, or the back button (Android, Escape), calls `onDismiss`; what
  is under them takes no taps and no typing, and screen readers see only them.
- **Toasts**: `ui.toast(message)` shows a message near the bottom for 2.5 to 5 seconds, fading
  in and out; several come one after the other. Works from a hot-reloaded library too (the dev
  host shows it).
- **Pull to refresh**: `scroll(…, refreshing:, onRefresh:)` and the same on `list`: pulled
  down 64 points past its top and let go, `onRefresh` runs; a spinner shows at the top while
  `refreshing`.
- `Canvas.line` (anti-aliased, round ends) and `Ui.originOf(path)`.
- **Multi-line fields**: `field(…, minLines:, maxLines:)`. With `maxLines` other than 1 the
  text wraps to the field's width, the field is at least `minLines` lines tall and grows
  with the text up to `maxLines` (0: no limit), past which the text scrolls to keep the
  caret in view. Return starts a new line (`onSubmit` is not called); taps, the selection,
  up and down arrows, line start and end, and the input method's caret rectangle all work
  across lines. Android gets `TYPE_TEXT_FLAG_MULTI_LINE`. New `Ui.moveLine`,
  `Ui.moveToLineEdge`, `Ui.fieldMultiline`. A password field is always one line.
- **Rows of any height in `list`**: each row is measured when it is built, and rows not
  built yet count as the average of the measured ones. When rows turn out taller or shorter
  than estimated, one row that was already showing is held still, so the view does not
  jump. `itemHeight` (all rows the same height, nothing measured) is still there, but is
  no longer the default. **Changed:** a `list` without `itemHeight` used to make every row
  48 points tall.
- `Ui.scrollOf(path)`: how far a scroll view or list is scrolled.
- **`ui.storage()`**: text values by key that stay on the device between runs, in the app's
  own data folder (iOS `Library/Application Support`, Android the files folder, macOS
  `~/Library/Application Support/<name>`). Each change writes a new file, syncs it and
  renames it over the old one; a damaged file is an error, never silently replaced.
- **`ui.background(work, done)`**: runs `work` on a task of its own and then `done(result)`
  on the UI thread before the next frame; the screen is built again after it. Frames keep
  coming only while work waits. In a hot-reloaded library the work goes to the dev host's
  queue.
- **Password fields**: `field(…, keyboard="password")` draws a dot for each character, asks
  the keyboard for no suggestions (iOS `secureTextEntry`, Android
  `TYPE_TEXT_VARIATION_PASSWORD`), copies nothing and gives screen readers only the dots.
- **`app.android.permissions`** in `suraes.toml` (for example `["INTERNET"]`) puts
  `uses-permission` entries in the Android manifest.
- **Hot reload**: `suraes app ios dev`, `suraes app android dev` and `suraes app dev` build
  the app's own code into a library that a running dev host loads after each save (measured
  22 December 2026: 8.1 s median for the todo example, corrected; see
  [docs/multiplatform/benchmarks.md](../docs/multiplatform/benchmarks.md)), on the iOS
  simulator, Android (a debuggable `<id>.dev` APK;
  the libraries are copied into the app with `run-as`) and the macOS desktop. `ui.run` and `runNavigator` hand
  the screen to the host when they run inside one; `ui.runDev` and `Ui.reload` are new. The
  app's state starts again on each reload.
- Android: a tick hook (`Ui.onTick`), or work started with the app, gets frames from the
  start, not only after the first input.
- A list element read from an unnamed list is bound to a name first in the platform layers
  (a compiler bug lost it).

- **Every size of screen.** `ui.widthClass` and `ui.heightClass` name the room there is (narrow,
  "sm", "md", "lg", "xl", "xxl" from 600, 840, 1200 and 1600 points, the short names CSS frameworks made common; short, medium, tall), `ui.byWidth` picks a
  value by it, and `ui.forSpace { space -> … }` builds a view for its own width, the size of the
  screen or window and where the screen folds (`Space`, `Fold`). `ui.twoPane(first, second)`:
  side by side when wide, one at a time when narrow, and one pane on each side of a hinge or of
  a screen that stands bent (left and right, or above and below). `ui.navigationFrame`: tabs
  under the content on a phone, on a short screen (a phone on its side) and on one that stands
  bent with a top and a bottom, a rail down the side otherwise. The numbers are Android's and Material's for windows. A view is told only
  the part of the fold that crosses it, from its own top left (`Fold.within`), so `twoPane` works
  under an app bar or beside a rail, and from the right in right-to-left layouts.
- **The fold is read from the device.** Android (11 and later): the strip from the system's
  `config_display_features` words, or the setting `display_features` when it is set, turned with
  the screen and cut to the window by the rules Android's own `FoldingFeature` code keeps
  (`folds.sur`, `androidfold.sur`), and the posture from the hinge's angle sensor; no Jetpack and
  no Java. Checked on the emulator by setting `display_features`: a hinge parts two panes left
  and right, a fold standing half open parts them above and below, a fold lying open leaves one
  screen. Not checked: a device with a hinge angle sensor, and phones whose maker keeps the
  strip elsewhere (they are laid out by size alone). iPhone Duo (iOS 27.1): the view's reserved
  region of the kind that divides, active while the phone stands partly open; it builds and
  runs on older simulators, and was not run on a Duo (its simulator needs the iOS 27.1 runtime).
- Components on wide screens: grids never have more columns than cells and can keep their cells
  to a `maxWidth` (`layout.FitGrid`, `gridOf(maxWidth:)`); sign-in, sign-up, reset and code forms
  stay `tokens.FORM` wide, the hero, testimonial, FAQ, invoice and command palette a reading
  width, stats and setting groups `tokens.BAND`; `commerce.CartSummary` has two columns from 720
  points; the names of `logoStrip` sit in the middle.
- **Linux: a Wayland window.** `ui.run` on Linux opens an `xdg_toplevel` and paints into `wl_shm`
  buffers, the changed part only, following the compositor's frame callbacks (no CPU when idle);
  fractional scale; mouse, wheel, touchpad and one finger, with cursor shapes; keyboards through
  libxkbcommon with layouts, compose and repeat (Ctrl is the shortcut key); the Wayland clipboard
  both ways; dark mode and text size from the desktop's settings; fonts through fontconfig; a
  title bar from the compositor or libdecor. `openUrl` (xdg-open), `notify` (notify-send),
  `secureStorage` (secret-tool), `pickFile`/`saveFile` (zenity or kdialog), battery and network
  work where the tool is installed; sound, camera, video, sharing and the rest answer as where
  they are not available. `suraes app linux` makes a folder with the program, its assets and a
  `.desktop` file. Checked by `tools/linux/check.sh` on headless sway in a container (arm64): 25
  checks; the test suite also passes there. Not checked on GNOME, KDE or hardware; no input
  method, screen reader (AT-SPI) or X11 yet. New: `linux.sur`, `wl.sur`, `xkb.sur`,
  `linuxsys.sur`.
- **Icons of our own.** `ui.icon` and every widget that takes an icon name draw 336 icons made by
  Suraes (a 24 grid, round caps, soft corners, three styles) instead of the Material Symbols font.
  The font (`fonts/MaterialSymbols-subset.ttf`, its licence, `iconfont.sur`, `tools/icons/`) is
  gone and the program is smaller. The old names (`arrow_back`, `delete`, `visibility`, …) still
  work as names of the same concepts; `iconNames()` lists the new names only. Icons that point
  forward or back (`arrowBack`, `chevronForward`, `undo`, `login` and the old `arrow_back`,
  `chevron_left`, …) are mirrored in layouts from the right (this replaces `paint.mirroredIcon`,
  which is gone). Set `node.style` to `"soft"` or `"solid"` on the node `icon` returns for the other
  styles. An unknown name draws a soft square with a dot. Drawing and rules: `docs/icons.md`.
  Differences you may notice: `share` is now a box with an arrow (the three-node drawing is
  `shareNodes`), and the drawings are lighter than the font's.
- **Components.** About 150 ready, styled parts through one module, named like types
  (`import pkg.ui.components.{Button, Hero, Plan, chooseTheme}`, or `.*` for all; `ui`'s own
  building blocks keep small letters, so `Button` is the styled one and `ui.button` the plain),
  written by area in `src/parts` (`actions`, `display`,
  `feedback`, `forms`, `navigation`, `overlays`, `layout`, and the blocks `marketing`,
  `accounts`, `commerce`, `apps`), with one model of `tone`, `style` and `size`, six computed
  themes in light and dark (`components.theme`: `choose`, `use`, `fromAccent`, `make`), tokens
  (`components.tokens`), contrast checked in every theme (WCAG AA), 44 point touch targets, a
  showcase (`components.showcase`) and `examples/components-gallery.sur`. See COMPONENTS.md.
- A `field` now honours its `bg` as its fill (the components' themes use it).

## 0.1.0

First version. Needs Suraes 0.6.

- **Self-drawn UI**: Suraes lays out and paints every pixel; no Swift, Kotlin, Java,
  Objective-C or platform widgets in an app. iOS through the Objective-C runtime (classes
  made at run time, scene lifecycle), Android as a NativeActivity APK with no Java code,
  macOS as an NSWindow; all reached through dlopen/dlsym.
- **Builders**: `column`, `row`, `scroll`, `list` (only the rows in view are built), `text`,
  `button`, `field`, `image`, `appBar`, `spacer`; state with `signal`.
- **Input**: taps with press feedback and slide-off cancel; drag scrolling with fling;
  scroll wheel on macOS; text fields with Unicode-correct editing, caret, selection and IME
  composition on all three platforms; copy and paste on macOS.
- **Navigation**: `navigator` with `push`, `pop`, `replace`, a slide transition, the iOS edge
  swipe and the Android back key; each screen keeps its own scroll and focus.
- **Text**: a TrueType engine (`font`): glyph outlines, kerning, variable weights, fallback,
  wrapping, a glyph cache; the system font is used (SF, Roboto).
- **Images**: PNG (every colour type and bit depth, Adam7) and JPEG (baseline, progressive,
  restart intervals) decoders; bilinear drawing with `contain`, `cover`, `fill` and rounded
  corners; an LRU image cache; bundled assets.
- **Painting**: a CPU rasterizer (`raster`) with anti-aliased shapes; one paint per display
  frame, damage-rect repaint, and on iOS two alternating IOSurfaces shown without a copy.
- **Accessibility**: VoiceOver and the macOS accessibility tree from the node tree; on
  Android invisible proxy views, built only while a screen reader runs.
- **Android presentation options** (off by default): OpenGL ES that uploads only the
  changed rectangles and slides one scroll view on the GPU (`setGpu`), and a thread that
  hands frames to the window so the UI thread never waits for a buffer (`setThreaded`).
- **Scrolling by copy**: a scroll moves the pixels already drawn and paints only the strip
  that comes into view; on the iOS simulator a scroll frame costs 0.2 ms of Suraes work.
- **Examples**: `counter`, `todo` and `gallery`.
- **App packager** (`tools/app`): builds and signs the iOS `.app` and the Android APK, and
  installs and launches them on a simulator or emulator. Settings in `[app]` of
  `suraes.toml`; wildcard provisioning profiles sign as `TEAM.<bundle id>`. The compiler
  after 0.6 runs it as `suraes app …`; with 0.6, build `tools/app` and run it directly.
