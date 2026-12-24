#!/usr/bin/env python3
"""Renames what an app takes from `pkg.ui` to the names `pkg.ui` has since 24 December 2026
(ui/docs/names.md has every old and new name).

    python3 ui/tools/rename/pascal.py --dry-run path/to/app     show what would change
    python3 ui/tools/rename/pascal.py path/to/app               change the files in place

It reads every .sur file under the folders (and the files) given and:

  - renames a function that returns a Node to PascalCase (`column(` is `Column(`), by the name
    it is imported with (`import pkg.ui.{column}`), and through the module (`ui.column(`);
  - gives the 22 building blocks of `ui` that a styled component shares a word with the name that
    says what they are (`ui.button` is `ui.PlainButton`, `ui.hero` is `ui.SharedElement`,
    `ui.shortcut` is `ui.KeyShortcut`; the full list is in docs/names.md), `ui.tabs` is
    `ui.tabScreens` and `ui.navigator` is `ui.navigatorFrom`;
  - renames the types `Text` and `Image` of `pkg.ui` to `TextEngine` and `ImageData`;
  - moves what was imported from `pkg.ui.components`, `pkg.ui.kit` and `pkg.ui.parts.*` to
    `pkg.ui` (also the theme and tokens: `theme.choose(` is `chooseTheme(`), and turns the old lowerCamel names of the components (`components.button(`) into
    their PascalCase ones; `look=` in a component's call into `style=`; the form types
    `SignIn`, `SignUp`, `CartLine` into `SignInForm`, `SignUpForm`, `CartItem`;
  - renames the width classes `narrow medium wide extraWide ultraWide` to `sm md lg xl xxl` in
    the named arguments of `byWidth(` and in comparisons with `widthClass(`.

It never touches a name after a dot (`pen.text(`), a named argument (`icon=`), the inside of a
string, or a function the file defines itself. What it cannot do is in docs/names.md; the compiler
finds the rest: build the app and read the first errors.
"""
import argparse
import re
import sys
from pathlib import Path

UI = {
    "column": "Column", "row": "Row", "animateChanges": "AnimateChanges", "clip": "Clip",
    "blurred": "Blurred", "frosted": "Frosted", "wrap": "Wrap", "grid": "Grid", "stack": "Stack",
    "safeArea": "SafeArea", "align": "Align", "center": "Center", "sized": "Sized", "aspect": "Aspect",
    "fit": "Fit", "positioned": "Positioned", "fab": "Fab", "divider": "PlainDivider",
    "card": "Card", "badge": "CountBadge", "progress": "Progress", "avatar": "PlainAvatar",
    "scroll": "Scroll", "list": "ListView", "lazyGrid": "LazyGrid", "hlist": "Hlist", "adaptive": "Adaptive",
    "forSpace": "ForSpace", "twoPane": "TwoPane", "navigationFrame": "NavigationFrame",
    "interceptBack": "InterceptBack", "onLifecycle": "OnLifecycle", "text": "Text", "transform": "Transform",
    "appear": "Appear", "opacity": "Opacity", "button": "PlainButton", "listItem": "ListItem",
    "field": "Field", "checkbox": "PlainCheckbox", "toggle": "Toggle", "radio": "PlainRadio",
    "radioGroup": "PlainRadioGroup", "segmented": "PlainSegmented", "stepper": "Stepper",
    "chip": "PlainChip", "stars": "Stars", "rating": "Rating", "pinField": "PinField",
    "tagsField": "TagsField", "calendar": "Calendar", "timeline": "Timeline", "treeView": "TreeView",
    "pagination": "PlainPagination", "breadcrumbs": "Breadcrumbs", "avatarGroup": "AvatarGroup",
    "countdown": "PlainCountdown", "chatView": "ChatView", "chatComposer": "ChatComposer",
    "kanban": "Kanban", "signaturePad": "SignaturePad", "slider": "Slider", "rangeSlider": "RangeSlider",
    "dropdown": "PlainDropdown", "menuButton": "MenuButton", "contextMenu": "ContextMenu",
    "tooltip": "PlainTooltip", "actionSheet": "ActionSheet", "snackbar": "Snackbar", "link": "Link",
    "dateField": "DateField", "dateRangeField": "DateRangeField", "timeField": "TimeField",
    "searchBar": "SearchBar", "autocomplete": "Autocomplete", "expandable": "Expandable",
    "emptyState": "PlainEmptyState", "errorState": "ErrorState", "skeleton": "Skeleton",
    "skeletonItem": "SkeletonItem", "section": "RowGroup", "form": "Form", "formField": "PlainFormField",
    "spinner": "Spinner", "icon": "Icon", "iconButton": "PlainIconButton", "tabBar": "TabBar",
    "spacer": "Spacer", "hscroll": "Hscroll", "pressable": "Pressable", "swipeable": "Swipeable",
    "swipeActions": "SwipeActions", "draggable": "Draggable", "dragSource": "DragSource",
    "dropTarget": "DropTarget", "shortcut": "KeyShortcut", "hoverable": "Hoverable", "pointer": "Pointer",
    "image": "Image", "video": "Video", "mediaGrid": "MediaGrid", "cameraPreview": "CameraPreview",
    "appBar": "AppBar", "pages": "Pages", "verticalPages": "VerticalPages", "pageDots": "PageDots",
    "carousel": "Carousel", "wheelPicker": "WheelPicker", "stickyHeader": "StickyHeader",
    "largeTitleScreen": "LargeTitleScreen", "reorderableList": "ReorderableList", "pinchable": "Pinchable",
    "zoomable": "Zoomable", "tapArea": "TapArea", "hero": "SharedElement", "drawing": "Drawing",
    "lineChart": "PlainLineChart", "barChart": "PlainBarChart", "pieChart": "PieChart",
    "gauge": "Gauge", "colorPicker": "ColorPicker", "colorMixer": "ColorMixer", "richText": "RichText",
    "selectableText": "SelectableText", "table": "Table", "markdownView": "MarkdownView",
    "shareButton": "ShareButton", "splitView": "SplitView", "navigationRail": "NavigationRail",
    "drawer": "Drawer", "drawerSwipe": "DrawerSwipe", "fullScreenSheet": "FullScreenSheet",
    "holdPicker": "HoldPicker", "popover": "PlainPopover", "wizard": "Wizard", "dialog": "Dialog",
    "sheet": "Sheet", "tabs": "tabScreens", "navigator": "navigatorFrom",
}

