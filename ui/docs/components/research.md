# Components research: what CSS frameworks and design systems ship, and what `ui` lacks

Date: 2026-12-23. Method: observe, imitate, modify (ATM). Everything below is recorded in our own words. No source code, CSS, markup, doc text or palette tables were copied. Short quoted terms are class or token names only.

## 1. Sources

### 1.1 Fetched (the page was read and the answer came from the page itself)

| Area | URL |
|---|---|
| daisyUI components | https://daisyui.com/components/ |
| daisyUI themes | https://daisyui.com/docs/themes/ |
| shadcn/ui components | https://ui.shadcn.com/docs/components |
| shadcn/ui theming | https://ui.shadcn.com/docs/theming |
| shadcn/ui blocks | https://ui.shadcn.com/blocks |
| Mantine home | https://mantine.dev/ |
| Mantine theme object | https://mantine.dev/theming/theme-object/ |
| Ant Design overview | https://ant.design/components/overview/ |
| Chakra v2 components | https://v2.chakra-ui.com/docs/components |
| Bulma documentation | https://bulma.io/documentation/components/ |
| MUI all components | https://mui.com/material-ui/all-components/ |
| Primer components | https://primer.style/product/components/ |
| Carbon components | https://carbondesignsystem.com/components/overview/components/ |
| Catalyst (Tailwind UI components) | https://catalyst.tailwindui.com/docs |
| Preline docs | https://preline.co/docs/index.html |
| Headless UI | https://headlessui.com/ |
| Radix (Accordion page only) | https://www.radix-ui.com/primitives/docs/components/accordion |
| PrimeVue (home and /button sidebar) | https://primevue.dev/ , https://primevue.dev/button |
| Element Plus | https://element-plus.org/en-US/component/overview.html |
| Atlassian design | https://atlassian.design/components |
| Foundation | https://get.foundation/sites/docs/ |
| UIkit | https://getuikit.com/docs/introduction |
| Fomantic UI | https://fomantic-ui.com/introduction/getting-started.html |
| Pico | https://picocss.com/docs |
| Open Props | https://open-props.style/ |
| Materialize (partial nav) | https://materializecss.com/ |
| HeroUI components and button | https://www.heroui.com/docs/components , https://www.heroui.com/docs/components/button |
| HyperUI home (block counts) | https://www.hyperui.dev/ |
| Material Web button | https://github.com/material-components/material-web/blob/main/docs/components/button.md |
| Tailwind colors | https://tailwindcss.com/docs/colors |
| Bootstrap colors | https://getbootstrap.com/docs/5.3/customize/color/ |
| WCAG 2.2 target size (min) | https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html |
| Forui | https://forui.dev/docs |
| shadcn_flutter | https://pub.dev/packages/shadcn_flutter |
| React Native Paper | http://oss.callstack.com/react-native-paper/docs/components/ActivityIndicator |
| Tamagui | https://tamagui.dev/ui/intro |
| gluestack-ui | https://gluestack.io/ui/docs/components/all-components |
| NativeWind | https://www.nativewind.dev/ |
| Compose Material components | https://developer.android.com/develop/ui/compose/components |
| Flutter Material widgets | https://docs.flutter.dev/ui/widgets/material |

### 1.2 Could not fetch, or fetched without usable content

- Bootstrap components index: the page returned only its title, so the list in the matrix is **from memory, not re-checked**. Its colour page was fetched and is reliable.
- Material 3 components page (m3.material.io): title only. Material 3 content is taken from the Compose and Flutter catalogues (fetched) plus Material Web (button only), and the state-layer numbers are **from memory, not re-checked**.
- Vuetify (all components, button): title only. Vuetify rows are **from memory, not re-checked**.
- Flowbite: HTTP 429 twice. Flowbite is covered through Preline, daisyUI and memory. Its component list is **from memory, not re-checked**.
- Tailwind Plus / Tailwind UI blocks: behind a login. Block categories are **from memory, not re-checked**. Only Catalyst (public) was read.
- HyperUI /components: 404. The home page was read instead.
- Naive UI, Park UI, Ark UI: 404. **From memory, not re-checked**.
- Polaris (redirected to shopify.dev, not followed), React Spectrum (no list in page), Fluent UI (story book gave only a title), Semantic UI original (only the Fomantic fork was read), Radix full sidebar, Apple HIG (title only; the 44 pt figure is **from memory, not re-checked**), Material state-layer page (values missing).
- Not attempted: Tailwind UI Application UI listing, Material Web other components, RN Reusables, NativewindUI, Flutter Cupertino list.

Consequence: the Primer/Carbon half of the "PCF" column is fetched. The Fluent third is from memory.

## 2. Component matrix

Columns, in order: **BS** Bootstrap, **TW** Tailwind family (daisyUI, Flowbite, Preline, Catalyst), **Bu** Bulma, **An** Ant Design, **CM** Chakra and Mantine, **SR** shadcn and Radix, **MD** Material and MUI, **PCF** Primer, Carbon, Fluent, **Mo** the Flutter, Compose and RN ecosystems (Material widgets, Paper, Forui, shadcn_flutter, gluestack, Tamagui).

Last column "ui": **yes** = a public function exists in `ui` (API.txt). **partial** = only primitives or a loose cousin exist, no named styled component. **no** = absent. This says nothing about styling polish or variants; that audit belongs to this work.

