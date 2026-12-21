# Changelog

## Unreleased

- **Runs of text and values check the room once**: text and `{{ … }}` values that
  follow each other are written after one check of the room they need (`Render` gains
  `maxBytes()` and `renderIn`, with defaults; `Int` and `String` have bounds), or the
  checked way when the room is not there. A value that is not a variable or a field is
  evaluated once. bigtable 48 µs → 40 µs, escape 5.3 µs → 4.9 µs, teams the same.
- **Faster literal pieces**: writing a short piece of a template (`putWord`) is now small
  enough for the compiler to inline; the rare case of a buffer without room goes through
  a separate function. The bigtable benchmark renders about 12% faster.
- **Inlined fast paths**: `putWord` and the digits of a number below 10000 are marked
  `@inline` (suraes 0.7 inlines them at every call; 0.6 ignores the mark), and a number's
  digits are written without a loop. bigtable: about 70 µs a render down to 53 µs.
- **Escaping reads the text once**: room for the worst case (five bytes a byte) is made
  first, instead of counting the escapes in a pass of their own; a text over 64 KiB is
  still measured first, so that the buffer does not grow five times its size. The escape
  benchmark: 10.7 µs a render down to 5.6 µs.

## 0.1.0

First release. Needs suraes 0.6.

- **Templates compiled to suraes**: `templates.generate()` turns every template of a folder
  (`.html`, `.htm`, `.svg`, `.xml`, subfolders too) into two functions of one module:
  `page(…) -> String` and `pageTo(&out, …)`, which writes into a buffer. The expressions are
  suraes, so the compiler checks a template with the rest of the program (a wrong field or
  type is a compile error), and a render does no parsing. Each line of the generated code
  names the template line it came from. The module is written only when it changed.
- **Tags**: `{{ expr }}`, `{{ expr | safe }}`, `{% params … %}`, `{% import … %}`,
  `{% if %}`/`{% elif %}`/`{% else %}`/`{% endif %}`, `{% for x in list %}` with an
  `{% else %}` for an empty list, `{% let %}`, `{% include other(args) %}`,
  `{% call layout(args) %}…{% endcall %}` (the body is passed as `content`),
  `{% raw %}…{% endraw %}` and `{# comments #}`.
- **Whitespace**: a line that holds only a block tag leaves no line behind; `{%-`, `-%}`,
  `{{-` and `-}}` remove the whitespace before or after a tag.
- **Escaping**: `{{ x }}` escapes `&`, `<`, `>`, `"` and `'` in strings and characters; numbers
  and booleans are written as they are; an `Html` (`templates.safe(s)`, the output of
  another template) is written unescaped. A type of your own implements `Render` to be
  written by `{{ … }}`.
- **Errors** name the template file and line: a tag left open, an `else` outside an `if`,
  an unknown tag, `params` that is not first.
- **Fast output**: text is escaped eight bytes at a time, numbers are written two digits at
  a time straight into the buffer, short pieces of markup are stored as one word, and each
  template remembers the size of its last renders, so the next one starts with room for
  them (sailfish's size hint).

Not in 0.1:

- Templates loaded at run time (from a database, or edited while the program runs): every
  template is compiled with the program.
- Filters other than `safe` (call a function instead: `{{ name.uppercased() }}`), and escaping
  for other contexts than HTML text and attributes (JavaScript, CSS, URLs).
- A loop index or first/last flags (`for (i, x) in xs.enumerate()` gives the index).
- Template inheritance with blocks (use `call` with a layout) and macros (use another
  template).
