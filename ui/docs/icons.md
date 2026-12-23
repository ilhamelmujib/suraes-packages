# Icons

![All the icons, line style](icons/sheet.png)

`ui.icon(name, size, color, label)` draws one of 336 icons of our own, in any colour. Every icon
is built from lines, arcs, circles, soft rectangles and béziers on a 24 by 24 grid, in one visual
language, and drawn by suraes (`src/icons.sur`, `iconprogram.sur`, `iconstroke.sur`; the drawings
are text in `src/icondata.sur`). No font and no file is read.

- **Styles.** Set `node.style` on the node `icon` returns to `"soft"` (the line over a light tint
  of its colour) or `"solid"` (filled, details cut out); the default is `"line"`.
  `examples/iconsheet.sur` shows all of them with a search box.
- **Names.** `iconNames()` lists our names (plain English, lowerCamelCase, the thing first:
  `arrowUpRight`, `fileCheck`). The old Material Symbols names that `ui` used to draw
  (`arrow_back`, `delete`, `visibility`, …) still work and name the same concepts
  (`src/iconalias.sur`); they are not in `iconNames()`. An unknown name draws a soft square with
  a dot, so that the mistake is seen.
- **Right to left.** Icons that point forward or back (`arrowBack`, `chevronForward`, `undo`,
  `login`; and the old `arrow_back`, `chevron_left`, …) are drawn mirrored in a layout from the
  right. The physical ones (`arrowLeft`, `chevronRight`) never turn.

## The design language

Rules the drawings follow, so that they look like one family:

1. **Grid.** 24 by 24; the live area is 2 to 22, so a stroke never touches the edge. Keylines: a
   circle 18 across (radius 9), a soft square 17 across, a portrait 14 by 17, a landscape 18
   by 13. Optical, not mathematical: a triangle or a play button is shifted to look centred.
2. **Stroke.** 1.5 units, round caps and round joins, no fills in the line style. The stroke is
   never thinner than a point on screen (below 16 points it grows to 1 point).
3. **Soft frame.** Every box has generous corners (radius 3 to 5 on a 17 to 18 unit box), made
   with a béziers that start further along the edge than a circle's would and lean closer to the
   corner, so that a corner is one swell and not an arc stuck on a line. A circle is a circle.
4. **Eased vertices.** A corner between two straight lines is never a point: the path leaves the
   first line 1.5 units early and rejoins the second late, bending through the old corner (the
   radius is a program option, `E`). Checks, chevrons, arrow heads and zig-zags are soft in the
   path itself, not only through the round join. This, with the soft frame, is what makes the set
   recognisable: at 48 points a check or an arrow head looks drawn with a soft pen.
5. **Detail.** Marks inside a shape (a dot, a short line, a plus) are 1.5 units from the contour
   at least and use the same stroke; a dot is a disc as wide as 1.4 strokes. Diagonals are at 45
   degrees, arrow heads have arms of 6 units, and parallel strokes are 3.5 units apart (centre to
   centre) at the least, so that 16 point icons keep a gap.
6. **Three styles from one drawing.** `soft` fills the shapes the drawing calls bodies with the
   colour at 16 % under the line. `solid` fills them, and what is inside a body (details drawn
   in the line style) is cut out of the fill, so that the same drawing reads filled. An icon
   without a body gets a stroke 1.3 times as thick in `solid`.
7. **Direction.** An icon that points forward or back (`arrowBack`, `chevronForward`, `undo`,
   `login`) is drawn mirrored when the layout is from the right (`ui.locale().rtl`). The
   physical ones (`arrowLeft`, `chevronRight`) never turn.

**Naming.** Plain English in lowerCamelCase, the thing first and the qualifier after it
(`arrowUpRight`, `fileCheck`, `cloudUpload`); an icon that is another one turned round or upside
down is an alias in the table (`rotateLeft` is `refresh` turned; `thumbDown` is `thumbUp` upside
down). A drawing is 336 names and 11 more that stand for another drawing.

## How it is drawn

An icon is a short program in `src/icondata.sur`, one line each:

```text
check M5 12.5l4.5 4.5L19 7.5
mail F R3 5.5 18 13 4 T M3.8 8.2l8.2 5.6 8.2-5.6 B X M5 8l7 5 7-5
undo ~ M4.5 9H15a4.5 0 1 0 9H9M8.5 4.5l-4 4.5 4 4.5
redo = undo |
```

