# ui roadmap

What stands between this package and apps in the stores (packaging, signing, crash reports,
CI, devices), with release gates and work packages, is in
[docs/multiplatform/PRD.md](../docs/multiplatform/PRD.md).

Where the ui package goes next, and why. It is based on what Flutter, Compose Multiplatform
(Kotlin Multiplatform), React Native, Jetpack Compose and SwiftUI offer today (December
2026), and on where Suraes can be ahead of them. The sources are at the end.

## Where the others are

| | How it draws | Language | Hot reload | Platform APIs | Notes |
|---|---|---|---|---|---|
| Flutter | its own pixels (Impeller) | Dart | stateful; on devices | plugins with Kotlin/Swift code inside | 2026 priorities: finish Impeller on Android, Wasm on the web, full-stack Dart, AI agents driving hot reload |
| Compose Multiplatform | its own pixels (Skia) on iOS, Jetpack Compose on Android | Kotlin | Compose Hot Reload 1.0 (bundled since 1.10); its documentation describes a desktop target, not an iOS device | `expect`/`actual` in Kotlin, Swift for what Kotlin cannot reach | iOS stable since 1.8.0 (May 2025); Compose UI adds about 9 MB to an iOS app (published by JetBrains, May 2025; not measured by us) |
| React Native | the platform's own views | JavaScript/TypeScript | Fast Refresh | native modules (Kotlin/Swift), Expo modules | New Architecture is the only one since 0.82; Hermes; upgrades are a known pain |
| Jetpack Compose | Android's own toolkit | Kotlin | Live Edit | direct | Android only |
| SwiftUI | Apple's own toolkit | Swift | previews; no hot reload on devices | direct | Apple only |

What every one of them gives an app developer as standard. Most of what this list once held —
animations, gestures, theming, safe areas, the form inputs, styled text, grids, navigation,
and many of the platform APIs — is now done (the tables below mark it done; the platform APIs
are written but have not run on the phones). What is still missing:

- The rest of W7: a date range, a wheel picker, animated list changes, blur, mouse hover and
  cursors, keyboard traversal, less motion when the system asks for it, saying a change aloud.
- Services of the phone (W8): the app's life cycle, connectivity, device and battery info,
  keeping the screen on, orientation, file pickers, sound and speech, sensors, contacts,
  calendar, printing, a review prompt.
- Every language (W9): the system's language and region, plurals, locale formats, a
  right-to-left layout, Indic scripts.
- Tooling: an inspector, a performance overlay, widget and screenshot tests (an agent can
  already drive the running app: `app mcp`).
- Shipping: what stands between this package and the stores (packaging, crash reports, CI,
  devices, a stable API) is in [docs/multiplatform/PRD.md](../docs/multiplatform/PRD.md).

## Where Suraes can be ahead

1. **No second language, ever.** Flutter needs Kotlin/Swift inside plugins; Compose
   Multiplatform and React Native need them for platform APIs. Suraes calls the OS
   directly (C, Objective-C runtime, JNI) from Suraes code, so a platform API is a Suraes
   function with no bridge, no plugin package and no build step in another toolchain.
2. **Small and fast to start.** No VM and no JavaScript engine: the todo example is a 6.26 MB
   debug APK (one ABI) and a 4.17 MB iOS program, measured 22 December 2026
   ([benchmarks](../docs/multiplatform/benchmarks.md)). Flutter and React Native
   apps start at several MB, and Compose adds about 9 MB on iOS (published by JetBrains, May
   2025; not measured by us). This has to be measured
   properly before it is claimed (see phase 3).
3. **Hot reload on real Android devices and the iOS simulator**, with state kept (phase 1).
   Compose Hot Reload's documentation describes a desktop target; SwiftUI has none on devices.
4. **One language from the database to the screen.** Suraes already has the backend packages
   (web, postgres, redis, jobs, auth), and Flutter only lists full-stack Dart as a 2026
   priority. One typed API shared by the server and the app is something none of the four
   others has today.
5. **Made to be driven by AI agents.** The UI can already be scripted (`SURAES_UI_SCRIPT`)
   and read as a screen reader sees it (`SURAES_UI_AXDUMP`). An MCP server on top of those would
   let an agent run the app, tap, type, take screenshots and hot reload.

What Suraes will not do: copy every Material and Cupertino widget twice. One design, with
the platform's habits where they matter (back gesture, keyboard, text selection).

## Widgets

The catalog the others ship, widget by widget, with what Suraes has. Names in the other
columns are Flutter / Compose (Material 3) / SwiftUI. **Wave** says when it comes (see the
plan below): done, W1 to W5.

