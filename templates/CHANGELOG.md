# Changelog

## Unreleased

Needs suraes 0.7. Regenerate your views (`suraes run tools/views.sur`) to get it; views made
by older versions keep working.

- **A page is written straight into the string it becomes.** `name(…)` of a template without
  `include` or `call` takes a string with room, fills it in place and sets its length: no
  list, no copy and no check of the bytes at the end. The room it takes is what the last
  render asked for, so a page is not made larger again each time. On one machine: teams
  111 ns to 58 ns, bigtable 30 µs to 23 µs, escape 3.4 µs to 3.0 µs. `nameTo(&out, …)` writes
  to a list as before.
- **The end of a text is escaped as one word** instead of a byte at a time, and the digits of
  a number below 10000 are written with the same steps for one digit as for four.
- A `Render` type of your own that writes bytes that are not UTF-8 now leaves out that value;
  before, the whole page was empty.

## 0.2.0

- Runs on suraes 0.7 too.
- **A run writes through a cursor**: after the one check of the room, a run keeps the
  address of the next byte in a local and stores the length once at the end
  (`cursor`, `wordAt`, `putAt`, `finish`; `Render` gains `renderAt`, with a default), and
  a `for` whose whole body is one run keeps the cursor and the end of the room in locals
  for all its iterations (`limit`, `fits`). Text up to 64 bytes and `{% if %}text{% endif %}`
  are part of a run. Regenerate your views to get it; old generated files keep working.
- **Escaping finds the next character to escape with bit tricks** and stores whole words,
  instead of a byte loop for every word that has one.
- **`text` makes the page without validating it again** when all of it is ASCII (read
  eight bytes at a time), one copy and no UTF-8 validation.
- `bound` returns a large negative number (`NO_BOUND`, not -1) for a value without a bound,
  so a sum of bounds with such a value can never look like room; a type whose `maxBytes`
  returns -1 or any other negative number is read the same way.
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