The language is small: `M L H V C S Q A Z` and their lower-case (relative) forms as in SVG paths,
except that an arc is `A radius large sweep x y` (circular only); `O cx cy r` a circle; `R x y w h r`
a soft rectangle; `D x y` a dot of the stroke's size and `P x y r` a dot of radius `r`; `E r` sets
the radius corners are eased with (0 for sharp). A word before a shape says what it is for: `F` a
body (fills in `soft` and `solid`), `X` cut out in `solid`, `T` only in `line` and `soft`, `B` only in
`solid`. After the name, `~` turns the icon round in right-to-left layouts, `|` always, `^` turns it
upside down; `name = other` is the same drawing as another name (with those marks after it).
Inside a body, in `solid`, whatever is not a body is cut out by itself.

To make a polygon of it (`iconprogram`, `iconstroke`): the runs are read, curves cut into lines no
further than 0.015 units from the true curve, corners eased, mirrored, and each stroke turned into
one outline (round caps and joins, offset sides). All the loops of one drawing are oriented so
that they add up and joined into one polygon, which `ui.Pen.polygon` fills with exact coverage.
So an icon is a single fill, edges are anti-aliased to 1/255, and a colour with some opacity
does not show the overlaps. The polygons are kept for each name, style, weight and direction.

## Add an icon

1. Draw it on the grid with the rules above; write the program on one line in
   `src/icondata.sur` under the right category, in the table's naming rule.
2. Run `draw it, then open `examples/iconsheet.sur`` and look at it
   at 16, 24 and 48 points, light and dark, in all three styles (`... dark solid`).
3. Run the tests; names are checked for the rule, uniqueness, and the box.

## All the icons

**arrows** (37): `arrowLeft`, `arrowRight`, `arrowUp`, `arrowDown`, `arrowUpRight`, `arrowUpLeft`, `arrowDownRight`, `arrowDownLeft`, `arrowBack`, `arrowForward`, `chevronLeft`, `chevronRight`, `chevronUp`, `chevronDown`, `chevronBack`, `chevronForward`, `chevronsLeft`, `chevronsRight`, `chevronsUp`, `chevronsDown`, `firstPage`, `lastPage`, `swapHorizontal`, `swapVertical`, `refresh`, `rotateLeft`, `undo`, `redo`, `cornerDownLeft`, `cornerDownRight`, `cornerUpRight`, `cornerUpLeft`, `expand`, `collapse`, `moveAll`, `trendingUp`, `trendingDown`

**actions** (38): `plus`, `minus`, `close`, `check`, `checkDouble`, `edit`, `editSquare`, `trash`, `copy`, `paste`, `cut`, `save`, `download`, `upload`, `share`, `shareNodes`, `link`, `unlink`, `search`, `zoomIn`, `zoomOut`, `filter`, `filterFunnel`, `sortAscending`, `sortDescending`, `sortArrows`, `sliders`, `settings`, `send`, `reply`, `replyAll`, `forward`, `print`, `pin`, `eye`, `eyeOff`, `archive`, `inbox`

**status** (33): `heart`, `bell`, `lock`, `infoCircle`, `helpCircle`, `warning`, `alertCircle`, `alertOctagon`, `checkCircle`, `closeCircle`, `plusCircle`, `minusCircle`, `checkSquare`, `shield`, `shieldCheck`, `unlock`, `key`, `bellOff`, `flag`, `bookmark`, `star`, `thumbUp`, `thumbDown`, `sparkle`, `bolt`, `lightbulb`, `gift`, `trophy`, `target`, `award`, `smile`, `frown`, `meh`

**communication** (13): `mail`, `mailOpen`, `chat`, `chatDots`, `chats`, `phone`, `phoneIncoming`, `at`, `paperclip`, `megaphone`, `bellRing`, `rss`, `inboxIn`

**media** (24): `play`, `pause`, `stop`, `record`, `skipForward`, `skipBack`, `fastForward`, `rewind`, `playCircle`, `pauseCircle`, `shuffle`, `repeat`, `volume`, `volumeLow`, `volumeOff`, `music`, `mic`, `micOff`, `headphones`, `camera`, `image`, `video`, `clapperboard`, `radio`