Marks for Fluent, Vuetify, Flowbite, Bootstrap are partly from memory (section 1.2). Treat single-cell disagreements there as soft.

### 2.1 Actions

| Component | BS | TW | Bu | An | CM | SR | MD | PCF | Mo | ui |
|---|---|---|---|---|---|---|---|---|---|---|
| Button | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Icon button | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Button group | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | partial |
| Split button | ✓ | ✓ | – | ✓ | – | – | ✓ | ✓ | – | no |
| Floating action button | – | ✓ | – | ✓ | – | – | ✓ | – | ✓ | yes |
| Speed dial | – | ✓ | – | ✓ | – | – | ✓ | – | ✓ | no |
| Toggle button / group | ✓ | – | – | – | ✓ | ✓ | ✓ | ✓ | ✓ | partial |
| Segmented control | – | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | ✓ | yes |
| Close / dismiss button | ✓ | ✓ | ✓ | – | ✓ | – | – | – | – | partial |
| Link | ✓ | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | ✓ | yes |
| Copy to clipboard button | – | ✓ | – | ✓ | ✓ | – | – | ✓ | – | partial |
| Share button | – | – | – | – | – | – | – | – | – | yes |
| Loading button (spinner inside) | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | partial |
| Swap (two-state icon) | – | ✓ | – | – | – | – | ✓ | – | – | no |

### 2.2 Display

| Component | BS | TW | Bu | An | CM | SR | MD | PCF | Mo | ui |
|---|---|---|---|---|---|---|---|---|---|---|
| Card | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Tile / clickable card | – | ✓ | – | – | – | – | – | ✓ | ✓ | partial |
| Badge (label) | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Badge (count / dot overlay) | – | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | ✓ | yes |
| Tag / chip | – | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | yes |
| Status dot / lozenge | – | ✓ | – | ✓ | – | – | – | ✓ | – | partial |
| Avatar | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Avatar group / stack | – | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | ✓ | yes |
| Image with fallback | ✓ | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ | yes |
| Image viewer / lightbox | – | ✓ | – | ✓ | – | – | – | – | ✓ | partial |
| Aspect-ratio box | ✓ | ✓ | ✓ | – | ✓ | ✓ | – | – | ✓ | yes |
| Divider / separator | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Divider with label | – | ✓ | – | ✓ | ✓ | – | – | – | – | partial |
| Typography set (heading, text, caption) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | partial |
| Highlight (marked text) | – | – | – | – | ✓ | – | – | – | – | no |
| Inline code / kbd | ✓ | ✓ | – | ✓ | ✓ | ✓ | – | ✓ | – | partial |
| Code block with copy | – | ✓ | – | – | ✓ | ✓ | – | ✓ | – | no |
| Blockquote / callout | ✓ | ✓ | ✓ | – | ✓ | – | – | ✓ | – | partial |
| Description list / key-value | ✓ | ✓ | – | ✓ | – | – | – | ✓ | – | partial |
| Statistic / KPI tile | – | ✓ | ✓ | ✓ | ✓ | – | – | ✓ | ✓ | no |
| Trend indicator (up/down delta) | – | ✓ | – | ✓ | – | – | – | – | – | no |
| Timeline | – | ✓ | – | ✓ | – | – | ✓ | ✓ | ✓ | yes |
| Rating / stars | – | ✓ | – | ✓ | ✓ | – | ✓ | – | ✓ | yes |
| Countdown | – | ✓ | – | ✓ | – | – | – | – | – | yes |
| Calendar (month view) | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Agenda / schedule list | – | – | – | ✓ | – | – | – | – | ✓ | no |
| Carousel | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | – | ✓ | yes |
| Marquee / ticker | – | ✓ | – | – | – | – | – | – | – | no |
| Chat bubble | – | ✓ | – | – | – | – | – | – | ✓ | yes |
| Diff / before-after compare | – | ✓ | – | – | – | – | – | – | – | no |
| QR code | – | – | – | ✓ | – | – | – | – | – | no |
| Watermark | – | – | – | ✓ | – | – | – | – | – | no |
| Truncated text with expand | – | ✓ | – | ✓ | ✓ | – | – | ✓ | – | partial |
| Relative time label | – | – | – | – | – | – | – | ✓ | – | partial |
| Markdown view | – | – | – | – | – | – | – | – | – | yes |

### 2.3 Feedback

| Component | BS | TW | Bu | An | CM | SR | MD | PCF | Mo | ui |
|---|---|---|---|---|---|---|---|---|---|---|
| Alert / inline message | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | partial |
| Banner (page-wide) | – | ✓ | – | ✓ | – | – | – | ✓ | ✓ | no |
| Callout with action | – | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | – | no |
| Toast | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Snackbar | – | – | – | – | – | – | ✓ | – | ✓ | yes |
| Notification stack / centre | – | ✓ | ✓ | ✓ | ✓ | – | – | ✓ | – | partial |
| Progress bar | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Progress ring / circular | – | ✓ | – | ✓ | ✓ | – | ✓ | – | ✓ | yes |
| Segmented meter | – | – | – | – | ✓ | – | – | ✓ | – | no |
| Spinner / loader | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Skeleton / placeholder | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Empty state | – | ✓ | – | ✓ | – | ✓ | – | ✓ | – | yes |
| Error / result page | – | ✓ | – | ✓ | – | – | – | – | – | yes |
| Success result | – | ✓ | – | ✓ | – | – | – | – | – | partial |
| Gauge | – | – | – | ✓ | – | – | – | – | – | yes |
| Shimmer text | – | – | – | – | – | – | – | – | ✓ | no |
| Confetti / celebration | – | ✓ | – | – | – | – | – | – | – | no |
| Upload progress row | – | ✓ | – | ✓ | – | – | – | ✓ | – | no |
| Onboarding spotlight / tour | – | – | – | ✓ | ✓ | – | – | ✓ | – | no |

