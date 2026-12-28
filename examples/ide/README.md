# Surinity

<img src="icon.png" alt="The icon of Surinity" width="128">

The IDE for Suraes projects (Suraes and infinity), written in Suraes with [ui](../../ui). It is a Mac app; it also compiles for
Linux and Windows, where it has not been tried yet.

```sh
cd examples/ide
suraes run -- ~/my-project      # without a folder: the last one
suraes app macos                # an app to keep, in build/
suraes test
```

It needs `suraes` on the machine: `$SURAES`, or the one in `~/.suraes/bin`, Homebrew or `/usr/local/bin`.
Completion, uses and rename need a Suraes of 2026-12-26 or later (its `suraes lsp` answers them); with an older one
the rest works.

## What it does

- **Files save themselves**, about a second after the last key, and at once when you go to another app, close a
  file, run the project or quit. You are asked only when a file cannot be saved, or when another program
  changed it too: nothing of either is written over without your word. Command-S also tidies the file up
  (`suraes fmt`).
- **Keeps versions of each file** (Shift-Command-H), as it saves by itself: one for each minute you worked on it, and what was
  there before another program wrote it, or before changes were discarded. Pick one to see what changed since, and restore
  all of it or only the part the caret is in. *Deleted Files…* in the File menu brings back a file that is gone, also one of a deleted folder.
  They are in `~/Library/Application Support/Surinity/versions`, for this user only: the last 200 of a file, until 30
  days after its last change. Files that hold secrets (`.env`, keys) and those over 2 MB are not copied.
- **Shows the app beside its code** (Option-Command-P, for a project that uses [ui](../../ui)): it runs, on a phone's
  screen, a tablet's or all the room there is, light or dark, and can be clicked and typed into. What you type is
  saved after a third of a second then, and the app goes on with the new code from where it was. Code that does not build is
  told under the picture, and the app stays; an app that crashes takes nothing with it, and its last words are
  shown. What it prints is under *Preview* in the lower panel. Macs only. The first time, what runs the app is built, which takes
  about 10 seconds.
- **From the app to its code** (⇧⌘C, or the button above the preview): the pointer frames the views of the app, and a press goes to
  the line that makes the one under it, instead of pressing it. A press again on the same view goes one further out: where the component
  is used, then the row or column around it. Esc, or ⇧⌘C again, and presses are the app's again. The other way
  round needs no key: when the caret comes to code that makes a view, that view is framed in the preview for two seconds. Needs a Suraes newer than main-21c40380.
  It works for the app that Run started too, in a window, in the browser, on a simulator or on a phone: the next press there goes to
  the code, and the IDE comes to the front. The view at the caret is framed there too, once the caret rests. (Not yet tried on a
  phone or a simulator.)
- **Shows pictures**, and **the page of a text** beside it (Shift-Command-V, or *Page* above the text): Markdown with its pictures and links,
  and SVG drawings, as they are while you write. A picture from the web is named only, not fetched, and an address on the web is asked
  about before the browser opens it.
- **Knows the language**, through `suraes lsp`: errors while you type, completion, what a name is (rest the pointer on
  it), its definition (F12 or Command-click; Option-F12 opens it over the text,
  where it can be edited too: Escape closes it, F12 goes there), its uses (Shift-F12; Option-Shift-F12 opens
  them over the text, F4 for the next), and a new name everywhere (F2).
- **Runs the app where you choose**: beside the Run button is a list of this computer, simulators, emulators, phones and the
  browser (Shift-Command-R). Each save shows in the running app, with its state kept; in the browser the page loads again, at
  the screen it was on. The + at the end of a row adds a device: the app then runs on all of them at once, and each save
  goes to each. What they say is under *App* in the lower panel. The status bar says how it goes, and code that does not
  build leaves the app as it was
- **Runs the project**: Command-R runs, Command-U tests, Shift-Command-B builds. The triangle in place of a line's number
  runs that one test, or `main` (Control-Option-R does it for the one the caret is in); it is green or red as the test went,
  until the file is changed, and the line where it failed is marked: beside it stands why, in short (`left 3, right 4`), and the types of the variables in it; the whole reason is under the pointer. One test by itself needs a Suraes with `test --only`; with an older one all of the file is run. A place named in the output is a link.
- **Lists the tests** of the project (Shift-Command-U, or Command-U to run them all): how each went and why one failed. A press goes to
  the line where it failed, and a button runs one test, a file, or again what failed (one test alone, of several their files). *Only Failed* leaves out the others.
