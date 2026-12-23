#!/usr/bin/env python3
"""Writes an app of many screens, to measure what a large app costs to build.

    python3 make.py FOLDER [SCREENS]        (200: about 50,000 lines)

Each screen is a feature of its own, laid out as `examples/voice-feed` is: `model` (types, the
form's rules, the calls), `store` (state, intents, `reduce`), `screen` (the list and the form).
The fields of the features differ in number, name and type, so the compiler finds no two alike.
"""
import os
import sys

NOUNS = ["order", "invoice", "client", "product", "visit", "ticket", "report", "payment", "shift", "asset",
         "contract", "course", "lesson", "patient", "recipe", "route", "vehicle", "parcel", "event", "survey"]
FIELDS = [("title", "String"), ("amount", "Int"), ("price", "Double"), ("isOpen", "Bool"), ("email", "String"),
          ("city", "String"), ("quantity", "Int"), ("weight", "Double"), ("isPaid", "Bool"), ("phone", "String"),
          ("note", "String"), ("floor", "Int"), ("rating", "Double"), ("isNew", "Bool"), ("owner", "String"),
          ("score", "Int"), ("length", "Double"), ("isShared", "Bool"), ("street", "String"), ("level", "Int")]
ZERO = {"String": '""', "Int": "0", "Double": "0.0", "Bool": "false"}


def feature(i):
    noun = NOUNS[i % len(NOUNS)]
    name = noun.capitalize() + "%03d" % i
    n = 3 + i % 4
    fields = [FIELDS[(i * 3 + k * 7) % len(FIELDS)] for k in range(n)]
    # one text field is always there: the row's title
    if not any(t == "String" for _, t in fields):
        fields[0] = FIELDS[0]
    return noun, name, fields


def model(i):
    noun, name, fields = feature(i)
    head = next(f for f, t in fields if t == "String")
    numbers = [f for f, t in fields if t in ("Int", "Double")]
    flags = [f for f, t in fields if t == "Bool"]
    o = [f"//! The {noun}s of screen {i}: what they are, the rules of the form, and the calls.", "import std.json", "import app.calls", "",
         f"/// One {noun}.", "@derive(Json, Equatable)", f"public struct {name} {{", "    public id: String"]
    o += [f"    public {f}: {t} = {ZERO[t]}" for f, t in fields]
    o += ["}", "", "@derive(Json)", f"public struct {name}Page {{", f"    public items: [{name}]", "    public next: String? = nil", "}", "",
          "/// How the list is sorted.", "public enum Order {", "    given"] + [f"    by{f[0].upper() + f[1:]}" for f in numbers] + ["}", "",
          "/// The form as typed: every value is text until it is checked.", "@derive(Equatable)", "public struct Draft {"]
    o += [f"    public {f}: {'Bool = false' if t == 'Bool' else 'String = ' + chr(34) * 2}" for f, t in fields]
    o += ["}", "", f"public fun draftOf(x: {name}) -> Draft = Draft(" + ", ".join(f"{f}=" + (f"x.{f}" if t in ("String", "Bool") else f'"{{x.{f}}}"') for f, t in fields) + ")", "",
          f"/// The {noun} the form holds, or what is wrong with each field.",
          f"public fun checked(d: Draft, id: String) -> Result[{name}, [String: String]] {{", "    var wrong: [String: String] = [:]", f"    var x = {name}(id=id)"]
    for f, t in fields:
        if t == "String":
            limit = 20 + 10 * (len(f) % 5)
            o += [f"    x.{f} = d.{f}.trim()", f"    if x.{f}.count > {limit} {{", f'        wrong["{f}"] = "At most {limit} characters"', "    }"]
            if f == head:
                o += [f"    if x.{f}.isEmpty {{", f'        wrong["{f}"] = "Say something here"', "    }"]
            if f == "email":
                o += [f'    if !x.{f}.isEmpty && !x.{f}.contains("@") {{', f'        wrong["{f}"] = "This is not an address"', "    }"]
        elif t == "Bool":
            o += [f"    x.{f} = d.{f}"]
        else:
            parse = "parseInt" if t == "Int" else "parseDouble"
            o += [f"    when d.{f}.trim().{parse}() {{", f"        ok(v) -> if v < {ZERO[t]} {{ wrong[\"{f}\"] = \"Not below zero\" }} else {{ x.{f} = v }}",
                  f'        err(_) -> wrong["{f}"] = "Write a number"', "    }"]
    o += ["    if wrong.isEmpty { ok(x) } else { err(wrong) }", "}", "", f"/// The {noun}s that have `words`, in the order asked for.",
          f"public fun shown(all: [{name}], words: String, order: Order) -> [{name}] {{", "    let w = words.trim().lowercased()",
          f"    var l = if w.isEmpty {{ all }} else {{ all.filter {{ x -> x.{head}.lowercased().contains(w) }} }}", "    when order {", "        .given -> {}"]
    o += [f"        .by{f[0].upper() + f[1:]} -> l.sortBy {{ x -> x.{f} }}" for f in numbers] + ["    }", "    l", "}", ""]
    for f in numbers:
        t = dict(fields)[f]
        o += [f"/// The sum of `{f}`.", f"public fun {f}Sum(l: [{name}]) -> {t} {{", f"    var s = {ZERO[t]}", "    for x in l {", f"        s += x.{f}", "    }", "    s", "}", ""]
    if flags:
        f = flags[0]
        o += [f"public fun {f}Count(l: [{name}]) -> Int = l.filter {{ x -> x.{f} }}.count", ""]
    o += [f"public fun fetch(base: String, cursor: String?) -> Result[{name}Page, String] {{",
          f'    let url = if let some(c) = cursor {{ "{{base}}/v1/{noun}s{i}?cursor={{c}}" }} else {{ "{{base}}/v1/{noun}s{i}" }}',
          f"    json.decode[{name}Page](calls.get(url)?).mapErr {{ e -> e.message() }}", "}", "",
          f"public fun save(base: String, x: {name}) -> Result[{name}, String] {{",
          f'    json.decode[{name}](calls.put("{{base}}/v1/{noun}s{i}/{{x.id}}", json.encode(x))?).mapErr {{ e -> e.message() }}', "}", ""]
    return "\n".join(o)


