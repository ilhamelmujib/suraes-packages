# Design of the components

How the components' tokens, themes and variants are built, and why. [research.md](research.md)
is the survey of other systems that this follows; the *Prior art* section says what was
taken from where and what was changed.

## One rule

**A component is a plain function that takes words and values and returns a `ui` Node.** It
owns no state (the screen keeps values in signals, see `ui/STATE.md`), reads the theme when it
is built, and draws every colour as a "light|dark" pair, so one build serves both appearances.

## Tokens

| Scale | Words | Where |
|---|---|---|
| Space | none, hair 2, snug 4, tight 8, cosy 12, base 16, roomy 24, airy 32, vast 48, grand 64 | `tokens.space` |
| Type (a minor third from 12) | caption 12, small 14, body 16, lead 18, title 20, heading 24, display 32, hero 44; label, overline | `tokens.type` |
| Control size | xs 32, sm 36, md 44, lg 52, xl 60 (heights; text 13 to 19) | `tokens.sizing` |
| Radius | one base per theme; roles selector (0.6x), field (1x), box (1.5x), sheet (2x), pill | `Palette.corner` |
| Elevation | 0 flat, 1 resting, 2 raised, 3 floating | `tokens.lift` |
| Motion | quick .12, base .2, slow .35 s; all 0 under Reduce Motion | `tokens.duration` |

Words, not numbers, name the steps, so a caller says what a gap is for and the number can be
tuned later without touching a call. The space words are the components' own (they are not t-shirt
sizes and not a multiplier of a base unit).

## Colour

A theme is made from a **seed** (`theme.Seed`): the hue and vividness of the accent, the hue
and tint of the greys, the corner radius. `theme.make` turns it into a `Palette`:

- Colours are chosen in **OKLCH** (lightness, vividness, hue), so equal steps style equal and a
  green is as light as a blue of the same step. The ramps are computed, not tabulated: the
  palette holds no list of hex values from any other system.
- Six **tones**: neutral, accent, success, warning, danger, info. Each has `solid` and
  `onSolid` (a fill and the text on it), `soft` and `onSoft` (a quiet fill and its text), `line`
  (an outline) and `ink` (text and links of the tone on the page).
- Every pair that carries text is **moved along the lightness axis until it reaches the WCAG
  contrast** (4.5:1 for text, 3:1 for the edge of a control), in light and in dark, so a theme
  cannot make unreadable text. `tests/components_theme_test.sur` checks about 700 pairs: every theme,
  every tone, both appearances.
- Surfaces: page, surface (a card), raised (a menu, a dialog), sunken (a well). Text: text,
  muted (4.5:1), faint (3:1, for icons and decoration, never sentences). Edges: border and
  divider (decoration), edge (the boundary of a control, 3:1).
- A colour is a "#light|#dark" string, the way `ui` already resolves colours, so dark mode
  follows `ui.theme(...)` with no work in the component.
- Six themes: **dawn** (stone greys, terracotta), **harbor** (slate, sea blue), **grove**
  (moss, forest green), **plum** (plum greys, orchid, round corners), **graphite** (near-neutral,
  indigo, tight corners), **saffron** (cream, gold with dark text). `theme.fromAccent("brand",
  "#0e7c86")` makes one from a single colour; `theme.make(Seed(...))` from all the seeds.

## Variants: one model for every part

Three words, the same in every component that has them:

- **tone**: neutral, accent, success, warning, danger, info
- **style**: solid, soft, outline, ghost, link (badges: solid, soft, outline)
- **size**: xs, sm, md, lg, xl (forms and bars use sm, md, lg)

and a **shape** word where corners matter (`shape="pill"`). A tone and a style are independent:
"soft danger" is `tone="danger", style="soft"`, not a new name. An unknown word falls back to
the default (accent, solid, md) instead of failing.

A part that holds a value is **controlled**: it shows the value it is given and calls back with
the new one. A part that can fail takes `error` (a sentence) and shows it with an icon under
the control, and names it for a screen reader.

## Rules every part follows

- Everything pressed is at least 44 points tall: a control drawn smaller (xs, sm, chips) gets
  a transparent hit area of 44. Where text is scaled up to 1.25x or more, controls grow with
  it instead (nothing has a fixed height that text can overflow).