- **Finds**: a file (Command-P), a command (Shift-Command-P), a function or a type of the file (Shift-Command-O) or of the
  project (Command-T), words in the file (Command-F) or in all of them (Shift-Command-F): with small and
  capital letters told apart, as whole words, or as a pattern (`get(\w+)`).
- **Shows what the file has** at the left (*Outline*, Shift-Command-L): its types with their functions, or the headings of a page. It
  follows what is typed and where the caret is, and a press goes there.
- **Replaces in the whole project** (Option-Command-F): each line shows what goes and what comes in its place before anything is
  done, a line can be left out, and `$1` stands for a group of a pattern. Files that are not open get no tab. What was
  replaced can be taken back in one step, except in files that were changed since.
- **Git**: a bar beside each line that is other than in the last commit (Option-F8 goes to the next, Option-Command-Z takes
  one back), who wrote a line, when and why (Option-Command-B), the commits that changed a file
  (Option-Command-H), a letter by each
  file that differs, and *Changes* at the left (Control-Shift-G): what changed in a file, staging, discarding (asked about
  first; a new file goes to the Trash), a message and Command-Return to commit. With nothing staged, Commit takes
  everything, and its button says so. The branch is at the bottom left: press it to go to another or make one. Pull and
  Push run `git` in the *Output* panel; it cannot ask for a password there, so the remote needs a key or a credential helper.
- **Settles conflicts**: a file that two branches changed at the same lines opens at the first of them, with the lines of each side in a
  colour of its own. Above the text you take one side, by its name (`HEAD`, the other branch), or both, one conflict after the other,
  and when none is left you stage the file there. It works for a merge, a rebase and changes that were put aside. *Changes* says what Git is
  in the middle of (`Rebasing feature, 2 of 5`), and goes on with it or gives it up.
- **Edits many places in one text**: *Edit All in One Text* above what was found (Control-Shift-E), or all problems or all changes
  (the *Go* and *Git* menus). Each place has two lines around it under the name of its file; what you write goes into the files, which
  save themselves, and what changes in a file comes here. Command-D and Option-click work across files. Command-click goes to the place in its file.
  Names are offered there as in a file, and what is wrong is underlined. Control-Shift-M (or the plus above) shows more lines around the
  place with the caret.