COMPONENTS = [
    "SignIn", "SignUp", "ForgotPassword", "VerifyCode", "SettingRow", "SettingsGroup",
    "ProfileHeader", "NotificationItem", "ChatRow", "Comment", "CommentThread", "ActivityFeed",
    "Button", "IconButton", "ButtonGroup", "SplitButton", "ToggleButton", "FloatingAction",
    "Chip", "DashboardCard", "LineChart", "BarChart", "Agenda", "FileList", "CommandPalette",
    "OnboardingPage", "Onboarding", "ErrorPage", "ConsentBar", "MediaCard", "ArticleCard",
    "Board", "ProductCard", "ProductGrid", "CartLine", "OrderSummary", "CartSummary", "OrderStatus",
    "Invoice", "Heading", "Paragraph", "Overline", "Caption", "Badge", "Dot", "Counter",
    "Tag", "Kbd", "Shortcut", "Avatar", "AvatarStack", "ProgressBar", "ProgressRing", "ProgressSteps",
    "Stat", "Countdown", "Panel", "Divider", "ListGroup", "Item", "Facts", "CodeBlock",
    "Quote", "Diff", "SkeletonText", "SkeletonRow", "SkeletonCard", "EmptyState", "Indicator",
    "Swap", "MediaObject", "Alert", "Banner", "Callout", "InlineMessage", "Notification",
    "Snack", "Loader", "Typing", "FormField", "Input", "Textarea", "SearchField", "PasswordField",
    "Dropdown", "Combobox", "Checkbox", "Radio", "RadioGroup", "SwitchRow", "ChoiceCard",
    "Segmented", "RangeField", "Quantity", "OtpField", "Swatches", "DropZone", "FormSection",
    "FormActions", "ValidationSummary", "Vstack", "Hstack", "Cluster", "GridOf", "FitGrid",
    "Start", "End", "Centered", "Container", "Responsive", "SidebarLayout", "MasterDetail",
    "Page", "Section", "Equal", "Gap", "Hero", "FeatureItem", "FeatureGrid", "PricingCard",
    "PricingTable", "StatsRow", "Testimonial", "Faq", "Cta", "TeamGrid", "LogoStrip", "Tabs",
    "Breadcrumb", "Pagination", "Steps", "Navbar", "BottomNav", "Sidebar", "Toolbar", "PageHeader",
    "SectionHeader", "Menu", "Collapse", "Accordion", "Modal", "Confirm", "BottomSheet",
    "SideDrawer", "Tooltip", "Popover",
]