def store(i):
    noun, name, fields = feature(i)
    p = "f%03d" % i
    return f"""//! What screen {i} shows, what happens to it, and what that changes.
import {p}.model.{{{name}, {name}Page, Draft, Order, draftOf, checked}}

public struct State{i} {{
    public items: [{name}] = []
    public next: String? = nil
    public words: String = ""
    public order: Order = Order.given
    public chosen: String = ""
    public draft: Draft = Draft()
    public wrong: [String: String] = [:]
    public isLoading: Bool = false
    public isSaving: Bool = false
    public problem: String = ""
}}

public enum Intent{i} {{
    opened
    refresh
    reachedEnd
    loaded(isFirst: Bool, result: Result[{name}Page, String])
    searched(words: String)
    sorted(Order)
    chose(id: String)
    edited(Draft)
    submitted
    saved(Result[{name}, String])
    closed
}}

public enum Effect{i} {{
    fetch(cursor: String?)
    save({name})
}}

public fun reduce(s: State{i}, i: Intent{i}) -> (State{i}, [Effect{i}]) {{
    var n = s
    when i {{
        .opened | .refresh -> {{
            if s.isLoading {{
                return (s, [])
            }}
            n.isLoading = true
            n.problem = ""
            return (n, [Effect{i}.fetch(cursor=nil)])
        }}
        .reachedEnd -> {{
            if s.isLoading || s.next == nil {{
                return (s, [])
            }}
            n.isLoading = true
            return (n, [Effect{i}.fetch(cursor=s.next)])
        }}
        .loaded(isFirst, .ok(page)) -> {{
            n.isLoading = false
            n.next = page.next
            n.items = if isFirst {{ page.items }} else {{ s.items + page.items }}
        }}
        .loaded(_, .err(e)) -> {{
            n.isLoading = false
            n.problem = e
        }}
        .searched(words) -> n.words = words
        .sorted(o) -> n.order = o
        .chose(id) -> {{
            let x = s.items.filter {{ x -> x.id == id }}.first() ?? return (s, [])
            n.chosen = id
            n.draft = draftOf(x)
            n.wrong = [:]
        }}
        .edited(d) -> n.draft = d
        .submitted -> {{
            if s.isSaving {{
                return (s, [])
            }}
            when checked(s.draft, s.chosen) {{
                ok(x) -> {{
                    n.isSaving = true
                    n.wrong = [:]
                    return (n, [Effect{i}.save(x)])
                }}
                err(w) -> n.wrong = w
            }}
        }}
        .saved(.ok(x)) -> {{
            n.isSaving = false
            n.chosen = ""
            n.items = s.items.map {{ y -> if y.id == x.id {{ x }} else {{ y }} }}
        }}
        .saved(.err(e)) -> {{
            n.isSaving = false
            n.problem = e
        }}
        .closed -> n.chosen = ""
    }}
    (n, [])
}}
"""