### 2.4 Navigation

| Component | BS | TW | Bu | An | CM | SR | MD | PCF | Mo | ui |
|---|---|---|---|---|---|---|---|---|---|---|
| Top app bar | ✓ | ✓ | ✓ | ✓ | – | – | ✓ | ✓ | ✓ | yes |
| Large-title bar (iOS style) | – | – | – | – | – | – | – | – | – | yes |
| Bottom tab bar | – | ✓ | – | – | – | – | ✓ | – | ✓ | yes |
| Tabs (top) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Underline tabs | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | partial |
| Navigation rail | – | – | – | – | – | – | ✓ | – | ✓ | yes |
| Sidebar / side menu | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | partial |
| Navigation drawer | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | – | ✓ | yes |
| Menu (vertical list nav) | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | partial |
| Mega menu | – | ✓ | – | – | – | ✓ | – | – | – | no |
| Menubar | – | – | – | – | – | ✓ | ✓ | – | – | no |
| Breadcrumbs | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Pagination | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Page dots | – | – | – | – | – | – | – | – | – | yes |
| Stepper / steps (progress tracker) | – | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | ✓ | yes |
| Wizard (multi-step form shell) | – | – | – | – | – | – | – | – | – | yes |
| Anchor / scrollspy | ✓ | ✓ | – | ✓ | ✓ | – | – | – | – | no |
| Back-to-top | – | – | – | ✓ | ✓ | – | – | – | – | no |
| Dock | – | ✓ | – | – | – | – | – | – | – | no |
| Page header (title, actions, crumbs) | – | ✓ | – | ✓ | – | – | – | ✓ | – | partial |
| Command palette | – | ✓ | – | – | ✓ | ✓ | – | ✓ | – | no |
| App switcher / shell frame | – | ✓ | – | ✓ | – | ✓ | – | ✓ | ✓ | partial |

### 2.5 Forms

| Component | BS | TW | Bu | An | CM | SR | MD | PCF | Mo | ui |
|---|---|---|---|---|---|---|---|---|---|---|
| Text input | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | partial |
| Textarea / auto-grow | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | partial |
| Input group (prefix, suffix, addon) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | – | no |
| Floating label | ✓ | ✓ | – | – | ✓ | – | ✓ | – | ✓ | no |
| Password with reveal | – | ✓ | – | ✓ | ✓ | – | – | – | – | no |
| Password strength meter | – | ✓ | – | – | – | – | – | – | – | no |
| Number input / stepper | – | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | – | yes |
| Search field | – | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | ✓ | yes |
| PIN / OTP | – | ✓ | – | – | ✓ | ✓ | – | – | ✓ | yes |
| Select / dropdown picker | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | partial |
| Combobox / autocomplete | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Multi-select | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | partial |
| Tag / token input | – | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | ✓ | yes |
| Cascader | – | – | – | ✓ | – | – | – | – | – | no |
| Tree select | – | – | – | ✓ | ✓ | – | – | – | – | no |
| Transfer list | – | – | – | ✓ | – | – | ✓ | – | – | no |
| Checkbox | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Checkbox group | – | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | – | partial |
| Radio / radio group | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Radio card / selectable tile | – | ✓ | – | – | ✓ | – | – | ✓ | ✓ | no |
| Switch / toggle | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Slider | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Range slider | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | – | ✓ | yes |
| Knob / dial | – | – | – | – | – | – | – | – | – | no |
| Date picker | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Date range picker | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | – | ✓ | yes |
| Time picker | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | – | ✓ | yes |
| Date-time picker | – | ✓ | – | ✓ | ✓ | – | ✓ | – | ✓ | partial |
| Wheel picker | – | – | – | – | – | – | – | – | ✓ | yes |
| Colour picker | – | ✓ | – | ✓ | ✓ | – | – | – | – | yes |
| File upload / drop zone | ✓ | ✓ | ✓ | ✓ | ✓ | – | – | ✓ | – | partial |
| Image upload with preview | – | ✓ | – | ✓ | – | – | – | – | – | partial |
| Form field (label, hint, error) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Form container with validation | ✓ | ✓ | – | ✓ | ✓ | ✓ | – | ✓ | ✓ | yes |
| Fieldset / form section | ✓ | ✓ | – | – | – | ✓ | – | ✓ | – | yes |
| Inline edit | – | – | – | ✓ | ✓ | – | – | – | – | no |
| Rich text editor | – | ✓ | – | – | ✓ | – | – | – | – | no |
| Signature pad | – | – | – | – | – | – | – | – | – | yes |
| Rating input | – | ✓ | – | ✓ | ✓ | – | ✓ | – | ✓ | yes |
| Mention input | – | – | – | ✓ | ✓ | – | – | – | – | no |
| Chat composer | – | – | – | – | – | – | – | – | ✓ | yes |

### 2.6 Overlays