# Types of pkg.ui that gave their name to a function.
TYPES = {"Text": "TextEngine", "Image": "ImageData"}

# Old names of the form values of the components (before 24 December 2026): they were the names of
# the types, while the lowerCamel `signIn` was the part; now the part is SignIn.
LEGACY_TYPES = {"SignIn": "SignInForm", "SignUp": "SignUpForm", "CartLine": "CartItem"}

# Width classes before sm, md, lg, xl, xxl.
WIDTH = {"narrow": "sm", "medium": "md", "wide": "lg", "extraWide": "xl", "ultraWide": "xxl"}

# module paths whose names are the ones of `pkg.ui` (the building blocks)
UI_PATHS = {"pkg.ui", "pkg.ui.lib", "pkg.ui.foundation"}
# module paths whose names were the components (now in `pkg.ui` too)
COMP_PATHS = {"pkg.ui.components", "pkg.ui.kit"}
COMP_PREFIXES = ("pkg.ui.parts.", "pkg.ui.components.", "pkg.ui.kit.")
NOT_PARTS = {"theme", "tokens", "showcase", "base", "glyph", "color"}

LEGACY_COMP = {c[0].lower() + c[1:]: c for c in COMPONENTS}
# the labelled slider was `range`: `Range` is a type of the language, so the part is `RangeField`
LEGACY_COMP["range"] = "RangeField"
LEGACY_COMP.pop("rangeField", None)
# written the same in both spellings: a function that answers, not a part
for _k in list(LEGACY_COMP):
    if _k == LEGACY_COMP[_k]:
        del LEGACY_COMP[_k]

# the theme and the tokens were reached through their modules (`components.theme.choose`); they are
# plain functions and constants of `pkg.ui` now
THEME_FNS = {"names": "themeNames", "choose": "chooseTheme", "use": "useTheme", "now": "currentTheme",
             "fromAccent": "themeFromAccent", "make": "makeTheme", "reset": "resetTheme"}
TOKEN_NAMES = {"space": "spacePoints", "TOUCH": "TOUCH_SIZE", "READING": "READING_WIDTH",
               "FORM": "FORM_WIDTH", "BAND": "BAND_WIDTH"}
# the components' own showcase moved with the parts
SHOWCASE_PATHS = {"pkg.ui.components.showcase", "pkg.ui.kit.showcase"}

# names that are plain English words: in comments and documents, a name in backticks is only
# renamed when it is not one of these (they are listed for a person to look at)
AMBIGUOUS = {"text", "image", "list", "link", "form", "field", "table", "icon", "video", "grid",
             "stack", "section", "button", "card", "row", "column", "center", "fit", "progress", "tabs",
             "align", "scroll", "sized", "badge", "avatar", "divider", "dialog", "sheet", "drawer",
             "wrap", "clip", "toggle", "slider", "rating", "stars", "pages", "radio", "chip", "hero",
             "shortcut", "popover", "tooltip", "dropdown", "segmented", "checkbox", "spinner",
             "skeleton", "stepper", "timeline", "calendar", "gauge", "kanban", "navigator", "opacity",
             "transform", "appear", "pointer", "spacer", "wizard", "pagination", "countdown"}


# ------------------------------------------------------------------------------------ scanning

def scan(s):
    """Returns (mask, comments): `mask` is `s` with the inside of strings and comments blanked
    (same length, newlines kept; the code in a string's {…} stays); `comments` are the (start,
    end) of each comment."""
    out = list(s)
    n = len(s)
    comments = []

    def blank(a, b):
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "

    def string(i):
        i += 1
        while i < n:
            c = s[i]
            if c == "\\":
                blank(i, i + 2)
                i += 2
                continue
            if c == '"':
                return i + 1
            if c == "{":
                i = code(i + 1, True) + 1
                continue
            if c == "\n":
                return i
            blank(i, i + 1)
            i += 1
        return i

    def code(i, until_brace):
        depth = 0
        while i < n:
            c = s[i]
            if c == "/" and s.startswith("//", i):
                j = s.find("\n", i)
                j = n if j < 0 else j
                comments.append((i, j))
                blank(i, j)
                i = j
                continue
            if c == '"':
                if s.startswith('"""', i):
                    j = s.find('"""', i + 3)
                    j = n if j < 0 else j + 3
                    blank(i + 3, j - 3)
                    i = j
                    continue
                i = string(i)
                continue
            if c == "{":
                depth += 1
            elif c == "}":
                if until_brace and depth == 0:
                    return i
                depth -= 1
            i += 1
        return i

    code(0, False)
    return "".join(out), comments