### Layout

| Suraes | What it is | Flutter / Compose / SwiftUI | Wave |
|---|---|---|---|
| `Column`, `Row`, `Spacer`, flex, gap, padding | one above the other, side by side | Column, Row / Column, Row / VStack, HStack | done |
| `Scroll`, `ListView` (rows of any height) | scrolling, lazy rows | ListView / LazyColumn / ScrollView, List | done |
| `Stack` | children on top of each other, placed by alignment or offsets | Stack, Positioned / Box / ZStack, overlay | done: layers placed by alignment and margin, or at an x, y of their own (`Positioned`) |
| `SafeArea` | the whole UI already keeps out of the bars, the notch and the keyboard; this lets a screen draw under them (a photo to the top edge) and pad what must stay clear | SafeArea / WindowInsets / safeAreaInset | done: `drawUnderBars` and `SafeArea` (checked on the Android 16 emulator and the iOS simulator) |
| row alignment | children of a row at the top, middle, bottom or baseline | crossAxisAlignment / verticalAlignment / alignment | done: stretch, center, top, bottom and baseline (texts) |
| `Wrap` | flows to the next line when full (tags, chips) | Wrap / FlowRow / (Layout) | done |
| `Grid`, lazy grid | fixed or adaptive columns | GridView / LazyVerticalGrid / LazyVGrid, Grid | done: `Grid` (fixed or adaptive) and `LazyGrid` (fixed columns) |
| horizontal `ListView` | sideways scrolling rows (carousels of cards) | ListView horizontal / LazyRow / ScrollView(.horizontal) | done: `Hscroll`, and the lazy `Hlist` (items of one width) |
| `Aspect`, `Center`, `Align`, `Sized` | size and position helpers | AspectRatio, Center, Align, SizedBox / Modifier / aspectRatio, frame | done |
| sticky headers | section headers that stay at the top | SliverPersistentHeader / stickyHeader / Section in List | done: `StickyHeader` in a `Scroll`, `List(headers:)` in a lazy list |
| `Pages` | swipe between full pages | PageView / HorizontalPager / TabView(.page) | done, with `PageDots`; `VerticalPages` up and down |
| `SplitView` | list and detail side by side on wide screens | (adaptive) / ListDetailPaneScaffold / NavigationSplitView | done (one at a time when narrower than `minWidth`) |

### Look

| Suraes | What it is | Flutter / Compose / SwiftUI | Wave |
|---|---|---|---|
| `bg`, `radius` | background and round corners | Container, ClipRRect / background, clip / background, clipShape | done |
| `border`, `shadow`, `gradient` | outlines, elevation, gradients | BoxDecoration / border, shadow / border, shadow, LinearGradient | done: `border`, `shadow` and two-colour linear `gradient` on columns and rows |
| `Opacity`, `Transform` | see-through, moved, scaled, rotated | Opacity, Transform / alpha, graphicsLayer / opacity, scaleEffect | done: `Opacity`, and `Transform` (move, scale, rotate; taps follow it) |
| `Icon` | an icon from our own set, drawn by Suraes (336 icons, three styles; docs/icons.md) | Icon / Icon / Image(systemName:) | done |
| `PlainDivider` | a thin line | Divider / HorizontalDivider / Divider | done |
| `Card` | a raised, rounded panel | Card / Card / GroupBox | done (bordered, or raised with `shadow`) |
| `PlainAvatar` | a round picture or initials | CircleAvatar / (Image+clip) / (Image+clip) | done |
| `CountBadge` | a count or dot on an icon | Badge / Badge / badge() | done |
| theme | colors, text styles, light and dark | ThemeData / MaterialTheme / environment | done: colour roles, light and dark, accent, system text size, text styles |
| `canvas` | free drawing with lines, shapes and text | CustomPaint / Canvas / Canvas | done: `Drawing` with a `Pen` (lines, polylines, rectangles, circles, filled polygons, arcs, wedges, text) |

### Buttons and actions