- **A coding agent beside the text** (Option-Command-A), one of your choice that speaks the
  [Agent Client Protocol](https://agentclientprotocol.com): Claude Agent, Codex, Gemini CLI, GitHub Copilot, OpenCode and others that are
  found on this computer, or any command. None runs until you choose one. It works in a copy of the project (a worktree of Git,
  with what you have not committed), and hears of the file in front and what is selected in it, unless you say no. What it changed is
  listed under the conversation: each file is shown as a comparison, and *Take This Part* and *Refuse This Part* go through it one by one. What
  you write meanwhile stays yours, and goes into the copy before the next message. When it asks for leave, you see the whole command. The copy
  is no wall: an agent is a program that runs as you, and sends what it reads to the service it uses. Files with secrets (`.env`, keys) are
  not copied. The project has to be in a Git repository. The copies are in `~/Library/Application Support/Surinity/agents`. With your words go the file in front,
  what is selected in it, and what is wrong in the project (errors, and tests that failed), each only while its switch under the message is on;
  *Have the Agent Fix What Is Wrong* in the Run menu writes the message for you and leaves the sending to you.
  *Give to the Agent* above what was found, or the uses of a name, sends those lines with your next words. A picture of the preview goes
  too when you turn that on. The clock above the conversation goes on with an earlier one, for agents that keep them.
- **Says where you are**: above the text stand the folders, the file, and the type and the function that the caret is in. A press on one
  of these goes to its first line, and on the file to a list of what it has.
- **Goes back and forward** through the places you jumped from (Control-minus, Control-Shift-minus), to the file before this one
  (Control-Tab) or any of the last ones, also closed (Command-E), and opens again what was closed last (Shift-Command-T).
- **Says who calls a function** (Control-Option-H), and who calls those, as a tree: a press goes to the call, and at another press to
  the next one in the same function. *What Is Still to Do* in the Go menu lists the comments with TODO, FIXME, HACK or XXX.
- **Selects by structure**: Control-Shift-Right selects the word, then what is in the brackets, the argument, the call, the
  statement, the function with its comment; Control-Shift-Left goes back.
- **Changes code by its shape**: Option-Command-V gives the selected value a name on a line before (`let area = one.area()`), with
  both places ready to be typed over; Option-Command-N puts the value back wherever its name stands.
  Option-Command-M makes a function of the selected value or statements, below the one it is in: what it takes, changes (`inout`) and
  gives gets its type from the language server, called as the file calls it (`ui.Node`) or
  imported. What would then do another thing, such as a `return` from the middle, is refused. *Take Back the Last Rename or Replace* in
  the Go menu brings every file that a rename changed to what it was, but for files changed since.
- **Imports what is missing**: Option-Command-I looks for the types that a file names and does not know, in the project, its
  packages and the language, and imports each from the one module that has it. A type that several modules have is only
  told of, with their names; a module that itself imports the file is left out, as the two cannot import each other.
  While you write a name with a capital letter, such types are among what is offered, with their module, and choosing one imports it.
- **Puts mistakes right** (Option-Return, in the line with one): writes the arguments that a call lacks and `_` for what nothing uses, imports a name that is not known, makes a `let` that changes a
  `var`, writes the `&`, adds a branch to a `when` or `@derive(Json)` to a type, lets a function fail that uses `?`, writes the
  methods of a protocol that a type has not, the `?.` for what may be nil and the `?` that passes an error on, and takes the word that
  the compiler proposes. With several ways you choose. Each can be undone.
- **Says what a call wants**: after `(` or a comma, the parameters of the function (or the fields of the type that is made) stand over
  the line, and the one you are at stands out. Shift-Command-Space shows them anywhere between the parentheses, Esc sends them
  away. Functions of the same name are shown together, at most three. The cases of enums of the project and
  its packages are known by their names (`.move(`). A closure shows its types, and its names for them where it has any, also one
  that may be missing: after `if let f = node.onTap {`, `f(` shows what `onTap` wants.
- **Part of a file** is staged from its changes: put the caret in one and press *Stage This Part* (Option-Command-Y); in what is
  staged, it takes that part out again. *Put Changes Aside* is a stash of Git, named by the commit message if there is one, and
  *Changes Put Aside…* brings one back or deletes it.
- **Has terminals** (Control-backtick; Control-Shift-backtick for one more) under the editor: your own shell, in the project's folder. A place named in it
  (`src/app.sur:12:4`) is a link, Command-K clears it, and `vim`, `less` and `top` have the whole of it.
- **Shows two files side by side** (Command-\\, or *Open at the Right* in the menu of a file): a tab goes to the half you are
  in, Command-1 and Command-2 go to the left and the right one, and the edge between them moves.
- **Writes the frame of code for a short word**: `fun`, `for`, `iflet`, `when`, `test`, `struct` and others at the start of a line, then
  Tab, or choose it in the list. Tab goes on to the next place to fill in, Shift-Tab back, Escape stops. Extensions bring more.
- **Takes extensions** (Shift-Command-X): languages, themes, snippets, and commands that run a program on the text. See
  [EXTENSIONS.md](EXTENSIONS.md).
- **Has one page of settings** (Command-comma): light or dark, the theme, the size of the text, whether long lines wrap, and the
  keys of every command. Press the keys of a command to give it others: if another one has them it says which, and
  pressed again they are taken from it. Delete takes them away, and the arrow beside them brings the first ones back.
- **Tells where the time of a program goes** (Run and Measure, Control-Option-M; on a Mac): it runs for ten seconds at most, and what
  each function took stands beside it and in a list, those with the most work of their own first. It is the program as it always
  runs, so a small function that the compiler put into its caller counts as part of that. Waiting is not counted.
- **Shows a small picture of the text** beside the scroll bar, with what changed since the last commit, what was found and what is wrong:
  press it to go there, or drag the part in view. The settings turn it off; an editor that is too narrow goes without.
- Keeps the first lines of the type and the function in view at the top while their text is scrolled; a press on one goes there. The
  settings turn it off.
- Folds what is indented under a line (the mark by its number), and wraps long lines if you like (Option-Z; those of prose
  always).
- Looks like its icon: white on ink, with what is chosen in the light. Or ink on paper, or as the Mac is (the *View* menu).
- Makes, renames, moves and trashes files (right click in the tree), and opens each project as you left it, each file at the line you were in.

- **Keeps bookmarks** (Option-Command-K in a line; a small flag stands by it): Option-Command-J goes to the next one, in any file, with Shift to the
  one before, and Option-Shift-Command-K lists them. They move with the text, are found again when another program wrote
  above them, and are kept with the project.
- **Debugs a program** (Shift-Command-D): press the number of a line, or F9, and the program stops there. *Debugger* in the lower
  panel shows the variables of each function in its list, whose parts open; F10 steps over a line, F11 into a function, Shift-F11 out
  of it, F5 goes on, and F6 pauses. While it stands still, the values stand beside the lines that name them, and a variable or field under the pointer shows its own. A line can stop only if something holds (Shift-F9), or only write something without stopping
  (Option-F9: `count is {count}`). A panic stops the program where it happened. It debugs the file in front if that has a `main`, else the project. The
  stops are kept with the project. It needs a Suraes with `suraes dap`. An app is
  debugged on the device chosen for it (the button beside *Run* that says where it runs, or Shift-Command-R): this computer, an iOS simulator, an iPhone, an Android emulator, an Android phone or the browser;
  of several, on the first of these. An iPhone has to be on a cable.
- **Goes back in time** (Shift-F5): *Record Every Line* runs the program line by line and keeps how each was, from the first line or
  from where it stands, to the next stop, a panic, a pause or the end, 10,000 lines at a time. The timeline in *Debugger* and Shift-F10 go back, the
  other steps go forward again, and the code shows the values as they were then. What the line before changed is marked, and the
  clock beside a variable goes to the line that gave it its value. What was recorded can still be looked at when the program has ended.
- **Shows what each line does, live** (Control-Option-L, *Live* above the text): the program runs again out of sight at each save, and
  beside each line stand the values it gave (`sum = 2, 6, 12 … 72`), what a function was given, how often a line ran, and where it
  panicked. It is for programs with a `main` that end soon: a run is ended after 10,000 lines or 5 seconds. It is off until
  it is turned on for a file, as the program really runs, with all that it does.
- **Shows the colours in the text**: a thin bar of its colour stands under every `#rgb`, `#rrggbb` or `#rrggbbaa`, in the strings of `.sur`
  files and anywhere in CSS, SVG, JSON, TOML, Markdown and HTML. A press on it opens a card with a square of saturation and brightness, strips of hue
  and opacity, the hex, and the colours the project already uses. It writes into the text as you move, as one step to undo; Escape
  brings the old colour back.
- **Has a page of packages** (Control-Shift-I): what suraes.toml depends on, and whether a newer version is released; and all packages there
  are, to add with a press. It reads the same list as `suraes add`. A package shows its README when its source is on the computer.
- **Shows GitHub** (Option-Shift-Command-G), through your own `gh`: the open pull requests with their checks and files, the last 30 runs with
  the failed part of the log, whose places can be pressed, and the open issues. It only reads; *Check Out* takes the branch of a pull request when
  nothing is uncommitted. The status bar has the newest run of the branch, asked for at most once a minute while the window is in front.
- **Shows data as tables**: a CSV or TSV file beside its text (Shift-Command-V), sorted by a press on a column and narrowed by words, without a change
  to the file; and SQLite files with their tables, 200 rows at a time and more as you scroll, and a `SELECT` of your own. They are only read.
- **Themes to choose from** (Option-Command-T): its own, six more that come with it, by day and by night, and those of extensions. The whole
  IDE wears each as you move through the list; Return keeps it, and Escape brings back the one before.
- **Draws the map of the project** (Control-Shift-K): every module as a card with its lines, coloured by folder, from `main` at the top down to
  what imports nothing, with a thin line for each import. Drag to move, scroll or pinch to zoom; pointing at a card lights what it imports
  and what imports it, and a press opens the file. Modules that import each other in a ring are red.
- **Draws the graph of the commits** (Shift-Command-Y): all branches as coloured lanes with their names and tags, 500 commits and more as you
  scroll, narrowed by words. A commit shows its files, and each file opens in the comparison.
- **Sends requests** written in a `.http` file: `GET url`, headers, an empty line, the body, `###` between two, `@name = value` and
  `{{name}}`, `{{$env NAME}}` for a variable of the environment. The sign beside one, or Control-Option-R in it, sends it; nothing is sent by
  itself. *Answer* in the lower panel has the status, the time, the body (JSON laid out) or the headers, and the last 20 answers.
- **Runs with what you give it** (*Run With…*, Option-Shift-Command-R): arguments, variables, the folder and what the program reads, kept for
  each project and program; Run and Debug use them too. A variable that holds a secret shows as dots, and none of it is written in the project.
- **Runs the tasks of a project** (Option-Shift-Command-T, the last one again with Control-Option-T): those of a `tasks.toml`
  (`run`, `about`, `in`, `after`), of package.json, a Makefile and a justfile.
- **Has the documentation, without a network** (Shift-F1; F1 for the name at the caret): the standard library, the packages of the project and
  its own modules, with one field to search them all, back and forward, and *Go to Its Code* for a module of the project.
- **Opens recent projects** (Option-Command-O) and makes new ones (*New Project…*).
- **Shows only the text** (Control-Option-Z), in the middle, with the block of the caret bright and the rest dim.
- **Works on whole lines**: move, duplicate (Option-Shift-Down), delete, join (Control-J), sort, drop doubles, reverse, trim; and writes names
  in upper, lower, camel or snake case.
- **Hears Vim keys** (off until turned on: *Vim Keys* in the View menu, or Settings): normal, insert and visual modes, with the mode in the status
  bar; counts, motions, operators (`d c y > < =`) with text objects (`iw a" i( a{ ip`), `.`, `/ n N * #`, and `:w :q :wq :12`. Each command
  is one step of undo, and so is what is typed in insert mode. Keys with Command stay as they are.
- **Changes the history of Git**: on a commit in the graph, by its buttons or a right-click, make a branch or a tag there, take the commit
  (cherry-pick), undo it with a new one (revert), or go back to it, with your files kept. *Changes* adds to the last commit or takes it back.
  *Rearrange the Last Commits…* in the Git menu lists what is not pushed yet: move (Option-Up, Option-Down), reword, join, leave out, then
  one button does it, and another puts it back as it was. What is pushed is locked, and nothing here pushes or forces.
- **Shows the health of the project** (Control-Shift-H): what seems unused, and why; code written twice, side by side; the longest and most
  tangled functions; the largest files, and those that change most. A press goes there. A row can be hidden, and there is no score.
- **Shows any other file as bytes**: sixteen in a line with their letters, what the picked ones are as numbers, what kind of file it seems
  to be, and a search for a text or for bytes (`7f 45 4c`). It is only shown, never written.
- **Has scratch pads** (*New Scratch*, Option-Shift-Command-N): a small program beside the project, where each line shows what it does as you
  write, and Command-R runs it. When the project is a library, it can be imported there. They stay until you put them in the Trash
  (*Scratches…* lists them), and *Keep This Scratch in the Project…* makes a file of one.
- **Completes behind a value**: `xs.for` becomes `for x in xs { }`, and so do `.if`, `.iflet`, `.letelse`, `.let`, `.var`, `.while`, `.when`,
  `.whenok`, `.return`, `.print`, `.assert`, `.not`, `.paren` and `.string`, each one step of undo.
- **Moves code to another file** (*Move to Another File…*, Option-Shift-Command-M): the function, type, constant or extension at the caret goes
  with its comment and the imports it needs, and every file that used it gets its import put right. It says no, and why, when two files would
  import each other.
- **Changes the parameters of a function** (Option-Shift-Command-P) and all its calls: move, rename, retype, add (with a default, or a value
  written at each call) and remove. A call it cannot be sure of is listed and left. This and the move show file by file what changes before
  anything is written, and *Take Back the Last Rename or Replace* undoes either in one step.
- **Finds and replaces by the shape of code** (the `$a` beside the field of *Find in Files*): `assertEq($a, true)` finds every such call however
  it is laid out, and `assert($a)` takes its place. `$a` is one expression, the same name twice is the same code, `$$rest` is any number of
  arguments or statements, and `$_` one that is not kept. Texts and comments are left alone.
- **Reviews a pull request** (*Review* on one in the GitHub tab): its files with a tick for each that was read, which goes when the file changes
  again, and each compared as the pull request has it, without going to its branch. Comments stand under their lines with their answers, and
  settled ones are folded. A press on a line's number (or Option-Command-C) writes a draft, which stays on this computer until *Send Review…*
  shows all of them and sends them as one: a comment, an approval, or a wish for changes. Option-F8 goes to the next change, Option-F7 to the
  next file that was not read.

What comes next, running on phones and in the browser with hot reload, is in [PLAN.md](PLAN.md).

## How it is made

| Folder | What is in it |
|---|---|
| `src/domain/` | What only computes: matching names, places in a text, paths, what changed between two texts, what Git says, a terminal's screen |
| `src/data/` | The disk, the language server, the preview, Git, the shell and the tools as child processes, what is remembered |
| `src/workbench/` | The one screen: `contract` (state, intents, effects), `reducer` (pure), `store` (does the effects), `view` and `components/` |

The texts are not in the state: an editor's buffer is changed in place, and `workbench/documents.sur` keeps those.
The tests drive the whole workbench without a window, with a real language server, on a project in a temporary
folder.