def match_paren(m, i):
    """Index of the `)` that closes the `(` at m[i], or -1."""
    d = 0
    for k in range(i, len(m)):
        if m[k] in "([{":
            d += 1
        elif m[k] in ")]}":
            d -= 1
            if d == 0:
                return k
    return -1


# ------------------------------------------------------------------------------------ the rename

IMPORT = re.compile(r"^([ \t]*)import[ \t]+([\w.]+?)(?:\.\{([^}]*)\}|(\.\*))?(?:[ \t]+as[ \t]+(\w+))?[ \t]*$", re.M)


class Ctx:
    """What one file imports from ui."""

    def __init__(self, args):
        self.args = args
        self.ui_alias = set()      # module aliases that mean pkg.ui
        self.comp_alias = set()    # module aliases that meant the components
        self.ui_bare = set()       # names imported from pkg.ui one by one
        self.comp_bare = set()
        self.ui_star = False
        self.comp_star = False


def new_name(old):
    return UI.get(old, old)


def transform(text, args, is_md=False):
    """Returns the file as it is after the rename, and a list of notes for a person."""
    notes = []
    if is_md:
        mask, comments = text, [(0, len(text))]
    elif args.raw:
        mask, comments = text, []
    else:
        mask, comments = scan(text)
    internal = set(args.internal.split(",")) if args.internal else set()
    selfmode = args.self_module
    c = Ctx(args)

    def type_pos_uses(tn):
        """Where `tn` is written as a type (after `:`, `->`, `[`, `<` or `,`, no call)."""
        body = IMPORT.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), mask)
        return [mm for mm in re.finditer(r"(?<![\w.\"])" + tn + r"\b(?!\s*\()", body)
                if re.search(r"(?:[:\[<,]|->)[ \t]*$", body[max(0, mm.start() - 6):mm.start()])]

    def type_is_old(name, lst):
        """`Text` and `Image` were types of pkg.ui before they were functions: the name in an
        import list is the type when the file writes it as one, or imports the old function."""
        if name not in TYPES:
            return False
        if selfmode:
            return True
        old_fn = name[0].lower() + name[1:]
        return old_fn in [x.split(" as ")[0].strip() for x in lst] or bool(type_pos_uses(name))

    # ---- imports
    wanted = []        # (start, end, replacement) edits
    theme_alias, tokens_alias, extra_lines = set(), set(), []
    comp_names_to_ui = []
    import_lines = []
    for m in IMPORT.finditer(mask):
        path = m.group(2)
        names = m.group(3)
        star = bool(m.group(4))
        alias = m.group(5)
        mod = path
        if names is not None or star:
            kind_path = path
        else:
            kind_path = path
        is_ui = kind_path in UI_PATHS or kind_path in internal
        is_comp = kind_path in COMP_PATHS or any(kind_path.startswith(pf) and kind_path[len(pf):].split(".")[0] not in NOT_PARTS for pf in COMP_PREFIXES) or (
            "components" in internal and kind_path == "components")
        if names is None and not star:
            # `import pkg.ui` / `import lib as ui`
            a = alias or path.split(".")[-1]
            mt = re.match(r"pkg\.ui\.(?:components|kit|parts)\.(theme|tokens)$", path)
            if mt:
                (theme_alias if mt.group(1) == "theme" else tokens_alias).add(a)
                wanted.append((m.start(), m.end(), "\0DELETE"))
                if not c.ui_alias:
                    extra_lines.append("import " + args.ui_path)
                    c.ui_alias.add(args.ui_path.split(".")[-1])
                continue
            if re.match(r"pkg\.ui\.(?:components|kit)\.(?:base|glyph|color)$", path):
                notes.append(("import", path))
            if path in SHOWCASE_PATHS:
                wanted.append((m.start(), m.end(), m.group(1) + "import pkg.ui.parts.showcase" + (" as " + alias if alias else "")))
                continue
            if is_ui:
                c.ui_alias.add(a)
            elif is_comp:
                c.comp_alias.add(a)
                wanted.append((m.start(), m.end(), "\0DELETE"))
                if not c.ui_alias:
                    extra_lines.append("import " + args.ui_path)
                    c.ui_alias.add(args.ui_path.split(".")[-1])
            continue
        if is_ui:
            lst = [x.strip() for x in names.split(",")] if names is not None else None
            if star:
                c.ui_star = True
            else:
                for x in lst:
                    if x:
                        c.ui_bare.add(x.split(" as ")[0].strip())
                if True:
                    new = []
                    for x in lst:
                        if not x:
                            continue
                        base, _, al = x.partition(" as ")
                        nb = TYPES.get(base, base) if type_is_old(base, lst) else new_name(base)
                        new.append(nb + (" as " + al.strip() if al else ""))
                    rep = m.group(1) + "import " + path + ".{" + ", ".join(new) + "}"
                    if rep != m.group(0):
                        wanted.append((m.start(), m.end(), rep))
        elif is_comp:
            if star:
                c.comp_star = True
            else:
                lst = [x.strip() for x in names.split(",") if x.strip()]
                for x in lst:
                    base = x.split(" as ")[0].strip()
                    c.comp_bare.add(base)
                    comp_names_to_ui.append(x)
                # the line itself is rewritten below
            import_lines.append((m, is_comp, star))
    # SignIn, SignUp and CartLine were the types of the forms' values, and signIn, signUp and
    # cartLine the parts, until 24 December 2026; the name of the type is only taken for the old
    # one when the file also names the part the old way
    legacy_types = set()
    for tn in LEGACY_TYPES:
        low = tn[0].lower() + tn[1:]
        if (tn in c.comp_bare or c.comp_star) and (low in c.comp_bare or c.comp_star and re.search(r"(?<![\w.])(?:\w+\.)?" + low + r"\(", mask)):
            legacy_types.add(tn)
    # imports of components move to pkg.ui
    ui_path = args.ui_path
    moved = []
    for m, is_comp, star in import_lines:
        if m.group(3) is not None:
            names_out = []
            for x in [y.strip() for y in m.group(3).split(",") if y.strip()]:
                base, _, al = x.partition(" as ")
                nb = LEGACY_TYPES[base] if base in legacy_types else LEGACY_COMP.get(base, base)
                names_out.append(nb + (" as " + al.strip() if al else ""))
            moved.append((m, names_out))
        else:
            moved.append((m, None))

    has_ui_module_import = bool(c.ui_alias)
    # merge
    ui_list_line = None
    for m in IMPORT.finditer(mask):
        if m.group(2) in UI_PATHS and m.group(3) is not None and m.group(2) == ui_path:
            ui_list_line = m
            break
    edits = list(wanted)
    extra_names = []
    for m, names_out in moved:
        if m.group(3) is not None:
            extra_names += names_out
            edits = [e for e in edits if e[0] != m.start()]
            edits.append((m.start(), m.end(), "\0DELETE"))
        elif m.group(4):
            edits = [e for e in edits if e[0] != m.start()]
            edits.append((m.start(), m.end(), m.group(1) + "import " + ui_path + ".*"))
            has_ui_module_import = has_ui_module_import
        else:
            edits = [e for e in edits if e[0] != m.start()]
            edits.append((m.start(), m.end(), "\0DELETE"))
            if not c.ui_alias:
                extra_lines.append("import " + ui_path)
                c.ui_alias.add(ui_path.split(".")[-1])
    if extra_names:
        extra_names = [x for i, x in enumerate(extra_names) if x not in extra_names[:i]]
        if ui_list_line is not None:
            cur = [y.strip() for y in ui_list_line.group(3).split(",") if y.strip()]
            cur = [TYPES.get(y, y) if type_is_old(y, cur) else new_name(y) for y in cur]
            merged = cur + [x for x in extra_names if x not in cur]
            edits = [e for e in edits if e[0] != ui_list_line.start()]
            edits.append((ui_list_line.start(), ui_list_line.end(),
                          ui_list_line.group(1) + "import " + ui_path + ".{" + ", ".join(merged) + "}"))
        else:
            extra_lines.append("import " + ui_path + ".{" + ", ".join(extra_names) + "}")
        if not c.ui_alias and not any(e[2] == "\0DELETE" for e in edits if False):
            pass
    ui_alias_all = set(c.ui_alias)
    comp_alias_all = set(c.comp_alias)

    # ---- bare and qualified names in code
    defined = set(re.findall(r"(?<![\w.])fun[ \t]+(\w+)", mask)) if not selfmode else set()
    ui_names = set(UI)
    bare_ui = set(ui_names) if (c.ui_star or selfmode) else (c.ui_bare & ui_names)
    bare_ui -= defined
    comp_legacy_bare = set()
    if c.comp_star:
        comp_legacy_bare = set(LEGACY_COMP)
    else:
        comp_legacy_bare = c.comp_bare & set(LEGACY_COMP)
    comp_legacy_bare -= bare_ui
    comp_legacy_bare -= defined

    def code_edits(mk, base=0):
        es = []
        # qualified calls and types: ui.name
        for a in ui_alias_all:
            for mm in re.finditer(r"(?<![\w.])" + re.escape(a) + r"\.(\w+)\b", mk):
                nm = mm.group(1)
                nw = None
                if nm in UI:
                    nw = UI[nm]
                elif nm in TYPES and (selfmode or (re.search(r"(?:[:\[<,]|->)[ \t]*$", mk[max(0, mm.start() - 6):mm.start()]) and not mk[mm.end():].lstrip(" \t").startswith("("))):
                    nw = TYPES[nm]
                if nw and nw != nm:
                    es.append((base + mm.start(1), base + mm.end(1), nw))
        for a in comp_alias_all:
            for mm in re.finditer(r"(?<![\w.])" + re.escape(a) + r"\.(\w+)\b", mk):
                nm = mm.group(1)
                nw = LEGACY_COMP.get(nm, nm)
                if nm in LEGACY_COMP or nm in COMPONENTS or True:
                    # `components.x` is `ui.X`: the module name goes, the name is the part's
                    pass
                es.append((base + mm.start(), base + mm.end(), (sorted(ui_alias_all or {"ui"})[0]) + "." + nw))
        for al, table in [(a, THEME_FNS) for a in theme_alias] + [(a, TOKEN_NAMES) for a in tokens_alias]:
            for mm in re.finditer(r"(?<![\w.])" + re.escape(al) + r"\.(\w+)\b", mk):
                if mm.group(1) in table:
                    es.append((base + mm.start(), base + mm.end(), (sorted(ui_alias_all or {"ui"})[0]) + "." + table[mm.group(1)]))
        # bare calls
        if bare_ui:
            pat = r"(?<![\w.])(" + "|".join(sorted(map(re.escape, bare_ui), key=len, reverse=True)) + r")(?=[ \t]*\()"
            for mm in re.finditer(pat, mk):
                nm = mm.group(1)
                # a definition of its own: `fun name(`
                pre = mk[max(0, mm.start() - 8):mm.start()]
                if re.search(r"fun[ \t]+$", pre):
                    if selfmode:
                        es.append((base + mm.start(), base + mm.end(), UI[nm]))
                    continue
                es.append((base + mm.start(), base + mm.end(), UI[nm]))
        if comp_legacy_bare:
            pat = r"(?<![\w.])(" + "|".join(sorted(map(re.escape, comp_legacy_bare), key=len, reverse=True)) + r")(?=[ \t]*\()"
            for mm in re.finditer(pat, mk):
                es.append((base + mm.start(), base + mm.end(), LEGACY_COMP[mm.group(1)]))
        # types written bare
        tnames = set()
        if selfmode:
            tnames = set(TYPES)
        else:
            tnames = set(TYPES) & c.ui_bare
        if c.ui_star:
            # `import pkg.ui.*`: only where a type is written (after `:`, `->`, `[`, `<` or `,`)
            for tn in TYPES:
                for mm in re.finditer(r"(?<![\w.\"])" + tn + r"\b(?!\s*\()", mk):
                    if re.search(r"(?:[:\[<,]|->)[ \t]*$", mk[max(0, mm.start() - 6):mm.start()]):
                        es.append((base + mm.start(), base + mm.end(), TYPES[tn]))
        for tn in tnames:
            for mm in re.finditer(r"(?<![\w.\"])" + tn + r"\b", mk):
                if mk[max(0, mm.start() - 4):mm.start()].endswith("fun "):
                    continue
                if mk[mm.end():].lstrip(" \t").startswith("("):
                    continue
                if not selfmode and not re.search(r"(?:[:\[<,]|->)[ \t]*$", mk[max(0, mm.start() - 6):mm.start()]):
                    continue
                es.append((base + mm.start(), base + mm.end(), TYPES[tn]))
        # legacy form types
        lt = legacy_types
        for tn in lt:
            for mm in re.finditer(r"(?<![\w.\"])" + tn + r"\b", mk):
                after = mk[mm.end():mm.end() + 1]
                before = mk[max(0, mm.start() - 3):mm.start()]
                if after == "(":
                    # a part is called with a value; the type is made from named fields only
                    close = match_paren(mk, mm.end())
                    inner = mk[mm.end() + 1:close] if close > 0 else ""
                    if inner.strip() and not re.match(r"\s*\w+\s*=[^=]", inner):
                        continue
                    if not inner.strip():
                        continue
                    es.append((base + mm.start(), base + mm.end(), LEGACY_TYPES[tn]))
                else:
                    if re.search(r"[:\[<,>]\s*$|->\s*$", mk[max(0, mm.start() - 6):mm.start()]):
                        es.append((base + mm.start(), base + mm.end(), LEGACY_TYPES[tn]))
        return es

    code_mask = IMPORT.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), mask)
    ces = [] if is_md else code_edits(code_mask)

    # look= and width classes
    comp_call_names = set(COMPONENTS) | set(LEGACY_COMP)
    for mm in re.finditer(r"(?<![\w])((?:\w+\.)?)(\w+)\(", mask):
        nm = mm.group(2)
        q = mm.group(1)[:-1] if mm.group(1) else ""
        if nm not in comp_call_names:
            continue
        if q and q not in comp_alias_all and q not in ui_alias_all:
            continue
        if q in comp_alias_all:
            pass
        elif nm not in COMPONENTS and not (not q and nm in comp_legacy_bare):
            continue
        close = match_paren(mask, mm.end() - 1)
        if close < 0:
            continue
        inner = mask[mm.end():close]
        d = 0
        for k, ch in enumerate(inner):
            if ch in "([{":
                d += 1
            elif ch in ")]}":
                d -= 1
            elif d == 0 and ch == "l" and inner.startswith("look", k):
                if (k == 0 or not (inner[k - 1].isalnum() or inner[k - 1] in "_.")) and re.match(r"look[ \t]*=(?!=)", inner[k:]):
                    ces.append((mm.end() + k, mm.end() + k + 4, "style"))
    # byWidth named arguments and widthClass comparisons
    wnames = "|".join(WIDTH)
    for mm in re.finditer(r"(?<![\w])(?:(?:" + "|".join(map(re.escape, ui_alias_all or {"ui"})) + r")\.)?byWidth\(", mask):
        close = match_paren(mask, mm.end() - 1)
        if close < 0:
            continue
        inner = mask[mm.end():close]
        d = 0
        for k, ch in enumerate(inner):
            if ch in "([{":
                d += 1
            elif ch in ")]}":
                d -= 1
            elif d == 0 and ch.isalpha() and (k == 0 or not (inner[k - 1].isalnum() or inner[k - 1] in "_.")):
                w = re.match(r"(" + wnames + r")[ \t]*=(?!=)", inner[k:])
                if w:
                    ces.append((mm.end() + k, mm.end() + k + len(w.group(1)), WIDTH[w.group(1)]))
    # strings compared with a width class: they are blanked in the mask, so look at the text
    vars_ = set(re.findall(r"(?:let|var)[ \t]+(\w+)[ \t]*(?::[^=]+)?=[ \t]*(?:\w+\.)?widthClass\(", mask))
    for mm in re.finditer(r"(?:(?:\w+\.)?widthClass\([^)]*\)" + (r"|\b(?:" + "|".join(vars_) + r")\b" if vars_ else "") + r")[ \t]*(?:==|!=)[ \t]*\"(" + wnames + r")\"", text):
        ces.append((mm.start(1), mm.end(1), WIDTH[mm.group(1)]))

    # ---- comments (and everything of a markdown file)
    cedits = []
    if not args.no_comments:
        for a, b in comments:
            seg = text[a:b]
            cedits += comment_edits(seg, a, ui_alias_all | {"ui"} | ({"lib"} if "lib" in internal else set()) | comp_alias_all | {"components"}, selfmode, notes, is_md)

    all_edits = edits + [(s, e, r) for s, e, r in ces] + cedits
    # drop duplicates and overlaps (keep the first)
    all_edits.sort(key=lambda x: (x[0], -x[1]))
    final = []
    last = -1
    for e in all_edits:
        if e[0] < last:
            continue
        final.append(e)
        last = e[1]
    out = text
    for s, e, r in reversed(final):
        if r == "\0DELETE":
            # take the line break with it
            if out[e:e + 1] == "\n":
                e += 1
            out = out[:s] + out[e:]
        else:
            out = out[:s] + r + out[e:]
    if extra_lines:
        # after the last import, else at the top
        ims = list(IMPORT.finditer(out))
        if ims:
            pos = ims[-1].end()
            out = out[:pos] + "\n" + "\n".join(extra_lines) + out[pos:]
        else:
            out = "\n".join(extra_lines) + "\n" + out
    return out, notes