| Suraes | What it is | Flutter / Compose / SwiftUI | Wave |
|---|---|---|---|
| `PlainButton` | text button, filled with `bg` | TextButton, FilledButton / Button / Button | done |
| button styles | filled, tonal, outlined, text; disabled; with an icon | FilledButton.tonal, OutlinedButton / FilledTonalButton, OutlinedButton / buttonStyle | done |
| `PlainIconButton` | a tappable icon | IconButton / IconButton / Button(Image) | done |
| `Fab` | floating action button, round or with a label | FloatingActionButton / FloatingActionButton / (overlay button) | done |
| `menu` | a popup list of actions from a button | PopupMenuButton, MenuAnchor / DropdownMenu / Menu | done: `MenuButton`, and the menu under `PlainDropdown` |
| context menu | the same on a long press | (long press + menu) / (combinedClickable) / contextMenu | done: `ContextMenu` (at the finger) |
| swipe actions | actions behind a row, swipe to dismiss | Dismissible / SwipeToDismissBox / swipeActions | done: `Swipeable` dismisses, `SwipeActions` opens on buttons |
| `Link` | text that opens a URL | (Text + url_launcher) / LinkAnnotation / Link | done: `Link`, `openUrl` (iOS, Android, macOS; not yet run on a device) |
| share button | opens the system share sheet | (share_plus) / (Intent) / ShareLink | done: `ShareButton`, `share` (not yet run on a phone) |

### Input

| Suraes | What it is | Flutter / Compose / SwiftUI | Wave |
|---|---|---|---|
| `Field` (one line, many lines, password, keyboards) | text input | TextField / TextField / TextField, SecureField, TextEditor | done |
| `CodeEditor` | source code: colours, line numbers, several carets, undo | (library) / (library) / (library) | done, without word wrap, a scroll bar and folding; used by [examples/ide](../examples/ide), driven by script in its macOS window; not yet tried on a phone |
| `Viewport` | a picture something else draws, which hears presses, the pointer, the wheel and keys | AndroidView / Texture / UIViewRepresentable | done; `app preview` draws for it (macOS); used by [examples/ide](../examples/ide) |
| `PlainCheckbox` | tick box | Checkbox / Checkbox / Toggle(.checkbox) | done |
| `Toggle` | switch | Switch / Switch / Toggle | done |
| `PlainRadio` | one of several | Radio / RadioButton / Picker(.radioGroup) | done: `PlainRadio`, `PlainRadioGroup` |
| `PlainSegmented` | one of a few, side by side | SegmentedButton / SegmentedButton / Picker(.segmented) | done |
| `Slider`, range slider | a value on a track | Slider, RangeSlider / Slider, RangeSlider / Slider | done: `Slider`, `RangeSlider` |
| `Stepper` | minus and plus around a number | (custom) / (custom) / Stepper | done |
| `select` | pick one from a list that drops down | DropdownButton, DropdownMenu / ExposedDropdownMenuBox / Picker(.menu) | done: `PlainDropdown` (`select` is a word of the language) |
| `datePicker`, `timePicker` | calendar and clock | showDatePicker, showTimePicker / DatePicker, TimePicker / DatePicker | done: `DateField` (a calendar, weeks from Monday), `TimeField` (hour and minute) |
| `SearchBar` | a search field with suggestions | SearchBar, SearchAnchor / SearchBar / searchable | done |
| `Autocomplete` | a field that suggests as you type | Autocomplete / (ExposedDropdownMenu) / searchSuggestions | done (the list shows under the field, not floating) |
| `chips` | filter, choice and input chips | FilterChip, ChoiceChip, InputChip / FilterChip, InputChip / (custom) | done: `PlainChip` (pick, tick, remove); put them in a `Wrap` |
| `Form`, `RowGroup` | grouped rows of settings with labels | (ListTile groups) / (custom) / Form, Section | done |
| validation | an error under a field, a form that checks itself | Form, TextFormField / supportingText, isError / (custom) | done: `PlainFormField` shows an error (red edge, text) or help under a field; the checks are the app's |
| `ColorPicker` | pick a color | (package) / (custom) / ColorPicker | done: swatches, and `ColorMixer` for any colour |
| `Rating` | stars to give a score | (package) / (custom) / (custom) | done: `Rating` (tap or slide), `Stars` shows halves |
| `PinField` | a one-time code or PIN in boxes | (package) / (custom) / (custom) | done (digits only by default, dots with `secure`, `onComplete`) |
| `TagsField` | tags typed into one box | (InputChip in a field) / (custom) / (TextField tokens, macOS) | done (comma or return adds, the cross removes) |
| `SignaturePad` | sign with a finger | (package) / (custom) / (PencilKit) | done (strokes as points; draw them back or send them) |

### Showing state