| Component | BS | TW | Bu | An | CM | SR | MD | PCF | Mo | ui |
|---|---|---|---|---|---|---|---|---|---|---|
| Dialog / modal | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Alert / confirm dialog | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Popconfirm (small anchored confirm) | – | – | – | ✓ | – | – | – | – | – | no |
| Bottom sheet | – | ✓ | – | – | ✓ | ✓ | ✓ | – | ✓ | yes |
| Action sheet (iOS) | – | – | – | – | – | – | – | – | ✓ | yes |
| Full-screen sheet | – | – | – | – | – | – | ✓ | – | ✓ | yes |
| Side drawer / offcanvas | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Popover | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Tooltip | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Toggletip (click-open tooltip) | – | – | – | – | – | – | – | ✓ | – | partial |
| Hover card | – | ✓ | – | – | ✓ | ✓ | – | – | ✓ | no |
| Dropdown menu | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Context menu | – | ✓ | – | ✓ | ✓ | ✓ | – | ✓ | ✓ | yes |
| Menu button | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Select panel (searchable overlay) | – | – | – | – | – | – | – | ✓ | – | partial |
| Backdrop / scrim | – | ✓ | – | – | – | – | ✓ | – | ✓ | partial |
| Lightbox | – | ✓ | – | ✓ | – | – | – | – | ✓ | partial |

### 2.7 Layout

| Component | BS | TW | Bu | An | CM | SR | MD | PCF | Mo | ui |
|---|---|---|---|---|---|---|---|---|---|---|
| Stack (v/h) | ✓ | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | ✓ | yes |
| Grid / columns | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | yes |
| Responsive grid (auto-fit) | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | – | – | yes |
| Wrap / flow | – | ✓ | – | ✓ | ✓ | – | – | – | ✓ | yes |
| Container (max width) | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | – | partial |
| Section | ✓ | ✓ | ✓ | – | – | – | – | – | – | yes |
| Hero | – | ✓ | ✓ | – | – | – | – | – | – | yes |
| Spacer / gap | – | ✓ | – | ✓ | ✓ | – | – | – | ✓ | yes |
| Center / align | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | – | ✓ | yes |
| Scroll area with shadow edges | – | ✓ | – | – | ✓ | ✓ | – | – | – | partial |
| Split view / resizable panes | – | ✓ | – | ✓ | – | ✓ | – | ✓ | ✓ | yes |
| Masonry | – | ✓ | – | ✓ | ✓ | – | ✓ | – | – | no |
| Sticky header | ✓ | ✓ | – | ✓ | – | – | – | – | ✓ | yes |
| Panel / surface | – | ✓ | ✓ | – | ✓ | – | ✓ | ✓ | ✓ | partial |
| Media object (icon + text row) | ✓ | ✓ | ✓ | – | – | ✓ | – | ✓ | – | yes |
| Page layout (header, main, aside) | – | ✓ | – | ✓ | – | ✓ | – | ✓ | ✓ | partial |
| Safe-area wrapper | – | – | – | – | – | – | – | – | ✓ | yes |

### 2.8 Data

| Component | BS | TW | Bu | An | CM | SR | MD | PCF | Mo | ui |
|---|---|---|---|---|---|---|---|---|---|---|
| List | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | yes |
| List item (leading, title, trailing) | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | yes |
| Grouped list (inset, sectioned) | ✓ | ✓ | – | – | – | – | ✓ | ✓ | ✓ | partial |
| Reorderable list | – | ✓ | – | ✓ | – | – | – | ✓ | ✓ | yes |
| Swipe actions on a row | – | – | – | – | – | – | – | – | ✓ | yes |
| Table | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Data table (sort, filter, select) | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | partial |
| Table pagination footer | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | – | partial |
| Tree view | – | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | ✓ | yes |
| Accordion / collapse | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | yes |
| Kanban board | – | – | – | – | – | – | – | – | – | yes |
| Org chart | – | – | – | – | – | – | – | – | – | no |
| Bar / line / pie charts | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | – | yes |
| Area / radar / radial charts | – | ✓ | – | ✓ | ✓ | ✓ | ✓ | ✓ | – | no |
| Sparkline | – | ✓ | – | ✓ | ✓ | – | – | – | – | no |
| Heatmap / calendar heatmap | – | ✓ | – | ✓ | ✓ | – | – | – | – | no |
| Map view | – | ✓ | – | – | – | – | – | – | – | no |
| Chat transcript | – | ✓ | – | – | – | – | – | – | ✓ | yes |
| File tree | – | – | – | ✓ | – | – | – | ✓ | – | partial |
| Virtualised long list | – | – | – | ✓ | ✓ | – | – | ✓ | ✓ | yes |

### 2.9 Blocks and patterns

Rows here are screens or sections built from the parts above. "Mo" means the mobile ecosystems ship it ready-made, not as a recipe. Almost nothing mobile does.