def comment_edits(seg, base, aliases, selfmode, notes, is_md):
    """Renames in a comment: `ui.name`, a call `name(`, and a name in backticks that is not a
    plain English word."""
    es = []
    for a in aliases:
        for mm in re.finditer(r"(?<![\w.])" + re.escape(a) + r"\.(\w+)\b", seg):
            nm = mm.group(1)
            nw = UI.get(nm)
            if a in ("components", "kit"):
                continue
            if nw and nw != nm:
                es.append((base + mm.start(1), base + mm.end(1), nw))
    # bare calls: name( not after a dot or a word
    pat = r"(?<![\w.])(" + "|".join(sorted(map(re.escape, UI), key=len, reverse=True)) + r")(?=\()"
    for mm in re.finditer(pat, seg):
        es.append((base + mm.start(), base + mm.end(), UI[mm.group(1)]))
    # `name` in backticks, and `name(…)`
    for mm in re.finditer(r"`(" + "|".join(sorted(map(re.escape, UI), key=len, reverse=True)) + r")`", seg):
        nm = mm.group(1)
        if nm in AMBIGUOUS:
            notes.append(("backticked", nm))
            continue
        es.append((base + mm.start(1), base + mm.end(1), UI[nm]))
    return es


# ------------------------------------------------------------------------------------ driver

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="folders or files (.sur, and .md with --md)")
    ap.add_argument("--dry-run", action="store_true", help="print what would change, write nothing")
    ap.add_argument("--md", action="store_true", help="also rename in the code and the words of .md files")
    ap.add_argument("--internal", default="", help="module names that are pkg.ui inside this package, e.g. lib,components")
    ap.add_argument("--self-module", action="store_true", help="the files are pkg.ui itself: every bare name is one of ui's")
    ap.add_argument("--raw", action="store_true", help="treat strings as code too")
    ap.add_argument("--no-comments", action="store_true")
    ap.add_argument("--ui-path", default="pkg.ui", help="how the new import is written (default pkg.ui)")
    args = ap.parse_args()
    changed = 0
    for p in args.paths:
        files = []
        pp = Path(p)
        if pp.is_dir():
            for f in sorted(pp.rglob("*")):
                if f.suffix == ".sur" or (args.md and f.suffix == ".md"):
                    if any(part in ("build", ".git", "node_modules") for part in f.parts):
                        continue
                    files.append(f)
        else:
            files.append(pp)
        for f in files:
            old = f.read_text()
            new, notes = transform(old, args, f.suffix == ".md")
            if new != old:
                changed += 1
                if args.dry_run:
                    import difflib
                    diff = list(difflib.unified_diff(old.split("\n"), new.split("\n"), str(f), str(f), lineterm="", n=0))
                    print("\n".join(diff[:400]))
                else:
                    f.write_text(new)
                    print("changed", f)
            for n in sorted(set(notes)):
                if n[0] == "import":
                    print(f"{f}: `import {n[1]}` is not a door of pkg.ui: its names are not renamed (see docs/names.md)")
                else:
                    print(f"{f}: look at `{n[1]}` in a comment (also an English word)")
    print(f"{changed} file(s) {'would change' if args.dry_run else 'changed'}")


if __name__ == "__main__":
    main()
