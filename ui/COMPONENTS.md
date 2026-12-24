# components: ready-made components in `ui`

**Ready-to-use, styled components for `ui`.** Buttons, inputs, alerts, tabs, menus, dialogs,
price tables, sign-in screens, carts: written in suraes, themed in light and dark, drawn by `ui`
on iOS, Android and macOS from one codebase.

Web developers get this from a CSS framework. Flutter, Kotlin Multiplatform with Compose and
React Native come with a handful of Material-styled widgets, or a clone of one web kit, and
nothing in between: no stat tile, alert, description list or settings row, no sign-in or pricing
block, no theme you can define from one colour. `ui` gives suraes the parts (layout, text,
fields, lists, charts); the components give them a design.

```suraes
import pkg.ui
import pkg.ui.{Node, signal, Column, Button, Input, chooseTheme, currentTheme}

fun app() -> () -> Node {
    let email = signal("")
    chooseTheme("harbor")
    return {
        Column([
            Input(email.get(), label="Email", hint="We never share it", keyboard="email") { s -> email.set(s) },
            Button("Create account", size=.lg, block=true) { create(email.get()) },
            Button("Not now", style=.ghost, tone=.neutral, block=true) { skip() },
        ], gap=16, padding=24, bg=currentTheme().page)
    }
}
```

Every part is a plain function that returns a `ui` Node. It keeps no state: the screen keeps
values in signals, as in [ui/STATE.md](STATE.md), and a part shows the value it is given
and calls back with the next one.

**One module, and names like types.** `import pkg.ui.{Button, Alert}` (or `pkg.ui.*` for all of
them) gives every part under its own name: `Button(...)`, `Hero(...)`, `PricingTable(...)`, in
the same module as the building blocks (`Column`, `Text`, `Image`). One rule of names covers
all of `pkg.ui`: what draws something is written like a type, as components are in SwiftUI,
Compose, Flutter and React; what answers or does something is written like a function
(`signal`, `run`, `chooseTheme`). Where a styled part and a plain building block share a word,
the part has the short name (`Button`) and the plain one `PlainButton`; ui/docs/names.md lists
every name that changed. The values parts take come through the same module (`Plan`, `Product`,
`SignInForm`), with the theme (`chooseTheme`, `currentTheme`, `themeFromAccent`, `themeNames`)
and the tokens (`spacePoints`, `TOUCH_SIZE`, `READING_WIDTH`). The parts are written in the
modules of `src/parts` (`actions`, `display`, `feedback`, `forms`, `navigation`, `overlays`,
`layout`, `marketing`, `accounts`, `commerce`, `apps`), which the catalogue below names, and the
building blocks in `src/foundation.sur`; `src/lib.sur` passes their names on (`public import`).
The modules can be imported on their own too (`pkg.ui.parts.forms`).

**Status: 0.1, early.** Drawn and tested headlessly (layout, contrast, taps, right-to-left, text
at twice the size). Not yet looked at on a phone or in a window by a person.

## One model

Three words, the same in every part that has them. They are values of the enums `Tone`,
`Style` and `Size` (`src/words.sur`), not text, so a wrong word does not compile; icons are
values of `IconName` in the same way (`icon=.trash`):

| Word | Values |
|---|---|
| `tone` | neutral, accent, success, warning, danger, info |
| `style` | solid, soft, outline, ghost, link |
| `size` | xs, sm, md, lg, xl |

`Button("Delete", tone=.danger, style=.soft, size=.sm, icon=.trash)`. A tone and a
style are independent, so there is no list of "danger-soft"-like names to learn. Space, type,
radius and elevation are words too (`tokens.space("cosy")`, `tokens.type("heading")`); see
[docs/components/design.md](docs/components/design.md).

## Themes

Six ready themes, each in light and dark: **dawn**, **harbor**, **grove**, **plum**,
**graphite**, **saffron**. `theme.choose("plum")` switches every part built afterwards (and
gives `ui` its accent); light or dark stays `ui.theme("light" | "dark" | "system")`.

Your own, from one colour or from the seeds:

```suraes
theme.use(theme.fromAccent("brand", "#0e7c86", greyHue=210.0, radius=8))
theme.use(theme.make(theme.Seed(name="ink", accentHue=265.0, accentChroma=0.16, greyHue=260.0, greyTint=0.004, radius=4, brightAccent=false)))
```

Colours are worked out in OKLCH and every pair that carries text is moved until it meets WCAG AA
(4.5:1 text, 3:1 control edges), so a theme of your own cannot make unreadable text.

![dawn, light](docs/components/forms-dawn-light.png) ![dawn, dark](docs/components/forms-dawn-dark.png)

## Catalogue

About 145 parts, by the module they are written in (all come through `pkg.ui`). One line each; every one is in the gallery
(`examples/components-gallery.sur`) and in `pkg.ui.parts.showcase`.

**`actions`** — `Button` (tone, style, size, icon, loading, block, shape), `IconButton`,
`ButtonGroup`, `SplitButton`, `ToggleButton`, `FloatingAction`, `Chip`.