| Block | BS | TW | Bu | An | CM | SR | MD | PCF | Mo | ui |
|---|---|---|---|---|---|---|---|---|---|---|
| Hero (headline, sub, CTA, media) | ✓ | ✓ | ✓ | – | – | – | – | – | – | partial |
| Feature grid | ✓ | ✓ | – | – | – | – | – | – | – | no |
| Pricing table / tiers | ✓ | ✓ | – | – | – | – | – | – | – | no |
| Stats row | – | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | – | no |
| Testimonial | – | ✓ | – | – | – | – | – | – | – | no |
| Logo cloud | – | ✓ | – | – | – | – | – | – | – | no |
| FAQ (accordion list) | – | ✓ | – | – | – | – | – | – | – | no |
| CTA banner | – | ✓ | – | – | – | – | – | – | – | no |
| Footer | ✓ | ✓ | ✓ | ✓ | – | – | – | – | – | no |
| Navbar with actions | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ | ✓ | partial |
| Sign in / sign up form | – | ✓ | – | ✓ | – | ✓ | – | – | – | no |
| Social login row | – | ✓ | – | – | – | ✓ | – | – | – | no |
| Verify code screen (OTP) | – | ✓ | – | – | – | ✓ | – | – | – | no |
| Settings row list (toggle, value, chevron) | – | ✓ | – | – | – | ✓ | – | ✓ | ✓ | partial |
| Profile header | – | ✓ | – | ✓ | – | – | – | ✓ | – | no |
| Account / billing form | – | ✓ | – | – | – | ✓ | – | – | – | no |
| Dashboard shell (sidebar, header, cards) | ✓ | ✓ | – | ✓ | ✓ | ✓ | – | ✓ | – | no |
| Notification list / inbox | – | ✓ | – | ✓ | – | – | – | ✓ | – | no |
| Activity feed | – | ✓ | – | ✓ | – | – | – | ✓ | – | partial |
| Product card, product grid | – | ✓ | – | – | – | – | – | – | – | no |
| Cart / checkout summary | – | ✓ | – | – | – | – | – | – | – | no |
| Order status tracker | – | ✓ | – | ✓ | – | – | – | – | – | partial |
| Blog / article card | – | ✓ | – | – | – | – | – | – | – | no |
| Empty state with CTA | – | ✓ | – | ✓ | – | ✓ | – | ✓ | – | yes |
| Onboarding carousel | – | – | – | – | – | – | – | – | – | partial |
| Command palette | – | ✓ | – | – | ✓ | ✓ | – | ✓ | – | no |
| Search results page | – | ✓ | – | ✓ | – | – | – | – | – | no |
| Filter bar with chips | – | ✓ | – | ✓ | – | – | ✓ | ✓ | – | partial |
| Confirm-destructive flow | – | ✓ | – | ✓ | – | ✓ | – | ✓ | – | partial |
| Error page (404, offline, 500) | – | ✓ | – | ✓ | – | – | – | – | – | yes |

Row count: 215 rows across the nine groups (some rows are variants of the same part).

### 2.10 Reading the matrix

- Everything in the first three columns is mature; the mobile column is thin on display, data and blocks.
- Components that only one family has, and that are cheap and distinctive: swap, dock, diff, marquee, hover 3D card (daisyUI/Preline); inline edit, popconfirm, transfer, cascader, tour, watermark (Ant); knob, org chart, terminal, compare (PrimeVue); segmented meter, trend chip, KPI, shimmer text (HeroUI Pro, Chakra); token/pill input (Primer, Carbon).
- The "ui" column is already ahead of every mobile ecosystem on chat, kanban, signature, wizard, wheel picker, large-title bar and swipe actions.

## 3. Conventions per area

### 3.1 Variants (emphasis axis)

What the best ones converge on:

- **Material Web**: five button emphases from loudest to quietest: filled, tonal, elevated, outlined, text. The docs tie each to a purpose (final action, mid-priority, patterned background, secondary, low priority).
- **HeroUI v3**: primary, secondary, tertiary, outline, ghost, danger, danger-soft. Here the *tone is folded into the variant* instead of a second axis.
- **Bootstrap**: solid and outline, with eight semantic colours. Since 5.3 each colour also exposes a *subtle background, subtle border, emphasis text* trio. This trio is what makes soft alerts, badges and tags possible.
- **daisyUI**: tone words (primary, secondary, accent, neutral, info, success, warning, error) times style words (solid default, outline, dash, soft, ghost, link). From memory for the style words, not re-checked.
- **Ant**: primary, default, dashed, text, link, plus a danger flag.
- **shadcn**: default, secondary, destructive, outline, ghost, link.
- **Mantine** (from memory): filled, light, outline, subtle, transparent, white, default, gradient.

Convergent rule: **three independent axes**: *tone* (neutral, brand, info, success, warning, danger) x *style* (solid, soft/tonal, outline, ghost, link) x *size*. Everything else is state. Systems that merge tone and style into one flat list (HeroUI, shadcn) have shorter docs but cannot do "soft danger" without a new name; HeroUI has to add "danger-soft". For the package: keep the three axes and offer short presets.

### 3.2 Sizes

- Bootstrap: default plus two steps (sm, lg). Bulma: small, normal, medium, large. Ant: small, middle, large. HeroUI: sm, md, lg. daisyUI: xs, sm, md, lg, xl (from memory). Mantine: xs to xl (radius list seen on the theme page; same five-step naming is used for sizes, from memory). Fluent and Material: small, medium, large with extra-small on some (from memory).
- Convergence: **5 named steps xs, sm, md, lg, xl, with md the default**, but most systems only use three in practice. For a touch package the sensible shipping set is **sm, md, lg**, with an xs reserved for inline tags and an xl for hero buttons.
- Heights seen across memory of those systems cluster around 24-28 (sm), 32-40 (md), 44-56 (lg) in CSS px. Do not copy a table; derive ours from the 44/48 touch rule: **md control = 44, lg = 52, sm = 36 with an enlarged hit area to 44 via `tapArea`**.

### 3.3 Design tokens