| W5 | What it is | Flutter / Compose / SwiftUI | Wave |
|---|---|---|---|
| `Calendar` | a month to look at, days marked | TableCalendar (package) / (custom) / (custom) | done (`onMonth` adds the arrows; `marked` days get a dot) |
| `Timeline` | steps of a history or a delivery | (package) / (custom) / (custom) | done (done, current, to come) |
| `TreeView` | folders that open | TreeView (package) / (custom) / OutlineGroup | done (`expanded` ids, `toggled` helper) |
| `PlainPagination`, `Breadcrumbs` | pages of results, where you are | (custom) / (custom) / (custom) | done |
| `AvatarGroup` | faces overlapping, "+3" | (custom) / (custom) / (custom) | done |
| `ChatView` | message bubbles kept at the bottom, by day | (package) / (custom) / (custom) | done (with `ChatComposer`; opens at the newest and stays there) |
| `Kanban` | cards dragged between columns | (package) / (custom) / (custom) | done (`kanbanMoved` applies a move; the board scrolls from headers and backgrounds) |
| `PlainCountdown` | time left, ticking | (custom) / (custom) / Text(timerInterval:) | done (`onDone` once at zero) |

| Suraes | What it is | Flutter / Compose / SwiftUI | Wave |
|---|---|---|---|
| `Spinner` | indeterminate progress | CircularProgressIndicator / CircularProgressIndicator / ProgressView | done |
| `Progress` (bar and ring) | determinate progress | LinearProgressIndicator / LinearProgressIndicator / ProgressView(value:) | done |
| `toast` | a short message | SnackBar / Snackbar / (custom) | done |
| snackbar with an action | a message with "Undo" | SnackBarAction / Snackbar(action) / (custom) | done: `Snackbar` |
| `Skeleton` | grey placeholders while loading | (shimmer package) / (placeholder) / redacted | done: `Skeleton`, `SkeletonItem` (with a shimmer) |
| `PlainTooltip` | a hint on hover or long press | Tooltip / TooltipBox / help | done: on a long press |
| `Gauge` | a value on a dial | (package) / (custom) / Gauge | done |
| empty and error states | an icon, a sentence and a retry button | (custom) / (custom) / ContentUnavailableView | done: `PlainEmptyState`, `ErrorState` |

### Navigation

| Suraes | What it is | Flutter / Compose / SwiftUI | Wave |
|---|---|---|---|
| `navigatorFrom`, `AppBar` | a stack of screens, slide, edge swipe, back | Navigator / NavHost / NavigationStack | done |
| `tabScreens`, `TabBar` | bottom navigation, top tabs | NavigationBar, TabBar / NavigationBar, TabRow / TabView | done |
| `Dialog`, `Sheet` | over the screen | AlertDialog, showModalBottomSheet / AlertDialog, ModalBottomSheet / alert, sheet | done |
| tabs with a stack each | each tab its own navigator | (nested Navigator) / (nested NavHost) / TabView + NavigationStack | done: `tabNavigator` |
| large and collapsing app bar, actions, search in it | the title shrinks as you scroll | SliverAppBar / LargeTopAppBar / navigationTitle(.large) | done: `LargeTitleScreen` (the large title scrolls under the bar, whose small title fades in) |
| `Drawer` | a side menu | Drawer / ModalNavigationDrawer / (custom) | done (opened by the app, or by a swipe from the left edge with `DrawerSwipe`) |
| `NavigationRail` | side tabs on tablets and desktops | NavigationRail / NavigationRail / sidebar | done |
| full-screen sheet, popover | a cover over the whole screen; a bubble on wide screens | fullscreenDialog / (Dialog) / fullScreenCover, popover | done: `FullScreenSheet`, `PlainPopover` |
| confirmation dialog (action sheet) | a list of choices from the bottom | CupertinoActionSheet / (sheet) / confirmationDialog | done: `ActionSheet` |
| `Expandable` | a header that opens to show more | ExpansionTile / (AnimatedVisibility) / DisclosureGroup | done (opens with a slide; closes at once) |
| `Wizard` | numbered steps | Stepper / (custom) / (custom) | done |
| deep links, state restoration | open a screen from a link; come back after the app was killed | go_router, RestorationMixin / deepLinks, rememberSaveable / onOpenURL, SceneStorage | done: a link's first part names a `route` (`nav.openLink`, `nav.onLink`); `[app.links]` schemes and hosts (App Links, universal links); the named screens kept by the system and opened again (`stateText`, `restoreState`); not yet run on a phone |

### Lists and content