**`display`** — `Heading`, `Paragraph`, `Overline`, `Caption`; `Badge`, `Dot`, `Counter`, `Tag`,
`Kbd`, `Shortcut`; `Avatar` (status, shape), `AvatarStack`; `ProgressBar`, `ProgressRing`,
`ProgressSteps`; `Stat`, `Countdown`; `Panel`, `Divider` (with a label), `ListGroup`, `Item`,
`MediaObject`, `Facts`; `CodeBlock`, `inlineCode`, `Quote`, `Diff`; `SkeletonText`, `SkeletonRow`,
`SkeletonCard`, `EmptyState`, `Indicator`, `Swap`.

**`feedback`** — `Alert` (soft, outline, solid), `Banner`, `Callout`, `InlineMessage`,
`Notification`, `Snack`, `Loader`, `Typing`.

**`forms`** — `FormField`, `Input` (hint, error, prefix, suffix, sizes), `Textarea` (counter),
`SearchField`, `PasswordField` (strength meter), `Dropdown`, `Combobox`, `Checkbox`, `Radio`,
`RadioGroup`, `SwitchRow`, `ChoiceCard`, `Segmented`, `RangeField`, `Quantity`, `OtpField`, `Swatches`,
`DropZone`, `FormSection`, `FormActions`, `ValidationSummary`.

**`navigation`** — `Tabs` (underline, pill, boxed), `Breadcrumb`, `Pagination`, `Steps`,
`Navbar`, `BottomNav`, `Sidebar`, `Toolbar`, `PageHeader`, `SectionHeader`, `Menu`, `Collapse`,
`Accordion`.

**`overlays`** — `Modal`, `Confirm`, `BottomSheet`, `SideDrawer`, `Tooltip`, `Popover`.

**`layout`** — `Vstack`, `Hstack`, `Cluster`, `GridOf`, `Start`, `End`, `Centered`, `Container`,
`Responsive`, `SidebarLayout`, `MasterDetail`, `Page`, `Section`, `Equal`, `Gap`.

**Blocks** — `marketing`: `Hero`, `FeatureGrid`, `PricingCard`, `PricingTable`, `StatsRow`,
`Testimonial`, `Faq`, `Cta`, `TeamGrid`, `LogoStrip`. `accounts`: `SignIn`, `SignUp`,
`ForgotPassword`, `VerifyCode`, `SettingRow`, `SettingsGroup`, `ProfileHeader`,
`NotificationItem`, `ChatRow`, `Comment`, `CommentThread`, `ActivityFeed`. `commerce`:
`ProductCard`, `ProductGrid`, `CartLine`, `OrderSummary`, `CartSummary`, `OrderStatus`,
`Invoice`. `apps`: `DashboardCard`, `LineChart`, `BarChart`, `Agenda`, `FileList`,
`CommandPalette`, `OnboardingPage`, `Onboarding`, `ErrorPage` (404, offline, 403, failed),
`ConsentBar`, `MediaCard`, `ArticleCard`, `Board`.

![buttons, plum, dark](docs/components/buttons-plum-dark.png) ![display, plum, dark](docs/components/display-plum-dark.png)

![marketing, graphite](docs/components/marketing-graphite.png) ![shopping, saffron](docs/components/shopping-saffron.png)

## Every size of screen

The parts take the width they are given, so one screen serves a phone, a phone that unfolds,
a tablet, a desktop window and a browser:

- Grids (`marketing.FeatureGrid`, `PricingTable`, `TeamGrid`, `layout.GridOf`, `layout.FitGrid`)
  have as many columns as fit and never more than they have cells; with a `maxWidth` the cells
  stop growing and the grid stays in the middle.
- A form a person fills in alone (`accounts.SignIn`, `SignUp`, `ForgotPassword`, `VerifyCode`)
  stays `tokens.FORM` (420) points wide; text meant to be read (`Testimonial`, `Faq`, `Hero`)
  stays a reading width; bands and boxes of rows (`StatsRow`, `SettingsGroup`) stop at
  `tokens.BAND` (880). All are centred in what is left.
- `commerce.CartSummary` puts the summary and the button beside the lines from 720 points.
- `layout.Page`, `Container`, `Responsive`, `SidebarLayout` and `MasterDetail` are for whole
  screens; `ui.widthClass` ("sm" to "xxl"), `ui.byWidth`, `ui.ForSpace`, `ui.TwoPane` and `ui.NavigationFrame`
  (see the README of `ui`) for the rest, folds included.

The tests draw every section of the showcase at 390, 600, 840, 960 and 1280 points and fail
when anything is wider than the screen.

## Rules every part keeps

Everything pressed is at least 44 points tall (a smaller control has a bigger hit area); icon
only controls have a spoken label; errors are written with an icon and read out, never only
coloured; nothing is fixed to a height that text at 2.0x would overflow; rows follow the
reading direction (`ui` mirrors them).

## Known limits

- The dropdown and the slider of `ui` draw their own fill; the components frames them (label, hint,
  error) but in dark the dropdown's fill is `ui`'s surface, not the theme's. Fields are filled
  with the theme's surface (`Field` honours a `bg`).
- Parts that are as wide as their content hug in a row and stretch in a column; put them in
  `layout.Start`, `layout.End` or `layout.Centered` to keep their own width.
- Icons are `ui`'s own set ([docs/icons.md](docs/icons.md)); the components asks for them by a meaning
  of its own and `src/parts/glyph.sur` is the one table that names the icon for each.

## Prior art

See [DESIGN.md](docs/components/design.md#prior-art) and [docs/components/research.md](docs/components/research.md).