**Spacing.** Tailwind and Open Props use a numeric ladder on a 4 px base. Open Props has 16 rem steps (000 to 15) plus px twins, plus fluid steps (fetched). Bootstrap has six steps from 0 to 5 on an 8 px base (from memory). Convergence: a 4 px base with ~12 steps, roughly doubling after step 8.

**Radius.** Strongest idea found: **shadcn derives the whole radius set from one base value** with multipliers from 0.6 to 2.6 (fetched). daisyUI goes one better and splits radius **by role**: selector (toggles, checkboxes), field (inputs), box (cards, modals) (fetched). Mantine and Open Props use a 5-6 step ladder (fetched). the package should offer one base plus a three-role split, which gives a theme a single dial that still lets a pill-shaped button sit beside a square card.

**Type.** Open Props: 00 to 8 size steps, 9 weights, line-height and letter-spacing scales (fetched). Material and Fluent use named roles (display, headline, title, body, label) times three sizes (from memory). Convergence: **named roles beat raw sizes on mobile**, because users scale text (Dynamic Type, font scale). Ship ~10-12 roles.

**Elevation.** Open Props has 6 outer-shadow steps, 5 inner (fetched). Material 3 has 6 levels (0-5) and relies on tonal surface colour more than shadow in dark mode (from memory). Convergence: 5-6 steps, with a **surface-tint alternative in dark mode**, because shadows disappear on dark backgrounds.

**Colour ramps.** Fetched numbers: Tailwind = 26 families x 11 steps (50 to 950) in OKLCH, with **no semantic layer**; Bootstrap = 10 hues x 9 steps plus grays; Open Props = 20 hues x 13 steps (0 to 12); Mantine = 10 shades (0 to 9) per colour with a *primary shade per scheme* (light 6, dark 8). Convergence: **10-11 steps per hue**; the "brand" step lives around the 5th-7th, the lightest steps are backgrounds, the darkest are text. OKLCH is the current best practice for even perceived lightness. the package: ~8 hues x 11 steps generated, not hand tuned.

**Semantic roles.** Four patterns seen:
1. shadcn: a pair per role: surface name and the same name with a `-foreground` suffix (fetched).
2. daisyUI: `base-100/200/300` + `base-content`; `primary/secondary/accent/neutral` + `-content`; four status roles (fetched).
3. Bootstrap: eight theme colours + subtle/emphasis trio, plus body/secondary/tertiary/emphasis text and background (fetched).
4. Material 3: primary, secondary, tertiary, error, each with on-, container and on-container, plus surface ladder and outline (from memory).
Convergence: **role + on-role pair**, a **container (soft) variant per role**, and a **3-step surface ladder**. Our roles: `brand, neutral, info, success, warning, danger`, each with `solid, onSolid, soft, onSoft, line`, plus `bg, surface, raised, text, muted, line`.

**State layers.** Material: overlays of a content colour at fixed opacities on hover, focus, press, drag. The values I remember (8, 10, 10, 16 percent) are **from memory, not re-checked**. On touch there is no hover, so only *pressed* and *focused* matter; use ~10% for press and a ring for focus.

**Focus rings.** Atlassian ships a dedicated focus-ring component (fetched). Forui ships a "focused outline" foundation (fetched). Convergence: a 2 px ring in an accent colour with a 2 px offset gap, shown on keyboard focus only. In `ui` this matters on macOS and iPad keyboards.

**Density.** Vuetify (memory) offers default, comfortable, compact; Fluent and Ant have small/middle/large; Material has density scales -1 to -3. Convergence: **a density dial separate from size** (affects padding and row height, not font). Cheap for us: one theme value.

**Dark mode.** Bootstrap switches via a data attribute plus per-role variables. daisyUI ships whole named themes (light and dark are two themes). shadcn flips a set of variables. Convergence: **themes are data**; dark is a second value set for the same roles, not a second component set. Mantine's per-scheme primary shade shows that even the brand step must move.

### 3.4 Accessibility

- **Target size.** WCAG 2.2 minimum is 24 x 24 CSS px with five exceptions (fetched). Apple asks 44 x 44 pt and Material 48 x 48 dp (both from memory, not re-checked). the package uses 44 as the floor and 48 on Android; visible size may be smaller if the hit area grows.
- **Contrast.** WCAG AA: 4.5:1 for body text, 3:1 for large text and UI components (from memory). The Tailwind-style 11-step ramp lets you guarantee this: step 600+ on 50 passes for most hues; the package must test it at build time.
- **Focus visibility.** See 3.3. Never remove the ring without a replacement.
- **Reduced motion.** `ui` already has `reduceMotion`; the package should read it in every animated part (spinner may keep a slow fade, skeleton shimmer becomes a static tint, sheet slides become fades).
- **Non-colour cues.** Status must use icon + text, not colour alone (alert, badge, form error).
- **Semantics.** Headless UI, Radix, Ark and React Aria pages all promote the "behaviour layer separate from the style layer" split. Our `announce`, role and label fields should be set by the component parts automatically.

### 3.5 Distribution and theming models

