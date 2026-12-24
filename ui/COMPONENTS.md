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
import pkg.ui.{Node, signal, column}
import pkg.ui.components

fun app() -> () -> Node {
    let email = signal("")
    components.chooseTheme("harbor")
    return {
        column([
            components.input(email.get(), label="Email", hint="We never share it", keyboard="email") { s -> email.set(s) },
            components.button("Create account", size="lg", block=true) { create(email.get()) },
            components.button("Not now", style="ghost", tone="neutral", block=true) { skip() },
        ], gap=16, padding=24, bg=components.currentTheme().page)
    }
}
```

Every part is a plain function that returns a `ui` Node. It keeps no state: the screen keeps
values in signals, as in [ui/STATE.md](STATE.md), and a part shows the value it is given
and calls back with the next one.

**One door.** `import pkg.ui.components` gives every part as `components.<name>`
(`components.button`, `components.hero`), the types they take (`components.Plan`), the theme
(`chooseTheme`, `currentTheme`, `themeFromAccent`, `themeNames`) and the tokens (`spacePoints`,
`TOUCH`, `READING`). `ui` has a `button` too; the module's name tells the two apart. The parts
are written in the modules of `src/parts` (`actions`, `display`, `feedback`, `forms`,
`navigation`, `overlays`, `layout`, `marketing`, `accounts`, `commerce`, `apps`), which the
catalogue below names; `src/components.sur` is written from them by
`python3 tools/components/door.py` (run it after changing a public function there; `--check`
says whether it is in step). The modules can be imported on their own too
(`pkg.ui.parts.forms`).

**Status: 0.1, early.** Drawn and tested headlessly (layout, contrast, taps, right-to-left, text
at twice the size). Not yet looked at on a phone or in a window by a person.

## One model

Three words, the same in every part that has them:

| Word | Values |
|---|---|
| `tone` | neutral, accent, success, warning, danger, info |
| `style` | solid, soft, outline, ghost, link |
| `size` | xs, sm, md, lg, xl |

`actions.button("Delete", tone="danger", style="soft", size="sm", icon="trash")`. A tone and a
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

About 145 parts, by module. One line each; every one is in the gallery
(`examples/components-gallery.sur`) and in `pkg.ui.parts.showcase`.

**`actions`** — `button` (tone, style, size, icon, loading, block, shape), `iconButton`,
`buttonGroup`, `splitButton`, `toggleButton`, `floatingAction`, `chip`.

**`display`** — `heading`, `paragraph`, `overline`, `caption`; `badge`, `dot`, `counter`, `tag`,
`kbd`, `shortcut`; `avatar` (status, shape), `avatarStack`; `progressBar`, `progressRing`,
`progressSteps`; `stat`, `countdown`; `panel`, `divider` (with a label), `listGroup`, `item`,
`mediaObject`, `facts`; `codeBlock`, `inlineCode`, `quote`, `diff`; `skeletonText`, `skeletonRow`,
`skeletonCard`, `emptyState`, `indicator`, `swap`.

**`feedback`** — `alert` (soft, outline, solid), `banner`, `callout`, `inlineMessage`,
`notification`, `snack`, `loader`, `typing`.

**`forms`** — `formField`, `input` (hint, error, prefix, suffix, sizes), `textarea` (counter),
`searchField`, `passwordField` (strength meter), `dropdown`, `combobox`, `checkbox`, `radio`,
`radioGroup`, `switchRow`, `choiceCard`, `segmented`, `range`, `quantity`, `otpField`, `swatches`,
`dropZone`, `formSection`, `formActions`, `validationSummary`.

**`navigation`** — `tabs` (underline, pill, boxed), `breadcrumb`, `pagination`, `steps`,
`navbar`, `bottomNav`, `sidebar`, `toolbar`, `pageHeader`, `sectionHeader`, `menu`, `collapse`,
`accordion`.

**`overlays`** — `modal`, `confirm`, `bottomSheet`, `sideDrawer`, `tooltip`, `popover`.

**`layout`** — `vstack`, `hstack`, `cluster`, `gridOf`, `start`, `end`, `centered`, `container`,
`responsive`, `sidebarLayout`, `masterDetail`, `page`, `section`, `equal`, `space`.

**Blocks** — `marketing`: `hero`, `featureGrid`, `pricingCard`, `pricingTable`, `statsRow`,
`testimonial`, `faq`, `cta`, `teamGrid`, `logoStrip`. `accounts`: `signIn`, `signUp`,
`forgotPassword`, `verifyCode`, `settingRow`, `settingsGroup`, `profileHeader`,
`notificationItem`, `chatRow`, `comment`, `commentThread`, `activityFeed`. `commerce`:
`productCard`, `productGrid`, `cartLine`, `orderSummary`, `cartSummary`, `orderStatus`,
`invoice`. `apps`: `dashboardCard`, `lineChart`, `barChart`, `agenda`, `fileList`,
`commandPalette`, `onboardingPage`, `onboarding`, `errorPage` (404, offline, 403, failed),
`consentBar`, `mediaCard`, `articleCard`, `board`.

![buttons, plum, dark](docs/components/buttons-plum-dark.png) ![display, plum, dark](docs/components/display-plum-dark.png)

![marketing, graphite](docs/components/marketing-graphite.png) ![shopping, saffron](docs/components/shopping-saffron.png)

## Every size of screen

The parts take the width they are given, so one screen serves a phone, a phone that unfolds,
a tablet, a desktop window and a browser:

- Grids (`marketing.featureGrid`, `pricingTable`, `teamGrid`, `layout.gridOf`, `layout.fitGrid`)
  have as many columns as fit and never more than they have cells; with a `maxWidth` the cells
  stop growing and the grid stays in the middle.
- A form a person fills in alone (`accounts.signIn`, `signUp`, `forgotPassword`, `verifyCode`)
  stays `tokens.FORM` (420) points wide; text meant to be read (`testimonial`, `faq`, `hero`)
  stays a reading width; bands and boxes of rows (`statsRow`, `settingsGroup`) stop at
  `tokens.BAND` (880). All are centred in what is left.
- `commerce.cartSummary` puts the summary and the button beside the lines from 720 points.
- `layout.page`, `container`, `responsive`, `sidebarLayout` and `masterDetail` are for whole
  screens; `ui.widthClass` ("sm" to "xxl"), `ui.byWidth`, `ui.forSpace`, `ui.twoPane` and `ui.navigationFrame`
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
  with the theme's surface (`field` honours a `bg`).
- Parts that are as wide as their content hug in a row and stretch in a column; put them in
  `layout.start`, `layout.end` or `layout.centered` to keep their own width.
- Icons are `ui`'s own set ([docs/icons.md](docs/icons.md)); the components asks for them by a meaning
  of its own and `src/parts/glyph.sur` is the one table that names the icon for each.

## Prior art

See [DESIGN.md](docs/components/design.md#prior-art) and [docs/components/research.md](docs/components/research.md).
