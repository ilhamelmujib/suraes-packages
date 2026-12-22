# Public API inventory

Generated from `ui/src/lib.sur` on 22 December 2026: **187 public functions** and 4 public classes.
Not yet frozen — this is the review list for [WP-16: A stable API](docs/multiplatform/work-packages.md#wp-16-a-stable-api).
The owner accepts or renames each name here; once accepted, removing a public parameter turns CI red.

## Policy and the checked list

`ui/API.txt` holds every public signature in the package, one per line as `module<TAB>signature`,
written from `suraes doc` (so it is the compiler's reading of the source, not a list kept by
hand). On 22 December 2026 it has 1,154 signatures across the modules, 187 of them in `lib.sur`.

    sh ui/tools/api.sh            # write it after a change
    sh ui/tools/api.sh --check    # what CI runs (.ci/mobile.sh)

A change to that file is a decision, not an accident: the diff is the review, and removing a
public parameter, renaming a function or changing a default turns the build red until the change
is written down and the file regenerated. This was checked on 22 December 2026 by removing
`a: Int = 255` from `rgba` (the check printed the one-line diff and exited 1) and restoring it.

While the version is 0.x a minor release may break a name, with the change in `CHANGELOG.md`
under "Changed" or "Removed". From 1.0 a public name is deprecated for one minor version before
it goes: it keeps working, the documentation says what replaces it, and the compiler warns when
it is used.

Still open: the owner has not read and accepted this list; each public function is meant to have
one runnable example (on 22 December 2026 `suraes doc src --check` reports 515 documentation
problems, mostly missing documentation on the constants of `ucd.sur` and `webptables.sur`); and
nobody who has never used suraes has built a three-screen app from the documentation alone.


## Public functions

- `109:public fun rgba(r: Int, g: Int, b: Int, a: Int = 255) -> Int = raster.rgba(r, g, b, a) `
- `115:public fun signal[T](v: T) -> Signal[T] = keep.adopt(Signal(value=v)) `
- `124:public fun animated(v: Double) -> Animated = anim.animated(v) `
- `128:public fun mixColor(a: String, b: String, k: Double) -> String = paint.colorText(paint.mixPx(paint.color(a, 0xff000000), paint.color(b, 0xff000000), k)) `
- `137:public fun theme(mode: String = "system") { themes.choose(mode) } `
- `144:public fun accentColor(c: String) { themes.chooseAccent(c) } `
- `149:public fun isDark() -> Bool = themes.dark() `
- `153:public fun textScale() -> Double = themes.textScale()  // ------------------------------------------------------------------------------ views `
- `161:public fun column(children: [Node], gap: Int = 0, padding: Int = 0, align: String = "stretch", bg: String = "", radius: Int = 0, border: String = "", shadow: Int = 0, gradient: String = "", flex: Int = 0, height: Int = -1, width: Int = -1, key: String = "", label: String = "") -> Node =`
- `169:public fun row(children: [Node], gap: Int = 0, padding: Int = 0, align: String = "stretch", bg: String = "", radius: Int = 0, border: String = "", shadow: Int = 0, gradient: String = "", flex: Int = 0, height: Int = -1, width: Int = -1, key: String = "", label: String = "") -> Node =`
- `176:public fun gradient(from: String, to: String, across: Bool = false) -> String =`
- `184:public fun wrap(children: [Node], gap: Int = 8, runGap: Int = -1, padding: Int = 0, bg: String = "", key: String = "") -> Node =`
- `192:public fun grid(children: [Node], columns: Int = 0, minWidth: Int = 160, gap: Int = 8, runGap: Int = -1, padding: Int = 0, bg: String = "", key: String = "") -> Node =`
- `197:public fun gridColumnsFor(width: Int, minWidth: Int, gap: Int) -> Int =`
- `206:public fun stack(children: [Node], flex: Int = 0, height: Int = -1, width: Int = -1, key: String = "") -> Node =`
- `217:public fun drawUnderBars() { screen.drawUnderBars() } `
- `226:public fun safeArea(child: Node, top: Bool = true, bottom: Bool = true, left: Bool = true, right: Bool = true, bg: String = "", flex: Int = 0, key: String = "") -> Node {`
- `248:public fun align(child: Node, at: String = "center", flex: Int = 0, height: Int = -1, key: String = "") -> Node =`
- `255:public fun center(child: Node, flex: Int = 0, height: Int = -1, key: String = "") -> Node =`
- `261:public fun sized(child: Node, width: Int = -1, height: Int = -1) -> Node {`
- `275:public fun aspect(child: Node, ratio: Double) -> Node {`
- `284:public fun positioned(child: Node, align: String = "center", margin: Int = 16, x: Int = -1, y: Int = -1) -> Node =`
- `290:public fun fab(icon: String, label: String, text: String = "", key: String = "", take onTap: () -> ()) -> Node {`
- `301:public fun divider(vertical: Bool = false, inset: Int = 0, color: String = "divider") -> Node {`
- `316:public fun card(children: [Node], padding: Int = 16, gap: Int = 8, bg: String = "surface", radius: Int = 12, shadow: Int = 0, flex: Int = 0, key: String = "", label: String = "", onTap: (() -> ())? = nil) -> Node { // raised: a shadow instead of the border`
- `332:public fun badge(child: Node, count: Int = 0, dot: Bool = false, label: String = "", color: String = "") -> Node {`
- `350:public fun progress(value: Double, ring: Bool = false, size: Int = 40, color: String = "", track: String = "", label: String = "", key: String = "") -> Node =`
- `358:public fun avatar(name: String, source: ImageSource? = nil, size: Int = 40, key: String = "") -> Node {`
- `367:public fun initials(name: String) -> String {`
- `385:public fun avatarColor(name: String) -> String {`
- `397:public fun scroll(children: [Node], gap: Int = 0, padding: Int = 0, align: String = "stretch", bg: String = "", flex: Int = 1, height: Int = -1, key: String = "", label: String = "", refreshing: Bool = false, onRefresh: (() -> ())? = nil, ref: ScrollRef? = nil, onScroll: ((Double) -> ())? = nil) -> Node =`
- `425:public fun list(count: Int, itemHeight: Int = 0, gap: Int = 0, padding: Int = 0, bg: String = "", flex: Int = 1, height: Int = -1, key: String = "", label: String = "", refreshing: Bool = false, headers: [Int] = [], onRefresh: (() -> ())? = nil, onEnd: (() -> ())? = nil, ref: ScrollRef? = nil, onScroll: ((Double) -> ())? = nil, take build: (Int) -> Node) -> Node {`
- `436:public fun lazyGrid(count: Int, columns: Int = 2, itemHeight: Int = 160, gap: Int = 8, padding: Int = 0, flex: Int = 1, height: Int = -1, key: String = "", take build: (Int) -> Node) -> Node {`
- `462:public fun hlist(count: Int, itemWidth: Int = 140, height: Int = 160, gap: Int = 0, padding: Int = 0, bg: String = "", key: String = "", label: String = "", take build: (Int) -> Node) -> Node =`
- `472:public fun scrollRef() -> ScrollRef = ScrollRef() `
- `480:public fun fieldRef() -> FieldRef = FieldRef() `
- `487:public fun adaptive(flex: Int = 0, height: Int = -1, key: String = "", take build: (Int) -> Node) -> Node =`
- `496:public fun interceptBack(take onBack: () -> ()) -> Node {`
- `506:public fun after(seconds: Double, take f: () -> ()) -> Timer = timer.after(seconds, f) `
- `513:public fun every(seconds: Double, take f: () -> ()) -> Timer = timer.every(seconds, f) `
- `535:public fun text(s: String, size: Int = 0, bold: Bool = false, color: String = "", style: String = "body", flex: Int = 0, key: String = "", label: String = "", align: String = "", maxLines: Int = 0, italic: Bool = false, underline: Bool = false, strike: Bool = false, lineHeight: Double = 0.0, font: String = "", weight: Int = 0, letterSpacing: Double = 0.0) -> Node {`
- `546:public fun textStyle(name: String, size: Int, bold: Bool = false, color: String = "", font: String = "", weight: Int = 0, letterSpacing: Double = 0.0) =`
- `558:public fun useFont(name: String, files: [String]) -> Bool = fonts.use(name, files) `
- `565:public fun defaultFont(name: String) { fonts.setMain(name) } `
- `580:public fun transform(child: Node, dx: Double = 0.0, dy: Double = 0.0, scale: Double = 1.0, rotate: Double = 0.0) -> Node {`
- `597:public fun appear(child: Node, from: String = "fade", duration: Double = 0.25, to: String = "") -> Node {`
- `606:public fun opacity(child: Node, value: Double) -> Node {`
- `617:public fun button(s: String, size: Int = 17, color: String = "", bg: String = "", style: String = "text", icon: String = "", enabled: Bool = true, radius: Int = 8, flex: Int = 0, key: String = "", label: String = "", take onTap: () -> ()) -> Node =`
- `625:public fun listItem(title: String, subtitle: String = "", leading: Node? = nil, trailing: Node? = nil, padding: Int = 12, key: String = "", label: String = "", onTap: (() -> ())? = nil) -> Node {`
- `666:public fun field(value: String, placeholder: String = "", flex: Int = 0, key: String = "", label: String = "", keyboard: String = "text", autocorrect: Bool = true, returnKey: String = "return", minLines: Int = 1, maxLines: Int = 1, onSubmit: ((String) -> ())? = nil, autofocus: Bool = false, ref: FieldRef? = nil, onFocus: ((Bool) -> ())? = nil, maxLength: Int = 0, filter: ((String) -> String)? = nil, enabled: Bool = true, readOnly: Bool = false, take onChange: (String) -> ()) -> Node =`
- `673:public fun checkbox(checked: Bool, label: String = "", size: Int = 17, key: String = "", take onChange: (Bool) -> ()) -> Node =`
- `680:public fun toggle(on: Bool, label: String = "", size: Int = 17, key: String = "", take onChange: (Bool) -> ()) -> Node =`
- `687:public fun radio(selected: Bool, label: String = "", key: String = "", take onSelect: () -> ()) -> Node {`
- `701:public fun radioGroup(options: [String], selected: Int, key: String = "", take onChange: (Int) -> ()) -> Node {`
- `718:public fun segmented(options: [String], selected: Int, key: String = "", take onChange: (Int) -> ()) -> Node {`
- `738:public fun stepper(value: Int, min: Int = 0, max: Int = 100, step: Int = 1, label: String = "", key: String = "", take onChange: (Int) -> ()) -> Node {`
- `752:public fun chip(label: String, selected: Bool = false, icon: String = "", key: String = "", onTap: (() -> ())? = nil, onRemove: (() -> ())? = nil) -> Node {`
- `796:public fun stars(value: Double, max: Int = 5, size: Int = 28, gap: Int = 4, color: String = "#f59e0b", label: String = "Rating", key: String = "") -> Node {`
- `812:public fun rating(value: Double, max: Int = 5, size: Int = 28, gap: Int = 4, color: String = "#f59e0b", label: String = "Rating", key: String = "", take onChange: (Int) -> ()) -> Node {`
- `879:public fun pinField(value: String, length: Int = 6, secure: Bool = false, keyboard: String = "number", boxSize: Int = 48, gap: Int = 8, label: String = "Code", key: String = "", onComplete: ((String) -> ())? = nil, take onChange: (String) -> ()) -> Node {`
- `912:public fun tagsField(tags: [String], draft: String, placeholder: String = "", label: String = "Tags", key: String = "", take onChange: ([String], String) -> ()) -> Node {`
- `957:public fun calendar(month: String, selected: String = "", marked: [String] = [], onMonth: ((String) -> ())? = nil, key: String = "", take onPick: (String) -> ()) -> Node {`
- `1012:public fun timeline(steps: [TimelineStep], key: String = "") -> Node {`
- `1062:public fun treeView(items: [TreeItem], expanded: [String] = [], selected: String = "", onToggle: ((String) -> ())? = nil, key: String = "", take onPick: (String) -> ()) -> Node {`
- `1106:public fun toggled(ids: [String], id: String) -> [String] {`
- `1124:public fun pagination(page: Int, pages: Int = 1, key: String = "", take onChange: (Int) -> ()) -> Node {`
- `1151:public fun breadcrumbs(items: [String], key: String = "", take onTap: (Int) -> ()) -> Node {`
- `1176:public fun avatarGroup(names: [String], max: Int = 4, size: Int = 32, overlap: Int = 10, key: String = "") -> Node {`
- `1209:public fun countdown(until: Double, size: Int = 17, bold: Bool = false, color: String = "", label: String = "Time left", key: String = "", onDone: (() -> ())? = nil) -> Node {`
- `1223:public fun nowSeconds() -> Double = anim.wallNow() `
- `1242:public fun chatView(messages: [ChatMessage], padding: Int = 12, key: String = "") -> Node {`
- `1292:public fun chatComposer(draft: String, placeholder: String = "Message", key: String = "", take onChange: (String, String) -> ()) -> Node {`
- `1345:public fun kanban(columns: [KanbanColumn], drag: Signal[KanbanDrag], columnWidth: Int = 260, cardHeight: Int = 76, gap: Int = 12, key: String = "", take onMove: (KanbanMove) -> ()) -> Node {`
- `1441:public fun kanbanMoved(columns: [KanbanColumn], m: KanbanMove) -> [KanbanColumn] {`
- `1486:public fun signaturePad(strokes: [[Double]], height: Int = 180, color: String = "text", lineWidth: Double = 2.5, placeholder: String = "Sign here", label: String = "Signature", key: String = "", take onChange: ([[Double]]) -> ()) -> Node {`
- `1539:public fun slider(value: Double, min: Double = 0.0, max: Double = 1.0, step: Double = 0.0, label: String = "", key: String = "", take onChange: (Double) -> ()) -> Node {`
- `1554:public fun rangeSlider(low: Double, high: Double, min: Double = 0.0, max: Double = 1.0, step: Double = 0.0, label: String = "", key: String = "", take onChange: (Double, Double) -> ()) -> Node {`
- `1605:public fun dropdown(options: [String], selected: Int, placeholder: String = "Choose…", label: String = "", key: String = "", take onChange: (Int) -> ()) -> Node {`
- `1619:public fun menuButton(options: [String], icon: String = "more_vert", label: String = "More", key: String = "", take onPick: (Int) -> ()) -> Node {`
- `1631:public fun contextMenu(child: Node, options: [String], onTap: (() -> ())? = nil, label: String = "", key: String = "", take onPick: (Int) -> ()) -> Node {`
- `1642:public fun tooltip(child: Node, message: String, key: String = "") -> Node {`
- `1661:public fun actionSheet(options: [String], title: String = "", destructive: Int = -1, take onDismiss: () -> () = noop, take onPick: (Int) -> ()) -> Node {`
- `1684:public fun snackbar(message: String, action: String = "", seconds: Double = 4.0, take onAction: () -> () = noop, take onDismiss: () -> ()) -> Node {`
- `1705:public fun link(s: String, url: String, size: Int = 0, key: String = "", onTap: (() -> ())? = nil) -> Node {`
- `1716:public fun dateField(value: String, placeholder: String = "Pick a day", label: String = "", key: String = "", take onChange: (String) -> ()) -> Node {`
- `1729:public fun timeField(value: String, placeholder: String = "Pick a time", step: Int = 5, label: String = "", key: String = "", take onChange: (String) -> ()) -> Node {`
- `1753:public fun searchBar(query: String, placeholder: String = "Search", suggestions: [String] = [], onPick: ((String) -> ())? = nil, onSubmit: ((String) -> ())? = nil, key: String = "", take onChange: (String) -> ()) -> Node {`
- `1773:public fun autocomplete(value: String, options: [String], placeholder: String = "", limit: Int = 5, label: String = "", onPick: ((String) -> ())? = nil, key: String = "", take onChange: (String) -> ()) -> Node {`
- `1812:public fun openUrl(url: String) -> Bool = openurl.open(url) `
- `1819:public fun expandable(title: String, open: Bool = false, children: [Node] = [], key: String = "", take onToggle: (Bool) -> ()) -> Node {`
- `1833:public fun emptyState(icon: String, title: String, message: String = "", action: Node? = nil, flex: Int = 0, key: String = "") -> Node {`
- `1849:public fun errorState(message: String, title: String = "Something went wrong", flex: Int = 0, key: String = "", take onRetry: () -> ()) -> Node =`
- `1857:public fun skeleton(width: Int = -1, height: Int = 16, radius: Int = 6, shimmer: Bool = true) -> Node {`
- `1866:public fun skeletonItem(key: String = "") -> Node {`
- `1878:public fun section(children: [Node], title: String = "", footer: String = "", key: String = "") -> Node {`
- `1901:public fun form(children: [Node], padding: Int = 16, key: String = "") -> Node =`
- `1909:public fun formField(label: String, input: Node, error: String = "", help: String = "", key: String = "") -> Node {`
- `1936:public fun spinner(size: Int = 24, color: String = "", key: String = "", label: String = "Loading") -> Node =`
- `1945:public fun icon(name: String, size: Int = 24, color: String = "", label: String = "", key: String = "") -> Node =`
- `1953:public fun iconButton(name: String, label: String, size: Int = 24, color: String = "", key: String = "", take onTap: () -> ()) -> Node {`
- `1961:public fun iconNames() -> [String] = icons.names() `
- `1967:public fun tabBar(titles: [String], selected: Int, top: Bool = false, bg: String = "", take onSelect: (Int) -> ()) -> Node {`
- `1997:public fun tabs(screens: [(String, () -> Node)], top: Bool = false, bg: String = "") -> () -> Node {`
- `2027:public fun tabNavigator(titles: [String], top: Bool = false, bg: String = "") -> Navigator {`
- `2039:public fun spacer() -> Node = Node(kind="box", flex=1) `
- `2044:public fun hscroll(children: [Node], gap: Int = 0, padding: Int = 0, bg: String = "", height: Int = -1, key: String = "", label: String = "") -> Node =`
- `2051:public fun pressable(child: Node, radius: Int = 0, key: String = "", label: String = "", onTap: (() -> ())? = nil, onLongPress: (() -> ())? = nil, onDoubleTap: (() -> ())? = nil) -> Node =`
- `2057:public fun swipeable(child: Node, key: String = "", behind: Node? = nil, take onDismiss: () -> ()) -> Node {`
- `2068:public fun swipeActions(child: Node, actions: [Node], actionWidth: Int = 80, key: String = "") -> Node {`
- `2082:public fun draggable(child: Node, key: String = "", take onDrag: (Drag) -> ()) -> Node =`
- `2096:public fun dragSource(child: Node, data: String, hold: Bool = true, radius: Int = -1, enabled: Bool = true, flex: Int = 0, key: String = "", label: String = "") -> Node =`
- `2105:public fun dropTarget(child: Node, accepts: ((String) -> Bool)? = nil, onOver: ((Bool) -> ())? = nil, radius: Int = -1, enabled: Bool = true, flex: Int = 0, key: String = "", label: String = "", take onDrop: (Dropped) -> ()) -> Node =`
- `2114:public fun image(source: ImageSource, width: Int = -1, height: Int = -1, fit: String = "contain", radius: Int = 0, bg: String = "", flex: Int = 0, key: String = "", onTap: (() -> ())? = nil) -> Node =`
- `2118:public fun imageFile(path: String) -> ImageSource = ImageSource.file(path) `
- `2122:public fun imageBytes(b: [UInt8]) -> ImageSource = ImageSource.bytes(b) `
- `2130:public fun imageUrl(u: String) -> ImageSource = ImageSource.url(u) `
- `2134:public fun asset(name: String) -> ImageSource = ImageSource.asset(name) `
- `2138:public fun decodeImage(data: [UInt8], checkCrc: Bool = true) -> Result[Image, ImageError] = imagecache.decode(data, checkCrc=checkCrc) `
- `2143:public fun appBar(title: String, back: Bool = true, bg: String = "", color: String = "", actions: [Node] = []) -> Node {`
- `2166:public fun pages(count: Int, page: Int, height: Int = 0, flex: Int = 1, key: String = "", label: String = "", take onPage: (Int) -> () = ignoreIndex, take build: (Int) -> Node) -> Node {`
- `2179:public fun pageDots(count: Int, page: Int, key: String = "") -> Node {`
- `2195:public fun carousel(count: Int, itemWidth: Int = 260, height: Int = 180, gap: Int = 12, padding: Int = 16, key: String = "", label: String = "", take build: (Int) -> Node) -> Node {`
- `2205:public fun stickyHeader(child: Node) -> Node {`
- `2222:public fun largeTitleScreen(title: String, content: [Node], leading: Node? = nil, actions: [Node] = [], search: Node? = nil, gap: Int = 0, bg: String = "", key: String = "") -> Node {`
- `2258:public fun reorderableList(rows: [Node], gap: Int = 0, handle: String = "menu", key: String = "", take onMove: (Int, Int) -> ()) -> Node {`
- `2281:public fun pinchable(child: Node, key: String = "", take onPinch: (Pinch) -> ()) -> Node =`
- `2289:public fun zoomable(child: Node, maxZoom: Double = 4.0, flex: Int = 0, height: Int = -1, key: String = "") -> Node {`
- `2300:public fun hero(tag: String, child: Node) -> Node {`
- `2310:public fun drawing(width: Int = -1, height: Int = 200, flex: Int = 0, label: String = "", key: String = "", take draw: (Pen) -> ()) -> Node {`
- `2320:public fun shortNumber(v: Double) -> String {`
- `2337:public fun axisSteps(lo: Double, hi: Double, count: Int = 4) -> (Double, Double, Int) {`
- `2498:public fun lineChart(series: [[Double]], labels: [String] = [], names: [String] = [], colors: [String] = CHART_COLORS, height: Int = 200, dots: Bool = true, picked: Int = -1, onPick: ((Int) -> ())? = nil, key: String = "", label: String = "") -> Node {`
- `2591:public fun barChart(values: [Double], labels: [String] = [], color: String = "accent", height: Int = 200, picked: Int = -1, onPick: ((Int) -> ())? = nil, key: String = "", label: String = "") -> Node {`
- `2641:public fun pieChart(values: [Double], labels: [String] = [], colors: [String] = CHART_COLORS, size: Int = 160, donut: Bool = true, key: String = "", label: String = "") -> Node {`
- `2693:public fun gauge(value: Double, min: Double = 0.0, max: Double = 100.0, title: String = "", unit: String = "", size: Int = 140, color: String = "accent", key: String = "") -> Node {`
- `2724:public fun colorPicker(selected: String, colors: [String] = PICKER_COLORS, size: Int = 36, key: String = "", take onPick: (String) -> ()) -> Node {`
- `2743:public fun colorMixer(value: String, width: Int = 280, height: Int = 180, key: String = "", take onPick: (String) -> ()) -> Node {`
- `2797:public fun hsvOf(code: String) -> (Double, Double, Double) {`
- `2823:public fun hexOfHsv(h: Double, s: Double, v: Double) -> String {`
- `2863:public fun span(s: String, bold: Bool = false, size: Int = 0, color: String = "", bg: String = "", underline: Bool = false, strike: Bool = false, link: String = "", italic: Bool = false, font: String = "", weight: Int = 0, letterSpacing: Double = 0.0) -> Span =`
- `2871:public fun richText(spans: [Span], size: Int = 17, color: String = "", padding: Int = 0, flex: Int = 0, key: String = "", label: String = "", onLink: ((String) -> ())? = nil) -> Node {`
- `2892:public fun selectableText(s: String, size: Int = 17, bold: Bool = false, color: String = "", key: String = "", font: String = "") -> Node {`
- `2904:public fun copyText(s: String) -> Bool = clipboard.copy(s) `
- `2907:public fun pastedText() -> String = clipboard.paste() `
- `2923:public fun tableOrder(rows: [[String]], col: Int, ascending: Bool, numeric: Bool) -> [Int] {`
- `2948:public fun table(columns: [String], rows: [[String]], sortColumn: Int = -1, ascending: Bool = true, widths: [Int] = [], striped: Bool = true, key: String = "", label: String = "", onSort: ((Int, Bool) -> ())? = nil, onRow: ((Int) -> ())? = nil) -> Node {`
- `3029:public fun markdownView(src: String, size: Int = 17, safe: Bool = false, key: String = "", onLink: ((String) -> ())? = nil) -> Node {`
- `3039:public fun share(text: String, subject: String = "") -> Bool = device.share(text, subject) `
- `3045:public fun haptic(kind: String = "light") -> Bool = device.haptic(kind) `
- `3050:public fun shareButton(text: String, subject: String = "", title: String = "Share", iconOnly: Bool = false, key: String = "") -> Node {`
- `3068:public fun splitView(list: Node, detail: Node, showDetail: Bool = false, minWidth: Int = 720, listWidth: Int = 320, flex: Int = 1, key: String = "") -> Node =`
- `3076:public fun navigationRail(items: [(String, String)], selected: Int, bg: String = "", key: String = "", take onSelect: (Int) -> ()) -> Node {`
- `3097:public fun drawer(content: [Node], take onDismiss: () -> ()) -> Node =`
- `3105:public fun drawerSwipe(take onOpen: () -> ()) -> Node {`
- `3115:public fun fullScreenSheet(content: [Node], title: String = "", actions: [Node] = [], take onDismiss: () -> ()) -> Node {`
- `3131:public fun popover(child: Node, take content: () -> Node, key: String = "") -> Node {`
- `3152:public fun wizard(steps: [String], current: Int, content: Node = Node(kind="box"), key: String = "", take onStep: (Int) -> ()) -> Node {`
- `3178:public fun navigator(take root: () -> Node) -> Navigator = Navigator.make(root) `
- `3185:public fun emptyNavigator() -> Navigator = Navigator.empty() `
- `3197:public fun storage(name: String = "") -> Result[Storage, Error] = store.open(appDataDir(name))  @cfg("android")`
- `3266:public fun secureStorage() -> SecureStorage = secure.open(appService())  @cfg("android")`
- `3293:public fun background[T](take work: () -> T, take done: (T) -> ()) { work.background(work, done) } `
- `3309:public fun dialog(title: String, message: String = "", content: [Node] = [], actions: [Node] = [], take onDismiss: () -> ()) -> Node {`
- `3337:public fun sheet(content: [Node], stops: [Double] = [], stop: Int = 0, onStop: ((Int) -> ())? = nil, take onDismiss: () -> ()) -> Node {`
- `3356:public fun toast(message: String) { work.toast(message) }  // ------------------------------------------------------------------------------ running `
- `3364:public fun run(take render: () -> Node) {`
- `3378:public fun permission(kind: String) -> String = permissions.status(kind) `
- `3385:public fun askPermission(kind: String, take done: (String) -> ()) = permissions.ask(kind, done) `
- `3388:public fun openAppSettings() -> Bool = permissions.openSettings() `
- `3396:public fun notify(title: String, body: String = "", link: String = "", after: Double = 0.0, id: String = "") -> String =`
- `3400:public fun cancelNotification(id: String) = notes.cancel(id) `
- `3404:public fun registerForPush(take done: (String) -> ()) = notes.registerForPush(done) `
- `3412:public fun pickPhoto(maxSize: Int = 2048, take done: (String) -> ()) = photo.pickPhoto(maxSize, done) `
- `3417:public fun takePhoto(maxSize: Int = 2048, take done: (String) -> ()) = photo.takePhoto(maxSize, done) `
- `3421:public fun canAuthenticate() -> Bool = auth.canAuthenticate() `
- `3428:public fun authenticate(reason: String, take done: (String) -> ()) = auth.authenticate(reason, done) `
- `3435:public fun locate(take done: (Location?) -> ()) = geo.locate(done) `
- `3439:public fun linkRoute(url: String) -> (String, String)? = nav.linkRoute(url) `
- `3444:public fun startNavigator(n: Navigator) {`
- `3455:public fun holdLink(url: String) = links.hold(url) `
- `3458:public fun holdState(text: String) = links.holdState(text) `
- `3463:public fun runNavigator(n: Navigator) {`
- `3479:public fun runAgent() { // before anything prints: stdout is the protocol's`
- `3501:public fun runDev() {`
- `3523:public unsafe fun devAccept(kind: Int, l: Int) -> Int = reload.accept(kind, l) `
- `3527:public fun window(title: String, width: Int, height: Int) { macos.configure(title, width, height) } `
- `3535:public fun systemText() -> Text {`

## Public classes
- `1050:public class TreeItem {`
- `1309:public class KanbanCard {`
- `1316:public class KanbanColumn {`
- `1324:public class KanbanDrag {`