| Suraes | What it is | Flutter / Compose / SwiftUI | Wave |
|---|---|---|---|
| pull to refresh | `onRefresh` on `Scroll` and `ListView` | RefreshIndicator / PullToRefreshBox / refreshable | done |
| `ListItem` | a row with an icon, a title, a subtitle and an end part | ListTile / ListItem / Label, LabeledContent | done |
| reorderable list | drag rows to reorder | ReorderableListView / (library) / onMove | done: `ReorderableList` (by a handle; scrolls at the edges; a screen reader moves rows with the handles) |
| infinite list | load more at the end | (ScrollController) / (LazyListState) / onAppear | done: `ListView(onEnd:)` |
| `RichText`, selectable text | styled spans, links, select and copy | RichText, SelectableText / AnnotatedString, SelectionContainer / Text + AttributedString, textSelection | done: `RichText` (bold, sizes, colours, highlight, underline, strikethrough, links; italic made from the upright font; links not yet reachable one by one with a screen reader), `SelectableText` (words selected by finger or mouse; one text at a time), clipboard on all three systems |
| `MarkdownView` | Markdown shown as text (the markdown package) | (flutter_markdown) / (library) / Text(markdown) | done (pictures as their description) |
| `Table` | rows and columns with headers, sortable | DataTable, Table / (custom) / Table | done (sorts numbers as numbers; built whole, not lazily) |
| `charts` | line, bar, pie | (fl_chart) / (Vico) / Charts | done: `PlainLineChart`, `PlainBarChart` (a finger reads them with `onPick`), `PieChart` |
| `Zoomable` | pinch to zoom and pan (photos, maps) | InteractiveViewer / (transformable) / MagnifyGesture | done (pinch, pan when zoomed, double tap; on devices once tested) |
| `Carousel` | cards that snap as they scroll | CarouselView / HorizontalMultiBrowseCarousel / (ScrollView + paging) | done (lazy; snaps after a touch or a trackpad scroll) |

### Motion and gestures