- Focus is `ui`'s: the ring is the accent, and `Pressable` shows it for the keyboard.
- Every icon-only control has a `label`; icons beside text are decorative.
- Text scale 2.0, right-to-left languages and reduced motion are drawn in the sweep test
  (`tests/components_sweep_test.sur`): nothing may be wider than the screen.
- Icons are asked for by a meaning of the components' (`"close"`, `"chevronDown"`) and drawn in one
  place, `src/parts/glyph.sur`. Changing the icon set changes one table.

## Names: one rule for all of `ui`

What draws something is named like a type; what answers or does something is named like a
function. So every function of `pkg.ui` that returns a `Node` is written with a capital:
`Column`, `Row`, `Text`, `ListView`, `Image`, and the styled parts `Button(...)`, `Badge(...)`,
`Input(...)`, `Modal(...)`. That is how views are written in the declarative toolkits people
come from (SwiftUI, Compose, Flutter, React, QML), and it tells a view from a call that does
something (`signal`, `run`, `theme`, `haptic`, `after`, `byWidth`, `chooseTheme`) at a glance.
This is a rule of `ui`, not of the language: suraes's own guide still writes functions in small
letters.

Where a styled part and a plain building block share a word, the part has the short name
(`Button`) and the plain block it restyles has `Plain` before it (`PlainButton`, `PlainBadge`);
the parts call the plain ones. Where the two are different things that only share a word, the
building block has a name that says what it is: `SharedElement` (the old `hero`), `KeyShortcut`
(the old `shortcut`), `RowGroup` (the old `section`), `CountBadge`. The complete list is in
[names.md](names.md). No two public names of `pkg.ui` differ only in case, apart from a type and
the function that makes one (`Camera`, `camera()`).

Everything comes through one module, `pkg.ui` (by name, or all with `.*`): the building blocks,
the parts, the values parts take (`Plan`, `Product`, `SignInForm`), the theme and the tokens.
Behind it the building blocks are in `src/foundation.sur` and the parts are written by area in
`src/parts`: `actions`, `display`, `feedback`, `forms`, `navigation`, `overlays`, `layout`, and
the blocks `marketing`, `accounts`, `commerce`, `apps`; plus `theme`, `tokens`, `color`, `glyph`.
The values parts take are in `partdata`. `src/lib.sur` passes their names on with `public import`;
a helper that is not part of the API is `internal` there.

## Prior art

Studied (see [research.md](research.md) for the sources and what was fetched or not):
Bootstrap, Tailwind and its component kits (daisyUI, Flowbite, Preline, Catalyst, HyperUI),
Bulma, Foundation, UIkit, Fomantic, Material and MUI, Ant Design, Chakra, Mantine, shadcn/ui and
Radix, Headless UI, Primer, Carbon, Atlassian, Pico, Open Props, HeroUI, PrimeVue, Element Plus,
and for mobile Forui, shadcn_flutter, React Native Paper, Tamagui, NativeWind, gluestack and
Material 3 in Compose.

What was **adopted** because every good system converges on it: three independent axes (tone,
style, size) instead of one flat list of variants; three to five named sizes with `md` as the
default; a role plus an on-role colour (`solid`/`onSolid`); a soft container colour per role;
one base radius from which the others derive (shadcn) split by kind of thing (daisyUI); ramps in
a perceptual colour space (Tailwind, Open Props); WCAG contrast as a rule, 44 points as the
touch floor; behaviour kept apart from style, parts controlled by their caller (Radix, Headless).

What was **changed** for suraes:

- The words are the components' own and read as sentences (`tone="danger", style="soft"`), not class
  strings and not another framework's names; the scales are words (cosy, roomy) rather than
  numbers.
- Contrast is **enforced when the theme is made**, not left to the person who picks a colour,
  and tested for every theme, tone and appearance.
- The palette is computed from seeds in OKLCH; there is no copied table of colour values, and
  a custom theme is one colour.
- Dark mode is the same roles with a second value, drawn through `ui`'s pair colours, so no
  part contains a `dark` branch.
- No part keeps hidden state; the screen owns every value.
- Nothing is copied: no source, CSS, markup, docs text, palette or naming list of any one
  framework. The anatomy of blocks (a pricing card has a name, a price, features, a button) is
  common practice.