**files** (23): `file`, `fileText`, `fileCode`, `fileImage`, `filePlus`, `fileMinus`, `fileCheck`, `fileSearch`, `fileDownload`, `fileUpload`, `fileLock`, `folder`, `folderOpen`, `folderPlus`, `clipboard`, `clipboardCheck`, `notebook`, `book`, `bookOpen`, `newspaper`, `library`, `bookmarks`, `clipboardList`

**people** (8): `user`, `userPlus`, `userMinus`, `userCheck`, `users`, `userCircle`, `idCard`, `accessibility`

**commerce** (17): `cart`, `bag`, `store`, `creditCard`, `wallet`, `tag`, `receipt`, `percent`, `coin`, `bank`, `package`, `truck`, `barcode`, `qrCode`, `calculator`, `basket`, `crown`

**devices** (21): `smartphone`, `tablet`, `laptop`, `monitor`, `tv`, `watch`, `keyboard`, `mouse`, `wifi`, `bluetooth`, `battery`, `batteryCharging`, `signal`, `power`, `plug`, `cpu`, `server`, `database`, `cloud`, `cloudUpload`, `cloudDownload`

**time** (10): `clock`, `alarm`, `timer`, `hourglass`, `calendar`, `calendarCheck`, `calendarPlus`, `calendarDays`, `history`, `sunrise`

**places** (13): `home`, `mapPin`, `compass`, `map`, `navigation`, `globe`, `building`, `car`, `plane`, `bus`, `bike`, `anchor`, `route`

**weather** (15): `sun`, `moon`, `cloudSun`, `rain`, `snow`, `wind`, `thermometer`, `droplet`, `umbrella`, `flame`, `leaf`, `mountain`, `tree`, `snowflake`, `sparkles`

**text** (18): `bold`, `italic`, `underline`, `strikethrough`, `alignLeft`, `alignCenter`, `alignRight`, `alignJustify`, `listBullets`, `listNumbers`, `heading`, `textType`, `quote`, `indent`, `outdent`, `pilcrow`, `textColor`, `languages`

**layout** (20): `grid`, `rows`, `columns`, `sidebar`, `sidebarRight`, `panelBottom`, `dashboard`, `table`, `window`, `menu`, `menuShort`, `moreHorizontal`, `moreVertical`, `grip`, `layers`, `square`, `circle`, `circleDot`, `toggleOn`, `toggleOff`

**data** (10): `barChart`, `lineChart`, `pieChart`, `areaChart`, `donut`, `activity`, `gauge`, `hash`, `sigma`, `scatter`

**dev** (11): `code`, `terminal`, `bug`, `gitBranch`, `gitCommit`, `gitMerge`, `gitPullRequest`, `braces`, `command`, `rocket`, `sync`

**account** (8): `login`, `logout`, `externalLink`, `fingerprint`, `scanQr`, `headset`, `briefcase`, `banknote`

**objects** (27): `palette`, `coffee`, `utensils`, `dumbbell`, `gamepad`, `pill`, `graduationCap`, `lifebuoy`, `ticket`, `hexagon`, `triangle`, `diamond`, `plusSquare`, `minusSquare`, `closeSquare`, `arrowCircleRight`, `arrowCircleLeft`, `arrowCircleUp`, `arrowCircleDown`, `userX`, `bellPlus`, `bookmarkCheck`, `shieldAlert`, `contrast`, `wifiOff`, `locate`, `verified`


![All the icons, solid style, dark](icons/sheet-solid-dark.png)

## Every drawing is original

Each icon here was constructed by us from geometry (lines, arcs, circles, soft rectangles,
béziers) on our own grid. No icon, path, SVG or font of any other set was copied, downloaded,
traced, converted or opened; the table of names is our own, not any set's name list.

**Prior art.** What informed the design is the *published guidelines* and the *name lists* of other
icon sets, as general knowledge (no file of any set was opened), to learn what coverage a good set
has and which principles good sets follow: Material Symbols'
(keylines, a variable weight), Apple's SF Symbols' (weights that match text,
mirroring of directional symbols), Feather's and Lucide's (a plain stroke on a 24 grid with round
caps), Heroicons', Phosphor's and Tabler's (several weights and a filled variant). The drawings
themselves were not looked at while drawing; where two sets draw the same everyday thing (a
magnifier is a circle and a handle) the geometry is the obvious one, not a copy.