| Model | Examples | What it means for us |
|---|---|---|
| Classes plus CSS variables | Bootstrap, Bulma, Pico, daisyUI | Not applicable; we have no CSS. The *token names* carry over. |
| Utility first | Tailwind, NativeWind | Utilities are not how you get ready-made parts. NativeWind itself ships no components (fetched); it points to third-party kits. |
| Copy-in components | shadcn/ui, Park UI, shadcn_flutter, Forui | Proven path on mobile. Files you own, theme by variables. Fits a package of small functions. |
| Headless primitives | Radix, Headless UI, Ark, React Aria | Behaviour without style. `ui` is partly this today. |
| Full themed library | MUI, Ant, Chakra, Mantine, PrimeVue | One theme object, many parts; the model for this package. |
| Design-system platform | Primer, Carbon, Atlassian, Fluent | Tokens, foundations, patterns. Atlassian ships tokens, motion, focus ring and primitives as separate libraries (fetched). |

## 4. Most reused blocks and their anatomy

Catalogue facts (fetched): HyperUI lists **application** groups: accordions, app shells, charts, form layouts, inputs, loaders, page headers, side menus, tables; **marketing** groups: banners, blog cards, buttons, cards, CTAs, feature grids, footers, headers, product cards. shadcn blocks: dashboard (sidebar + charts + data table), sidebars (icon-collapsing, with submenus), login (muted background, split with image), signup. Tailwind UI categories (marketing: hero, feature, CTA, pricing, testimonial, logo cloud, stats, FAQ, team, blog, newsletter, footer, header, banner, contact; application: shells, headings, lists, forms, feeds, overlays, page examples; ecommerce: product lists, product overviews, carts, checkout, order summaries, reviews) are **from memory, not re-checked**.

For a mobile package the web-only blocks (footer, logo cloud, blog index) drop out; the rest translate. Anatomies below are ours, derived from the repeated shape seen across catalogues.

| Block | Parts (top to bottom) | Variants worth shipping |
|---|---|---|
| Hero / splash | eyebrow tag, headline, supporting line, primary and secondary action, media (image or illustration) | centred, left with media, full-bleed image with scrim |
| Onboarding page | illustration, headline, line, page dots, next and skip | 3-step carousel, permission ask |
| Feature list | icon tile, title, one-line description | grid of 2, vertical list, alternating |
| Pricing tiers | tier name, price with period, feature checks, CTA, "popular" badge | stacked, horizontal pager, compare toggle (monthly/yearly segmented) |
| Stats row | label, big number, delta chip (trend), optional sparkline | 2-up, 3-up, with icon |
| Testimonial | quote, avatar, name, role, rating | single, carousel |
| FAQ | question row with chevron, answer area | single-open, multi-open |
| CTA banner | headline, line, one button | inline, sticky bottom |
| Sign in / sign up | logo, heading, email, password with reveal, forgot link, primary button, divider "or", social buttons, switch-mode link, legal line | single column, split with image (tablet), magic link |
| Verify code | heading, hint with target, PIN field, resend with countdown, change-address link | 4 or 6 digits |
| Settings screen | section header, rows (leading icon, title, optional value, trailing switch or chevron), destructive row at the end, footer note | grouped inset, plain list |
| Profile header | avatar (with badge), name, handle or role, stats, edit and share buttons | compact, cover image |
| Account form | grouped fields, helper text, save bar (sticky) | single page, wizard |
| App shell (tablet, desktop) | rail or sidebar, top bar with search, content, optional aside | rail collapsed, sidebar expanded, bottom tabs on phone |
| Dashboard | page header (title, range picker, actions), KPI row, chart cards, table card | 2 columns, single scroll |
| Inbox / notification list | filter chips, list items with unread dot and time, swipe actions, empty state | grouped by day |
| Activity feed | avatar, sentence with emphasis, time, optional attachment | timeline style, compact |
| Empty state | illustration or icon, title, one-line reason, primary action, optional secondary | page, inline in card, search no-results |
| Error state | icon, title, cause, retry, optional "copy details" | offline, 404, server |
| Product card | image (aspect ratio), badge, title, rating, price, quick action | grid, horizontal |
| Cart / summary | line items with stepper, promo field, totals rows, checkout button | sheet, page |
| Order tracker | steps with state (done, current, next), time under each | vertical, horizontal |
| Command palette | search field, grouped results, shortcut hints, footer help | overlay, full screen on phone |
| Filter bar | search, chip row (scroll), sort menu, clear | sticky, in sheet |
| Confirm destructive | icon, title, consequence line, danger button, cancel | alert dialog, sheet |
| Page header | back, title, subtitle, action cluster | large title, compact |

