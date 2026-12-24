# Names of `pkg.ui`

On 24 December 2026 `pkg.ui` got one set of names and one module. This page is the list of every
name that changed, and what to run on an app that still has the old ones.

## The rule

> What draws something is named like a type. What answers or does something is named like a function.

So every public function of `pkg.ui` that returns a `Node` is `PascalCase` (`Column`, `Row`,
`Text`, `ListView`, `Scroll`, `Image`, `Icon`, `Field`, `Button`, `Alert`...), and every other one
keeps `lowerCamelCase` (`signal`, `run`, `theme`, `haptic`, `after`, `every`, `byWidth`,
`widthClass`, `toast`, `chooseTheme`...). This is a rule of `ui`; the language guide still writes
functions in small letters. `tabs` returns a render function, not a `Node`, so it stays a function
(`tabScreens`).

One module gives everything: `import pkg.ui.{Node, Button, Column, Text, signal}`. The building
blocks are written in `src/foundation.sur`, the styled components in `src/parts`, and
`src/lib.sur` passes their names on (`public import`). `pkg.ui.components` and
`pkg.ui.kit` are gone; `pkg.ui.lib` is the same module as `pkg.ui`.

When a styled component and a plain building block share a word, the component has the short
name (`Button`) and the plain one has `Plain` before it (`PlainButton`). When the two are
different things that only share a word, the building block is named for what it is.

## The 23 building blocks that share a word with a component (18 get `Plain`)

| Old | New | Why |
|---|---|---|
| `divider` | `PlainDivider` | Same thing as the styled `Divider` (a rule, which can carry a label); the part calls this one. |
| `badge` | `CountBadge` | Different things that share a word: this puts a count or a dot over the corner of `child` (unread mail on an icon); the styled `Badge` is a small label. |
| `avatar` | `PlainAvatar` | The styled `Avatar` restyles it (shape, status dot); the part calls it. |
| `button` | `PlainButton` | The styled `Button` restyles it (tone, style, size, loading); the part calls it. |
| `checkbox` | `PlainCheckbox` | The styled `Checkbox` adds a line of explanation and a tone. |
| `radio` | `PlainRadio` | The styled `Radio` is the same control in the parts' frame. |
| `radioGroup` | `PlainRadioGroup` | The styled `RadioGroup` is the same control in the parts' frame. |
| `segmented` | `PlainSegmented` | The styled `Segmented` is the same control, drawn as a pill track. |
| `chip` | `PlainChip` | The styled `Chip` restyles it. |
| `pagination` | `PlainPagination` | The styled `Pagination` restyles it (numbers with gaps). |
| `countdown` | `PlainCountdown` | The styled `Countdown` shows boxes of days, hours, minutes and seconds; this is the plain ticking text it is built beside. |
| `dropdown` | `PlainDropdown` | The styled `Dropdown` puts it in the label, hint and error frame; the part calls it. |
| `tooltip` | `PlainTooltip` | The styled `Tooltip` is the same hint with the theme's look; the part calls it. |
| `emptyState` | `PlainEmptyState` | The styled `EmptyState` restyles it (icon in a soft disc). |
| `section` | `RowGroup` | Different things: this is a group of rows on a card with a title and a footer (a settings page); the styled `Section` is a titled part of a page. Named for what it is. |
| `formField` | `PlainFormField` | The styled `FormField` adds `required` and `optional`; the part calls this one. |
| `iconButton` | `PlainIconButton` | The styled `IconButton` has tones, styles and sizes; the part calls this one. |
| `shortcut` | `KeyShortcut` | Different things: this registers a keyboard shortcut and draws nothing; the styled `Shortcut` draws keys (`Kbd`s). Named for what it does. |
| `hero` | `SharedElement` | Different things: this tags a shared element that flies between two screens; the styled `Hero` is the first screenful of a page. Named for what it is. |
| `lineChart` | `PlainLineChart` | The styled `LineChart` colours it by the theme; the part calls this one. |
| `barChart` | `PlainBarChart` | The styled `BarChart` colours it by the theme; the part calls this one. |
| `popover` | `PlainPopover` | The styled `Popover` opens a menu beside a trigger; this one shows any bubble over the screen. |
| `tabs` | `tabScreens` | Returns a render function, not a `Node`, so it keeps a lowerCamel name; the styled `Tabs` is a view. |

## Three names that were types