def screen(i, count):
    noun, name, fields = feature(i)
    p = "f%03d" % i
    head = next(f for f, t in fields if t == "String")
    numbers = [f for f, t in fields if t in ("Int", "Double")]
    flags = [f for f, t in fields if t == "Bool"]
    icons = ["home", "search", "add", "settings", "check"]
    o = [f"//! Screen {i}: a list of {noun}s, and the form that changes one.", "import app.running", "import pkg.ui", "import pkg.ui.{Node, Navigator}",
         f"import {p}.model", f"import {p}.model.{{{name}, Draft, Order}}", f"import {p}.store.{{State{i}, Intent{i}, Effect{i}, reduce}}", "",
         f"fun line(x: {name}, take onTap: () -> ()) -> Node {{", "    var under: [Node] = []"]
    for f, t in fields:
        if f == head:
            continue
        if t == "Bool":
            o += [f"    if x.{f} {{", f'        under.push(ui.text("{f}", size=12, color="accent"))', "    }"]
        elif t == "String":
            o += [f"    if !x.{f}.isEmpty {{", f'        under.push(ui.text(x.{f}, size=13, color="muted"))', "    }"]
        else:
            o += [f'    under.push(ui.text("{f} {{x.{f}}}", size=13, color=if x.{f} > {"100" if t == "Int" else "100.0"} {{ "danger" }} else {{ "muted" }}))']
    o += [f'    ui.pressable(ui.column([ui.text(x.{head}, size=17, bold=true), ui.row(under, gap=8)], gap=4, padding={10 + i % 7}, radius={8 + i % 5}, bg="surface"), key="row-{{x.id}}", label=x.{head}, onTap=some(onTap))', "}", "",
          "/// A field of the form, with what is wrong with it under it.", "fun entry(label: String, value: String, wrong: String?, keyboard: String, take onChange: (String) -> ()) -> Node {",
          "    var l = [ui.text(label, size=14, bold=true), ui.field(value, placeholder=label, keyboard=keyboard, key=\"f-{label}\", onChange=onChange)]",
          "    if let some(w) = wrong {", '        l.push(ui.text(w, size=13, color="danger"))', "    }", "    ui.column(l, gap=4)", "}", "",
          f"fun form(s: State{i}, take send: (Intent{i}) -> ()) -> Node {{", "    let d = s.draft", "    ui.scroll([", f'        ui.text("Change the {noun}", size=24, bold=true),']
    for f, t in fields:
        if t == "Bool":
            o += [f'        ui.row([ui.text("{f}", flex=1), ui.toggle(d.{f}, label="{f}") {{ on ->', "            var x = d", f"            x.{f} = on", f"            send(Intent{i}.edited(x))", "        }], align=\"center\"),"]
        else:
            kb = "email" if f == "email" else "phone" if f == "phone" else "text" if t == "String" else "decimal"
            o += [f'        entry("{f}", d.{f}, s.wrong.get("{f}"), "{kb}") {{ v ->', "            var x = d", f"            x.{f} = v", f"            send(Intent{i}.edited(x))", "        },"]
    o += [f'        ui.button(if s.isSaving {{ "One moment …" }} else {{ "Save" }}, bg="accent", color="onAccent", enabled=!s.isSaving, key="save") {{ send(Intent{i}.submitted) }},',
          f'        ui.button("Cancel", key="cancel") {{ send(Intent{i}.closed) }},', "    ], gap=12, padding=20)", "}", "",
          f"/// What the {noun}s come to.", f"fun sums(l: [{name}]) -> Node = ui.row(["]
    o += [f'    ui.text("{f} {{model.{f}Sum(l)}}", size=13, color="muted"),' for f in numbers]
    if flags:
        o += [f'    ui.text("{{model.{flags[0]}Count(l)}} {flags[0]}", size=13, color="muted"),']
    o += ["], gap=12, padding=8)", "", f"public fun make(nav: Navigator, base: String) -> () -> Node {{",
          f"    let store = running.store(State{i}(), reduce) {{ e: Effect{i}, to ->", "        when e {",
          f"            .fetch(cursor) -> ui.background({{ model.fetch(base, cursor) }}) {{ r -> to.send(Intent{i}.loaded(isFirst=cursor == nil, result=r)) }}",
          f"            .save(x) -> ui.background({{ model.save(base, x) }}) {{ r -> to.send(Intent{i}.saved(r)) }}", "        }", "    }", f"    store.send(Intent{i}.opened)", "    return {",
          "        let s = store.now()", f"        let send = {{ i: Intent{i} -> store.send(i) }}", "        if s.chosen != \"\" {", "            return form(s, send)", "        }",
          "        let l = model.shown(s.items, s.words, s.order)", "        ui.column([",
          f'            ui.appBar("{noun.capitalize()}s {i}", actions=[ui.iconButton("{icons[i % 5]}", "Next", key="next") {{ let _ = nav.go("s{(i + 1) % count}") }}]),',
          f'            ui.field(s.words, placeholder="Search", key="search") {{ w -> send(Intent{i}.searched(words=w)) }},', "            ui.row([",
          f'                ui.button("As given", size=13, key="given") {{ send(Intent{i}.sorted(Order.given)) }},']
    o += [f'                ui.button("{f}", size=13, key="by-{f}") {{ send(Intent{i}.sorted(Order.by{f[0].upper() + f[1:]})) }},' for f in numbers]
    o += ["            ], gap=6, padding=6),", '            if s.problem.isEmpty { sums(l) } else { ui.text(s.problem, color="danger", key="problem") },',
          f"            ui.list(l.count, gap=8, padding=12, refreshing=s.isLoading, onRefresh=some({{ send(Intent{i}.refresh) }}), onEnd=some({{ send(Intent{i}.reachedEnd) }})) {{ i ->",
          f"                let x = l[i]", f"                line(x) {{ send(Intent{i}.chose(id=x.id)) }}", "            },", "        ], flex=1)", "    }", "}", ""]
    return "\n".join(o)