| Suraes | What it is | Flutter / Compose / SwiftUI | Wave |
|---|---|---|---|
| animated values | a size, color or position that eases to its new value (`animated`, `mixColor`) | AnimatedContainer, TweenAnimationBuilder / animate*AsState / withAnimation | done |
| enter and leave | fade and slide in and out | AnimatedSwitcher, AnimatedOpacity / AnimatedVisibility / transition | done: dialogs and sheets in and out; any view in and out (`Appear(from:, to:)`) |
| shared element | a picture that flies from a list to its detail | Hero / SharedTransitionLayout / matchedGeometryEffect | done: `SharedElement` (with the navigator's push and pop) |
| long press, double tap | more gestures (`Pressable`) | GestureDetector / combinedClickable / onLongPressGesture | done |
| drag | move things with a finger (`Draggable`) | Draggable, GestureDetector / draggable / DragGesture | done |
| pinch, rotate | two fingers | ScaleGestureDetector / transformable / MagnifyGesture, RotateGesture | done: `Pinchable` (two fingers on Android and iOS, the trackpad on macOS; not yet run on a device) |
| haptics | a tap felt | HapticFeedback / HapticFeedback / sensoryFeedback | done: `haptic` (not yet run on a phone) |

## What was still missing (22 December 2026)

The catalog above counts widgets, and it is complete. This second look went through what the
others document today (Flutter's widget catalog and its 3.41 to 3.50 releases, Compose
Multiplatform 1.13, React Native's components and the Expo SDK 58 module list) and searched
this package's source for each. What was missing is mostly not widgets, but what the widgets can be told to
do, and services of the phone.

### W6: the basics (done)

| Suraes | What it is | Flutter / Compose / React Native |
|---|---|---|
| `Text(align:, maxLines:, lineHeight:)` | lines at the start, middle or end; cut with an ellipsis; spaced | textAlign, maxLines + overflow, height / textAlign, maxLines, lineHeight / textAlign, numberOfLines, lineHeight |
| `Text(italic:, underline:, strike:)`, `span(italic:)` | leaning letters (made from the upright font), lines; `MarkdownView` shows emphasis | TextStyle / SpanStyle / fontStyle, textDecorationLine |
| `Field(autofocus:, ref:, onFocus:)`, `fieldRef` | the focus given, moved and heard of; Tab and a "next" return key go on by themselves | FocusNode / FocusRequester / ref.focus(), onFocus, onBlur |
| `Field(maxLength:, filter:, enabled:)` | a limit, a shape for what is typed, turned off | maxLength, inputFormatters, enabled / InputTransformation, enabled / maxLength, editable |
| `scrollRef`, `onScroll` | scroll to a place, a row or the end; hear where it is | ScrollController / LazyListState / scrollTo, onScroll |
| `Adaptive` | a view built for the width it gets | LayoutBuilder / BoxWithConstraints / useWindowDimensions, onLayout |
| `InterceptBack` | ask before a screen is left | PopScope / BackHandler / BackHandler |
| `after`, `every` | timers on the UI thread | Timer / LaunchedEffect + delay / setTimeout, setInterval |

### W7: views and gestures (started)

Done: `Sheet` is dragged down to close, and with `stops` rests at heights in between; text is
selected by finger (a long press or a double tap, two grips, a menu to cut, copy, paste and
select all) in fields and in `SelectableText`, and with the mouse on a Mac; views are dragged
onto others (`DragSource`, `DropTarget`); the app has its own fonts (`useFont`, `.ttf` and `.otf`,
weights 100 to 900, italics) and letter spacing; gradients of many colours, at an angle and
round, clipping to a shape, blurred views and frosted glass (`linearGradient`, `radialGradient`,
`Clip`, `Blurred`, `Frosted`), a wheel picker and a range of days (`WheelPicker`,
`DateRangeField`, with earliest and latest days), and rows that slide when a list changes
(`AnimateChanges`), less motion when the system asks for it (`reduceMotion`), the mouse pointer
on a Mac (hover, cursors, `Hoverable`, tooltips on rest), words said aloud (`announce`),
shortcuts and the keyboard through every control; headless only. Still to do:

| What it is | Flutter / Compose / React Native |
|---|---|
| the pointer on an iPad and on Android (hover, pointer icons) | MouseRegion / pointerHoverIcon / Pressable hover |

### W8: services of the phone

Each is a function that calls the system from Suraes. What Android offers only to Java
subclasses stays out until there is a way without Java, as for the ones in phase 2.

Done (headless, and read on a Mac): the app going to the background and back (WP-13), the
device and the app's version, the battery, online or not and over what, keeping the screen on,
the status bar's style, asking for a review (`services.sur`), picking and saving a file on iOS
and macOS (`files.sur`), autofill for passwords and codes (`Field(autofill:)`), text read
aloud, a sound played and sound recorded (`sound.sur`), the accelerometer, and locking the
orientation. Still to do, when an app needs them: contacts, calendar, printing.

| What it is | Flutter / React Native |
|---|---|
| the app going to the background and back | AppLifecycleListener / AppState |
| online or not, and over what | connectivity_plus / expo-network |
| the device, the app's version, the battery | device_info_plus, package_info_plus / expo-device, expo-application, expo-battery |
| keep the screen on; lock the orientation; the status bar's style | wakelock_plus, SystemChrome / expo-keep-awake, expo-screen-orientation, expo-status-bar |
| pick a file, save a file | file_picker / expo-document-picker |
| play and record sound; text read aloud | just_audio, flutter_tts / expo-audio, expo-speech |
| motion sensors | sensors_plus / expo-sensors |
| contacts, calendar, printing, asking for a review | (plugins) / expo-contacts, expo-calendar, expo-print, expo-store-review |

### W9: every language

| What it is | Flutter / Compose / React Native |
|---|---|
| the system's language and region; texts by language, with plurals | flutter_localizations, intl / stringResource, pluralStringResource / expo-localization |
| numbers, money and dates as the region writes them; the week's first day in `DateField` | intl / (platform) / Intl |
| rows from the right for right-to-left apps, the caret in right-to-left fields; Indic scripts | Directionality / LayoutDirection / I18nManager |

Done (headless, and read on a Mac): the system's language and region, which rebuild the views
when they change (`lang.sur`), and texts by language with plurals (`texts.sur`), checked by
`suraes app`; numbers, money, dates and times as the region writes them, and the calendars
starting on the region's first day (`formats.sur`, tables for eleven languages); the views
mirrored for languages written from the right (one flag in `layout.sur`); the caret in
one-line right-to-left fields by the bidi order; helpdesk-mobile in English, Indonesian and
Arabic; sideways rows and menus from the right; the caret in multi-line fields. Still to do:
the checks by eye (the gallery mirrored, a native reader on the Arabic screens).

### W10: Indic scripts and mixed directions in rich text

| What it is | Flutter / Compose / React Native |
|---|---|
| Devanagari shaped as HarfBuzz shapes it; then the other Indic scripts | HarfBuzz in each |
| bidi across the spans of `RichText` | (the platform's text engine) |

Done (headless): Devanagari (`indic.sur`), the same glyphs and positions as `hb-shape` for 120
texts in Noto Sans Devanagari and in Kohinoor, and Devanagari in the system's fonts; bidi
across the spans of `RichText` (each line's words in the bidi order, right-to-left
paragraphs on the right). Next: Bengali, Gurmukhi, Gujarati, Tamil and the others on the
same shaper.

Still out of scope: a web view, maps, video, and home screen widgets (written in Swift and
Kotlin by the others too).

### Out of scope

Platform views are against how Suraes draws. These stay out: a web view, a map view, a video
player, and an embedded Apple or Google widget. Maps, video and web content would come
later as suraes-drawn widgets, if at all.

### What "done" means for a widget

Every widget, before it is ticked:

- drawn by Suraes, in light and dark mode, at the system's text size;
- read by VoiceOver, TalkBack and macOS with its role, state and actions;
- works with touch, mouse and keyboard (focus, Tab, Enter, Escape) where that makes sense;
- repaints only itself when it changes (the damage tests);
- has tests (layout, taps, pixels) and a short example in its documentation;
- tried on macOS, the iOS simulator and the Android emulator; on real phones from phase 1 on.

As of 22 December 2026 the widget waves W1 to W5 were tried on the simulator and the emulator,
but W6 and W7 were checked by headless tests only (not by hand, not on a simulator or emulator), and nothing here has
been tried on a real phone ([the four levels of evidence](../docs/multiplatform/PRD.md)).

## The plan

### Phase 1: a real app can ship

The things whose absence a user notices in the first minute, and the hot reload promise.

1. Keep the app's state across hot reloads (done): the screens opened by name come back, and
   their signals and the app's keep their values while their types stay the same.
2. Safe areas, the keyboard pushing content up, edge-to-edge on Android 15 and 16 (done: the
   insets come from the window, the focused field scrolls into view, target SDK 36).
3. Animations: animated values, enter and leave transitions (dialogs, sheets, the switch) (done;
   enter and leave for any view are done in W1 (`Appear`)).
4. Gestures: long press, swipe to dismiss, horizontal drag and scrolling (done; a lazy sideways
   list and buttons behind a swiped row are done in W1).
5. Theming: light and dark mode, the system's text size (done: colour roles and light/dark
   pairs, `ui.theme`, `ui.accentColor`, live changes on all three platforms; text styles done in
   W1).
6. Network images with a cache (done: `imageUrl`, a disk cache in the app's cache folder;
   https on a real iPhone waits on how `std.tls` finds roots on iOS).
7. Secure storage (Keychain, Keystore) for tokens; helpdesk-mobile moves its token there (done:
   `secureStorage`; checked on the iOS simulator and the Android emulator; the macOS Keychain
   path is built but was not run here, to keep tests out of the user's login keychain).
8. Widgets W1: the layout, look, buttons and lists that every screen is built from (icons
   first: tabs, buttons and list rows all need them; `Icon`, `PlainIconButton`, `Card`, `PlainDivider`, `PlainAvatar`, `CountBadge`, `Progress`, button styles, `ListItem`, `Stack`, `Positioned`, `Fab`, `Wrap`, `Grid`, borders, shadows, gradients, text styles, `Opacity`, `Transform`, `SwipeActions`, `Hlist`, `LazyGrid`, `Appear`, `Align`, `Center`, `Sized`, `Aspect`, `List(onEnd:)`, `tabNavigator`, `drawUnderBars`, `SafeArea` and rotation are done: W1 is complete).
9. Run on a real iPhone and a real Android phone; release builds for both stores.

### Phase 2: the platform, without plugins, and forms

Each platform API is a Suraes function calling the OS, tested on both phones.

1. Open a URL, share sheet, clipboard on the phones, haptics. (Written: `openUrl`, `share`,
   `copyText`/`pastedText`, `haptic`; to be run on the phones.)
2. Permissions at run time. (Written: `permission`, `askPermission`, `openAppSettings`,
   `[app.permissions]`; to be run on the phones.)
3. Local notifications, then push (APNs, FCM). (Written: `notify`, `cancelNotification`, a tap
   opens the notification's link, `registerForPush` gives the APNs token, `onNotification` hears
   what comes and what is tapped; push checked on the iOS simulator; to be run on the phones. Not possible without Java code, so not done: a delayed notification on Android
   and FCM push.)
4. Photo picker and camera. (Written: `pickPhoto` and `takePhoto`; on Android the library is a
   grid of the runtime's own over MediaStore; to be run on the phones.)
5. Deep links (universal links, app links), state restoration. (Written: `openLink`,
   `onLink`, `[app.links]`, `stateText`/`restoreState`; to be run on the phones.)
6. Biometrics, location. (Written: `authenticate`, `canAuthenticate`, `locate`; to be run on
   the phones. On Android the owner check is the screen-lock confirmation read back through a
   Keystore key, and the location is the newest fix the system has.)
7. Widgets W2: every input a form needs, menus, and the ways to show state. (Done: W2 is complete.)

### Phase 3: show that Suraes is ahead

1. A benchmark repository: the same app in Suraes, Flutter, Compose Multiplatform and React
   Native, measured on the same phones: download size per device, cold start, memory, frame
   times while scrolling, hot reload time. Published with the method, the numbers as they are.
2. An MCP server for the running app: run, tap, type, screenshot, read the accessibility tree,
   hot reload. (Done: `app mcp` runs the app with no window as an MCP server on stdio; tools
   screen, tap, type, scroll, back, screenshot, wait, resize, reload.)
3. One typed API from a Suraes server to a Suraes app: helpdesk and helpdesk-mobile sharing
   their types. (Done: examples/helpdesk-api holds the types and a typed client with a
   swappable transport; the server's tests run the app's client against the server.)
4. Widgets W3: navigation for tablets and desktops, pages, carousels, shared elements.
   (Done: W3 is complete.)

### Phase 4: breadth

1. Widgets W4: rich and selectable text, Markdown, tables, charts, free drawing. (Done: W4 is
   complete.)
2. Right-to-left and complex scripts (Arabic, Indic). (Arabic and Hebrew done: bidi, GSUB,
   GPOS marks, as HarfBuzz shapes them; the mirrored layout and the caret (W9); Devanagari
   (W10). Next: the other Indic scripts.)
3. Windows and Linux windows; then the web.
4. Pictures and emoji: colour emoji from the system's font, GIF and WebP (animated too),
   SVG, photos turned upright by their EXIF orientation. (Done: WebP gives libwebp's pixels
   exactly, GIF frames match libwebp's animation decoder; SVG has no text, clip paths, masks,
   patterns or filters yet; Apple's newer emoji families wait on `morx`.)
5. Widgets W5, past what the others ship by themselves: rating and stars, code boxes, tags,
   a signature pad, calendar, timeline, tree, pagination, breadcrumbs, avatar group, chat,
   kanban, countdown. (Done: W5 is complete.)

6. What the second look found missing (see above): W6, the basics (done), then W7 views and
   gestures, W8 services of the phone, W9 every language.

## Counts

Rows of the catalog (a row may hold several related widgets):

| Done | W1 | W2 | W3 | W4 | W5 | With the platform APIs (phase 2) |
|---|---|---|---|---|---|---|
| 96 | 0 | 0 | 0 | 0 | 0 | 0 |

The rows of W6 to W9 are apart from these: W6 is done (8 of 8), W7 is started (4 of 9), W8 and W9 are started.

## Sources

- [Flutter widget catalog](https://docs.flutter.dev/ui/widgets), [What's new in Flutter 3.50](https://flutter.dev/blog/whats-new-in-flutter-3-50) (and 3.41, 3.44, 3.47)
- [What's new in Compose Multiplatform 1.11](https://kotlinlang.org/docs/multiplatform/whats-new-compose-111.html)
- [React Native's components and APIs](https://reactnative.dev/docs/components-and-apis), [React Native 0.86](https://reactnative.dev/blog/2026/06/11/react-native-0.86)
- [Expo SDK reference, version 58](https://docs.expo.dev/versions/v58.0.0/)
- [Flutter & Dart's 2026 roadmap](https://flutter.dev/blog/flutter-darts-2026-roadmap) (February 2026)
- [What's new in Compose Multiplatform, droidcon USA 2026](https://speakerdeck.com/zsmb/whats-new-in-compose-multiplatform-droidcon-usa-2026)
- [Compose Hot Reload 1.0](https://lauraesteves.com/programming/compose-hot-reload-1-0/)
- [Is Kotlin Multiplatform production-ready? Every status, dated](https://abd3lraouf.dev/writing/is-kotlin-multiplatform-production-ready/)
- [Android and iOS native vs. Flutter vs. Compose Multiplatform](https://www.jacobras.nl/2023/09/android-ios-native-flutter-compose-kmp/) (app sizes, 2023)
- [React Native in 2026: what's actually changed](https://apptitude.io/blog/react-native-2026-whats-actually-changed/)
- [React Native + Expo 2026](https://farooxium.dev/blog/react-native-expo-2026-guide)
- [Cross-platform mobile development, The Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/cross-platform-mobile-development)
- [State-of-the-art cross-platform mobile frameworks, MDPI 2025](https://www.mdpi.com/2227-9709/12/2/45)