| Old | New | Why |
|---|---|---|
| type `Text` (the text engine) | `TextEngine` | `Text(...)` is the function a person writes most. |
| type `Image` (a decoded picture) | `ImageData` | `Image(...)` is the function a person writes most. |
| function `navigator(root)` | `navigatorFrom(root)` | The type `Navigator` stays (apps hold one). The function made a `Navigator`, not a view, so it is a function name that differs from the type by more than a capital. |

## Constants of the theme tokens

`TOUCH`, `READING`, `FORM` and `BAND` of `pkg.ui.components` are `TOUCH_SIZE`, `READING_WIDTH`,
`FORM_WIDTH` and `BAND_WIDTH`: in one module `TOUCH` and `FORM` would differ from `Touch` (a type) and
`Form` (a function) only in case.

## Every other function that returns a `Node`

| Old | New |
|---|---|
| `column` | `Column` |
| `row` | `Row` |
| `animateChanges` | `AnimateChanges` |
| `clip` | `Clip` |
| `blurred` | `Blurred` |
| `frosted` | `Frosted` |
| `wrap` | `Wrap` |
| `grid` | `Grid` |
| `stack` | `Stack` |
| `safeArea` | `SafeArea` |
| `align` | `Align` |
| `center` | `Center` |
| `sized` | `Sized` |
| `aspect` | `Aspect` |
| `fit` | `Fit` |
| `positioned` | `Positioned` |
| `fab` | `Fab` |
| `card` | `Card` |
| `progress` | `Progress` |
| `scroll` | `Scroll` |
| `list` | `ListView` |
| `lazyGrid` | `LazyGrid` |
| `hlist` | `Hlist` |
| `adaptive` | `Adaptive` |
| `forSpace` | `ForSpace` |
| `twoPane` | `TwoPane` |
| `navigationFrame` | `NavigationFrame` |
| `interceptBack` | `InterceptBack` |
| `onLifecycle` | `OnLifecycle` |
| `text` | `Text` |
| `transform` | `Transform` |
| `appear` | `Appear` |
| `opacity` | `Opacity` |
| `listItem` | `ListItem` |
| `field` | `Field` |
| `toggle` | `Toggle` |
| `stepper` | `Stepper` |
| `stars` | `Stars` |
| `rating` | `Rating` |
| `pinField` | `PinField` |
| `tagsField` | `TagsField` |
| `calendar` | `Calendar` |
| `timeline` | `Timeline` |
| `treeView` | `TreeView` |
| `breadcrumbs` | `Breadcrumbs` |
| `avatarGroup` | `AvatarGroup` |
| `chatView` | `ChatView` |
| `chatComposer` | `ChatComposer` |
| `kanban` | `Kanban` |
| `signaturePad` | `SignaturePad` |
| `slider` | `Slider` |
| `rangeSlider` | `RangeSlider` |
| `menuButton` | `MenuButton` |
| `contextMenu` | `ContextMenu` |
| `actionSheet` | `ActionSheet` |
| `snackbar` | `Snackbar` |
| `link` | `Link` |
| `dateField` | `DateField` |
| `dateRangeField` | `DateRangeField` |
| `timeField` | `TimeField` |
| `searchBar` | `SearchBar` |
| `autocomplete` | `Autocomplete` |
| `expandable` | `Expandable` |
| `errorState` | `ErrorState` |
| `skeleton` | `Skeleton` |
| `skeletonItem` | `SkeletonItem` |
| `form` | `Form` |
| `spinner` | `Spinner` |
| `icon` | `Icon` |
| `tabBar` | `TabBar` |
| `spacer` | `Spacer` |
| `hscroll` | `Hscroll` |
| `pressable` | `Pressable` |
| `swipeable` | `Swipeable` |
| `swipeActions` | `SwipeActions` |
| `draggable` | `Draggable` |
| `dragSource` | `DragSource` |
| `dropTarget` | `DropTarget` |
| `hoverable` | `Hoverable` |
| `pointer` | `Pointer` |
| `image` | `Image` |
| `video` | `Video` |
| `mediaGrid` | `MediaGrid` |
| `cameraPreview` | `CameraPreview` |
| `appBar` | `AppBar` |
| `pages` | `Pages` |
| `verticalPages` | `VerticalPages` |
| `pageDots` | `PageDots` |
| `carousel` | `Carousel` |
| `wheelPicker` | `WheelPicker` |
| `stickyHeader` | `StickyHeader` |
| `largeTitleScreen` | `LargeTitleScreen` |
| `reorderableList` | `ReorderableList` |
| `pinchable` | `Pinchable` |
| `zoomable` | `Zoomable` |
| `tapArea` | `TapArea` |
| `drawing` | `Drawing` |
| `pieChart` | `PieChart` |
| `gauge` | `Gauge` |
| `colorPicker` | `ColorPicker` |
| `colorMixer` | `ColorMixer` |
| `richText` | `RichText` |
| `selectableText` | `SelectableText` |
| `table` | `Table` |
| `markdownView` | `MarkdownView` |
| `shareButton` | `ShareButton` |
| `splitView` | `SplitView` |
| `navigationRail` | `NavigationRail` |
| `drawer` | `Drawer` |
| `drawerSwipe` | `DrawerSwipe` |
| `fullScreenSheet` | `FullScreenSheet` |
| `holdPicker` | `HoldPicker` |
| `wizard` | `Wizard` |
| `dialog` | `Dialog` |
| `sheet` | `Sheet` |

