# templates

<p>
  <a href="CHANGELOG.md"><img alt="version 0.2.0" src="https://img.shields.io/badge/templates-v0.2.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-nothing-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**HTML templates compiled to Suraes functions.** Write pages as HTML files with
`{{ expression }}` and `{% if %}`, `{% for %}`, `{% include %}` and `{% call %}` tags, where
the expressions are Suraes. One step turns every template into a function of a module of
your program, so the compiler checks the templates along with your code (a field that does
not exist is a compile error, not a blank in the page), and a render only writes bytes: no
parsing, no lookups by name. Text is escaped for HTML unless you say it is safe. The design
is that of [askama](https://github.com/askama-rs/askama) and
[sailfish](https://github.com/rust-sailfish/sailfish) in Rust and
[templ](https://github.com/a-h/templ) in Go.

```sh
suraes add templates                # or templates@0.2.0
```

## Quick start

A template, `templates/hello.html`:

```html
{% params name: String, items: [String] %}
<h1>Hello {{ name }}</h1>
<ul>
{% for x in items %}
  <li>{{ x }}</li>
{% endfor %}
</ul>
```

A tool that turns the templates into code, `tools/views.sur` (it is
[examples/generate.sur](examples/generate.sur)):

```suraes
import pkg.templates

fun main() {
    templates.generate().unwrap()     // templates/ → src/views.sur
}
```

Run `suraes run tools/views.sur` once, and again after a template changes. Then use the
templates in the program:

```suraes
import views

fun main() {
    print(views.hello("Ada", ["tea", "<cake>"]))
}
```

```html
<h1>Hello Ada</h1>
<ul>
  <li>tea</li>
  <li>&lt;cake&gt;</li>
</ul>
```

## What it does

| | |
|---|---|
| `templates.generate(dir: , out: , runtime: )` | every template in `dir` (default `templates`) to one module, `out` (default `src/views.sur`); returns how many, or the file and line of a mistake |
| `views.page(…) -> String` | renders `page.html` with its parameters |
| `views.pageTo(&out, …)` | renders it into a `[UInt8]` buffer: several templates into one response, or a buffer used again |
| `templates.compileTemplate(name, source)` | the code of one template, as a string |
| `templates.escape(s)` | `s` escaped for HTML text or an attribute value |
| `templates.safe(s) -> Html` | markup written as it is |
| `Render` | the protocol of what `{{ … }}` writes: implement it for a type of your own |

## Benchmarks

The same three pages with [templ](https://github.com/a-h/templ) v0.3.1118 and html/template
(Go 1.27), and [askama](https://github.com/askama-rs/askama) 0.14.0 and
[sailfish](https://github.com/rust-sailfish/sailfish) 0.9.1 (Rust), on one machine (Apple
M5, macOS, best of 5 runs, each in a process of its own, one thread). A render ends with the
page as a string, and every engine made the same bytes (apart from how each one escapes
quotes). [bench/](bench/) has the programs and how to run them;
[bench/RESULTS.md](bench/RESULTS.md) has every table.

| Time per render (lower is better) | Suraes | templ (Go) | html/template (Go) | askama (Rust) | sailfish (Rust) |
|---|---:|---:|---:|---:|---:|
| bigtable: 100 × 100 numbers, 130 KB | 94.8 µs | 520.7 µs | 2,583 µs | 31.8 µs | **13.9 µs** |
| teams: a small page, 239 B | 174 ns | 981 ns | 3,421 ns | 83 ns | **43 ns** |
| escape: 100 items full of `&<>"'`, 10 KB | 11.8 µs | 15.8 µs | 70.7 µs | 4.2 µs | **3.6 µs** |
| peak memory (MB) | 2.0 | 18.7 | 22.6 | 2.1 | **1.8** |
| binary size (MB) | **0.2** | 8.8 | 8.8 | 0.4 | 0.4 |

Where it is behind: both Rust engines. sailfish renders the big table 6.8 times as fast,
the small page 4 times, and escapes 3.3 times as fast; askama is 2–3 times as fast on each.
This package already copies their design (code generated ahead of time, escaping eight bytes
at a time, numbers written two digits at a time, a buffer that starts at the size of the
last render), so the difference is in the machine code. Every addition in the inner loops
is checked for overflow, the small helpers are calls instead of inlined code, and copying a
few bytes of markup goes through a general copy loop. Those are compiler matters, and they
are being worked on there. Suraes is ahead of both Go engines on every page: 5.5 times as
fast as templ on the table and the small page and a third faster at escaping, and 6 to 27
times as fast as html/template, with a tenth of their memory.

## Guides

### Syntax

| | |
|---|---|
| `{{ expr }}` | the value of a Suraes expression, escaped: strings and characters escaped, numbers and booleans as they are, an `Html` unescaped, any `Render` |
| `{{ expr \| safe }}` | a string written without escaping |
| `{% params a: T, b: U = x %}` | the parameters of the template's function, with defaults; first in the file, once |
| `{% import module.{Name} %}` | an import for the generated module (the types of the parameters) |
| `{% if c %}`, `{% elif c %}`, `{% else %}`, `{% endif %}` | a condition |
| `{% for x in list %}`, `{% else %}`, `{% endfor %}` | a loop; the `else` part is written when the list is empty. Any Suraes `for` works: `for (i, x) in xs.enumerate()` |
| `{% let x = expr %}` | a value to use below |
| `{% include other(args) %}` | another template, written here |
| `{% call layout(args) %}…{% endcall %}` | another template that gets the part in between as `content` |
| `{% raw %}…{% endraw %}` | text written as it is, tags included |
| `{# … #}` | a comment, left out of the page |

A template's function is named after its path in `templates/`, in camel case:
`index.html` is `index`, `emails/welcome-back.html` is `emailsWelcomeBack`, and a name that
starts with a digit gets a `t` before it (`404.html` is `t404`).

### Generating

`templates.generate()` writes the module only when its text changed, so a build that
follows does not redo work for nothing. Run it after editing a template: the generated module
is a file of the program, checked in with it, so a fresh copy of the project builds without
the tool. The lines of the generated code end in comments naming their template and line,
so a compile error in an expression leads back to it. A test that runs `generate` to
another file and compares it with `src/views.sur` catches a template changed without
running the tool ([tests/render_test.sur](tests/render_test.sur) does this).

`runtime=` is how the generated module imports this package: `pkg.templates` in a project
that added it.

### Escaping

`{{ x }}` escapes `&`, `<`, `>`, `"` and `'` (as `&amp;`, `&lt;`, `&gt;`, `&#34;` and
`&#39;`), which makes text safe inside an element and inside a quoted attribute value. It
does not make text safe inside `<script>`, `<style>`, an unquoted attribute, or a URL that a
user chose (`href="{{ url }}"` can still be `javascript:`): check those values yourself.

An `Html` is written as it is: `templates.safe(s)` makes one, and a layout receives its
`content` as one. Use it only on markup your program made, never on text from a user.

A type is written by `{{ … }}` when it implements `Render`:

```suraes
import pkg.templates
import pkg.templates.{Render}

struct Money: Render {
    cents: Int

    fun renderTo(inout out: [UInt8]) {
        templates.put(&out, self.cents / 100)
        templates.putSafe(&out, ".")
        if self.cents % 100 < 10 {
            templates.putSafe(&out, "0")
        }
        templates.put(&out, self.cents % 100)
    }
}
```

`templates.put(&out, x)` writes `x` as `{{ x }}` does, escaped, and `templates.putSafe` as
`{{ x | safe }}` does.

`Render` has two more methods, with defaults, for speed only: `maxBytes()` (the most bytes
the value writes, -1 for no bound) and `renderIn` (writes it when that room is already
there). Text and values that follow each other in a template are written after one check
of the room they need, when every value in them has a bound; `Int` and `String` have one.
A type of your own that leaves them out is written the usual way.

### Layouts and parts

A layout is a template with a `content: templates.Html` parameter:

```html
{# templates/layout.html #}
{% params title: String, content: templates.Html %}
<!doctype html>
<html>
<head><title>{{ title }}</title></head>
<body>{{ content }}</body>
</html>
```

```html
{# templates/index.html #}
{% params user: User %}
{% import model.{User} %}
{% call layout(title: "Home") %}
<h1>Welcome, {{ user.name }}</h1>
{% include userCard(user) %}
{% endcall %}
```

`include` writes another template into the same buffer; `call` renders its body first and
passes it as `content`.

### Whitespace

A line that holds only a block tag (`{% … %}`, and a comment) is left out of the page with
its line break, so templates can be indented freely. `{%-` and `{{-` remove the whitespace
before a tag (line breaks included), and `-%}` and `-}}` the whitespace after it.

### With the web package

```suraes
import pkg.web
import views

fun main() -> Result[(), Error] {
    var app = web.App()
    app.get("/hello/:name") { req -> ok(web.html(views.hello(req.param("name"), []))) }
    app.listen("127.0.0.1:8080")
}
```

### Errors

`generate` stops at the first mistake and returns its file, line and what is wrong: a tag
left open (`{% if %}` without `{% endif %}`), an `else` outside an `if` or `for`, an unknown
tag, `params` that is not the first tag. Mistakes inside expressions are found by the
compiler when the program builds, at the line of the generated module, whose comment names
the template line.

## Examples

- [examples/generate.sur](examples/generate.sur): the tool that turns templates into code.
- [examples/compile.sur](examples/compile.sur): the code of a template, and an error.
- [examples/render.sur](examples/render.sur): escaping, `Html`, and a `Render` type of your own.

## Tests

`suraes test` runs the tests; they need nothing else. The templates of the tests are in
[tests/templates/](tests/templates/).