RUNNING = """//! State, intents and effects, as in examples/voice-feed.
import pkg.ui

/// One screen's logic. Everything the screen shows is one value, `state`; everything that can
/// happen is an intent. `reduce` says what the state becomes and what is to be done (effects, as
/// values), and touches nothing else, so a test calls it with plain values; `run` does the
/// effects, and sends what comes of them back to the store as intents.
public class Store[S, I, E] {
    public let state: ui.Signal[S]
    let reduce: (S, I) -> (S, [E])
    /// nil once the screen is gone. `run` holds what the screen needs, and that may hold this
    /// store in turn (a hook another screen calls), so a closed store lets go of it.
    run: ((E, Store[S, I, E]) -> ())?

    public fun send(intent: I) {
        // (nil: the answer to a screen that is gone)
        let f = self.run else { return }
        let r = self.reduce
        let (next, effects) = r(self.state.get(), intent)
        self.state.set(next)
        for e in effects {
            f(e, self)
        }
    }

    public fun now() -> S = self.state.get()

    /// The screen is gone: what still comes in is dropped.
    public fun close() {
        self.run = nil
    }
}

public fun store[S, I, E](start: S, take reduce: (S, I) -> (S, [E]), take run: (E, Store[S, I, E]) -> ()) -> Store[S, I, E] = Store[S, I, E](state=ui.signal(start), reduce=reduce, run=some(run))
"""


CALLS = """//! The calls to the server.
import std.httpclient as hc

fun answer(r: Result[hc.Response, Error]) -> Result[String, String] {
    when r {
        ok(x) -> if x.isSuccess() { x.text().mapErr { e -> e.message() } } else { err("The server said {x.status}") }
        err(e) -> err(e.message())
    }
}

public fun get(url: String) -> Result[String, String] = answer(hc.Client().get(url))

public fun put(url: String, body: String) -> Result[String, String] = answer(hc.Client().send("PUT", url, body=hc.jsonBody(body)))
"""


def main():
    out = os.path.abspath(sys.argv[1])
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    ui = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
    lines = 0

    def write(path, text):
        nonlocal lines
        p = os.path.join(out, path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        if path.endswith(".sur"):
            lines += text.count("\n")

    write("suraes.toml", f"""[package]
name = "large"
version = "0.1.0"
suraes = ">=0.7, <0.8"

[dependencies]
ui = {{ path = "{ui}" }}

[app]
name = "Large"
id = "dev.suraes.large"
build = 1

[app.ios]
min-os = "15.0"

[app.android]
min-sdk = 28
abis = ["arm64-v8a"]
permissions = ["INTERNET"]
""")
    write("src/app/running.sur", RUNNING)
    write("src/app/calls.sur", CALLS)
    for i in range(count):
        write(f"src/f{i:03d}/model.sur", model(i))
        write(f"src/f{i:03d}/store.sur", store(i))
        write(f"src/f{i:03d}/screen.sur", screen(i, count))
    routes = "\n".join(f'    nav.route("s{i}") {{ _ -> s{i}.make(nav, BASE) }}' for i in range(count))
    imports = "\n".join(f"import f{i:03d}.screen as s{i}" for i in range(count))
    write("src/main.sur", f"""//! An app of {count} screens, made by ui/bench/large/make.py.
import pkg.ui
{imports}

const BASE = "http://127.0.0.1:8080"

@export("suraes_ui_main")
public unsafe fun uiMain() {{
    ui.window("Large", 420, 760)
    let nav = ui.emptyNavigator()
{routes}
    let _ = nav.go("s0")
    ui.runNavigator(nav)
}}

fun main() {{
    unsafe {{ uiMain() }}
}}
""")
    print(f"{count} screens, {lines} lines")


main()