## Names of the components before 24 December 2026

| Old | New |
|---|---|
| `pkg.ui.components.button(...)`, `components.button(...)` (lowerCamel, through the module) | `Button(...)` |
| `pkg.ui.kit.*` | `pkg.ui.*` |
| `pkg.ui.components.*`, `pkg.ui.parts.*` | `pkg.ui.*` |
| every part in lowerCamel (`alert`, `signIn`, `pricingTable`) | PascalCase (`Alert`, `SignIn`, `PricingTable`) |
| types `SignIn`, `SignUp`, `CartLine` (the values of the forms) | `SignInForm`, `SignUpForm`, `CartItem` |
| `look=` in a part's call | `style=` |
| width classes `narrow`, `medium`, `wide`, `extraWide`, `ultraWide` | `sm`, `md`, `lg`, `xl`, `xxl` |

Two parts did not only get a capital: `space` is `Gap`, and `range` (the labelled slider) is
`RangeField`, because `Range` is a type of the language.

## The script

    python3 ui/tools/rename/pascal.py --dry-run path/to/app     shows the change as a diff
    python3 ui/tools/rename/pascal.py path/to/app               rewrites the files

It is plain Python 3. It reads every `.sur` file under the folders it is given and applies every
rename above: names imported from `pkg.ui` (`import pkg.ui.{column}`), calls through the module
(`ui.column(`), imports of `pkg.ui.components`, `pkg.ui.kit` and `pkg.ui.parts.*` (moved into
`pkg.ui`), `look=` in a part's call, the three form types, and the width class words in
`byWidth(` and in comparisons with `widthClass(`. Run on a file that is already renamed it
changes nothing. `ui/tools/rename/check.sh` runs it on a fixture. `--md` also renames in `.md` files: in code and in names written in backticks.
Strings and comments are not read as code (the names in comments are renamed only where they are
unambiguous, and the ones that are plain English words, such as `text` or `list`, are listed for you
to look at).

Then build the app: the compiler finds the rest.

### What it cannot do

- An import of `pkg.ui.components.base`, `.glyph` or `.color` (helpers of the parts, not names of `pkg.ui`): it is reported and left; so is anything that was read from them.
- A name used as a value, not called: `items.map(text)`. Write `Text` yourself.
- A name that the file imports through a wildcard from two modules that both had it, or that it
  defines itself (`fun row(`): the file's own function is left alone.
- `Text` and `Image` the old types, when the file imports `pkg.ui.*`: they are renamed where they are
  written as types (after `:`, `->`, `[`, `<` or `,`), not elsewhere.
- `SignIn`, `SignUp` and `CartLine` are told apart (the old type or the new part) by what else the file
  imports: with the old lowerCamel part of the same name it is the type; an app written after
  23 December that uses `SignIn(...)` as the part is left as it is.
- A width class stored in a variable that is not set straight from `widthClass(` (a parameter, a field).
- Code inside a string (a generated file, a template), and names in prose in a `.md` file that are
  plain words.
- A `look=` that is passed through a variable, or in a call whose arguments the script cannot read to
  the closing parenthesis (a very odd formatting).

## What stays, and what was changed twice

- A type and the function that makes one differ only in case in a few places (`Camera`/`camera()`,
  `Signal`/`signal`, `Locale`/`locale()`...): they are older than the rule, and a new one should not join them.
- No name of `pkg.ui` is the same as a name of the language. The scrolling list is `ListView`
  and the labelled slider `RangeField`, because `List` and `Range` are types of suraes: a function
  of that name would hide the type in every file that imports it. A new name is checked against
  the built-in types (`List`, `Map`, `Set`, `Range`, `Option`, `Result`, `Error`, `Task`, `Mutex`,
  `Channel`, `Tensor`) before it is given.