Convention seen everywhere: **blocks are thin compositions of 3-6 parts, take plain data and callbacks, and own no state** (shadcn blocks and Tailwind UI both work this way; Catalyst's 23 parts are the base they compose from).

## 5. The honest gap

### 5.1 What the mobile ecosystems provide

- **Flutter Material** (fetched): about 27 entries in five Material groups: actions (buttons, FAB, icon button, segmented), communication (badge, linear progress, snackbar), containment (alert dialog, bottom sheet, card, divider, list tile), navigation (app bar, bottom app bar, navigation bar, drawer, rail, tab bar), selection (checkbox, chip, date picker, menu, radio, slider, switch, time picker), plus text field. That is Material only, and it has moved into a separate package.
- **Compose Material 3** (fetched): the same groups; adds carousel, search bar, scaffold, tooltips, badges. No avatar, table, empty state, stepper, timeline, accordion, skeleton in the stock list (from reading the page; a few exist in other libraries).
- **React Native Paper** (fetched): around 40 parts, Material only: appbar, avatar, badge, banner, bottom nav, button, card, checkbox, chip, data table, dialog, divider, drawer, FAB, helper text, list family, menu, modal, progress bar, radio, search bar, segmented buttons, snackbar, surface, switch, text input, toggle button, tooltip. No table sorting, no calendar, no skeleton, no stepper.
- **Forui** (fetched): 57 widgets, shadcn-inspired. Strong on forms, overlays (context menu, popover menu, sheet, toast, tooltip), tiles. Missing: chart, skeleton (it lists none), stepper, timeline, kanban.
- **shadcn_flutter** (fetched): claims 84 and lists ~57 (accordion, command, carousel, steps, timeline, tree, tracker, phone input, chip input, color picker, number ticker). Only the "new york" look; theme by a colour scheme name plus one radius value.
- **gluestack-ui** (fetched): 47 RN parts including action sheet, bottom sheet, calendar, date-time picker, image viewer, chat-ai, liquid-glass. Primitive layout parts (box, hstack, vstack) are counted as components.
- **Tamagui** (fetched): ~45 parts, a compiler, tokens and themes (stacks, forms, menus, panels, content). Strong token system; thin catalogue.
- **NativeWind** (fetched): utilities only; no components.

### 5.2 What web frameworks have that mobile lacks

1. **Whole families of display parts**: stat/KPI, description list, timeline, avatar group, empty/result states, skeleton variants, code block, callouts.
2. **Blocks**: nothing mobile ships hero, pricing, auth screens, settings screens, dashboards, order trackers. Web has thousands (HyperUI alone lists ~200 across its groups).
3. **A real token contract**: roles, ramps, density, radius roles, dark flip. Flutter/Compose give a Material colour scheme; RN gives nothing standard. Only Tamagui comes close.
4. **Variants as axes**: mobile libraries ship one look (Material, or one shadcn style).
5. **Data components**: sortable tables with selection, tree select, cascader, transfer, charts beyond three kinds.
6. **Advanced input**: input group with addons, floating label, password strength, tokens, mention, inline edit.
7. **Marketing and e-commerce patterns**.
8. **Theme packs as data**: daisyUI ships dozens of named themes; no mobile library does.

### 5.3 What `ui` already has (so we do not redo it)

Matches or beats the mobile field on: dialog, sheet (several kinds), toast, snackbar, tabs, table, tree, kanban, chat, calendar, date/time/range fields, wheel picker, pin, tags, colour picker, signature, wizard, stepper, gauge, three charts, timeline, carousel, swipe actions, split view, navigation rail, markdown view, countdown, rating, avatar group, empty and error state.

### 5.4 Missing in `ui`, ranked for a 100-component package

Priority tiers use: how many of the nine frameworks ship it (from the matrix), how often it appears in blocks, how hard it is to fake today.

**P0: foundation (do first; everything else depends on them)**
1. Token set and theme object: tone x style x size, role + on-role pairs, soft container colours, radius base + three roles, 3 densities, dark flip, focus ring, motion tokens.
2. Text input, textarea, number input styled with label, helper, error, prefix/suffix (input group), clear and reveal buttons; floating-label option.
3. Select / picker field (single, multi, searchable) styled to match input.
4. Alert / inline message (4 tones, with action and dismiss); banner.
5. Button group, toggle button group, split button, loading state, close button.
6. Typography roles (heading, body, caption, overline, code, kbd) as a consistent scale.
7. Statistic / KPI tile with trend chip.
8. Settings row (leading, title, value, trailing) and grouped inset list section.
9. Status dot / lozenge / tag with tone.

**P1: high reuse across catalogues**
10. Description list (key-value).
11. Page header and large-title header with actions.
12. Radio card / selectable tile / checkbox card.
13. Segmented meter, sparkline, area chart, radial chart.
14. Command palette / search overlay.
15. Popconfirm-style anchored confirm and hover card (long-press card on touch).
16. Data table features: sort, select, sticky header, row actions, pagination footer.
17. Inline edit, password strength, mention, rich-text input (basic).
18. Notification centre / inbox item, activity feed item.
19. Image viewer, upload row with progress, drop zone.
20. Stat/price/testimonial/FAQ/feature blocks (section 4).

**P2: distinctive or long tail**
21. Speed dial, swap, dock, mega menu, menubar, anchor/scrollspy, back-to-top.
22. Diff / before-after compare, marquee, QR code, watermark, confetti, shimmer text, onboarding tour/spotlight.
23. Cascader, tree select, transfer list, org chart, heatmap, map placeholder, masonry, knob/dial.
24. Cart/checkout, product card, order tracker, auth block set, profile header.

**Honest caveat:** the "ui" column was derived from function names in API.txt. Whether each function already has the tone x style x size surface listed above was not audited here, so the first work item is a variant-coverage audit of the ~100 existing functions before building new ones.

## 6. Originality notes (for the plagiarism rule)

- We adopt *ideas and structure* that are common property of the field: the tone/style/size axes, role + on-role colour pairs, a 10-11 step ramp, a base-plus-multipliers radius, grouped settings rows, auth form anatomy.
- We do **not** copy: any palette values (generate ours in OKLCH from our own anchor hues), any class names or token names verbatim as a set, any block markup, any doc wording, any Material or Apple glyphs.
- Naming: use our own short words (`tone`, `look`, `size`, `solid/soft/line/ghost`) instead of any single framework's vocabulary; this also keeps suraes from looking like a copy of one system.
- Icons: draw from scratch on our own grid (24 px, 1.5-2 px stroke, round caps); do not trace Lucide, Feather, Material or SF symbols.
