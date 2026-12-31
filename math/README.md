# math

Formulas written in LaTeX, in Suraes alone: a view for apps made with [`ui`](../ui/README.md), SVG pictures and MathML for pages, and plain text.

```sh
suraes add math            # writes math = "0.1" in suraes.toml
```

## In an app

```suraes
import pkg.math.{Formula, MathText}

Formula("x = \\frac\{-b \\pm \\sqrt\{b^2 - 4ac\}\}\{2a\}", size: 24)

MathText("The area of a circle is $\\pi r^2$. The bell curve covers $$\\int_\{-\\infty\}^\\infty e^\{-x^2\}\\,dx = \\sqrt\\pi$$")
```

`Formula` stands in the middle of its place, and becomes smaller when it is wider than that. `MathText` puts formulas between words: `$ … $` or `\( … \)`
within a line, `$$ … $$` or `\[ … \]` on a line of its own, and an empty line begins a paragraph. “$5 and $6” stays as it is. This is also how the answers of
a language model come.

They follow the theme's colours and the size of text the reader chose, and a screen reader says the formula as text. A formula with a mistake in it is shown
as it was written.

## In a page

```suraes
import pkg.math.tex

tex.svg("E = mc^2", size: 20.0)?                  // <svg …>, with the shapes of its letters in it
tex.svg("E = mc^2", color: "#123456", isInline: true)?
tex.mathml("E = mc^2")?                           // <math …>
tex.text("\\frac12 x^2")?                         // 1/2x²
tex.pieces(text)                                  // the words and formulas of a text
```

`pkg.math.tex` needs no screen. The SVG looks the same everywhere, needs no script and no font, and says how far it hangs below the line; its color follows the
page. MathML is smaller, and looks as the browser and the fonts of the reader make it.

A mistake has a place: `math: “\foo” is not known (at character 5)`.

## What it knows

Fractions, roots, scripts, sums and integrals with their limits, brackets that grow, accents, braces above and below, arrows with words, more than 560 names of signs,
the alphabets (`\mathbb`, `\mathcal`, `\mathfrak`, `\mathbf`, …), `\text`, colors, boxes, `\cancel`, and the environments `matrix` and its kin, `cases`, `array`,
`align`, `gather` and `split`. `\tag` writes a number; `align` gives none by itself.

It does not know `\newcommand`, chemistry (`\ce`) or drawings.

## How near it is

2,589 formulas of papers about physics (every 40th of the im2latex collection): KaTeX 0.19.6 reads 2,447 of them, and this package 2,445 of those, and 81
that KaTeX refuses. Half of them come out within 0.4% of the width that KaTeX gives them, and 99 of 100 within 4.2%. All together are set in 0.2 seconds on an
Apple laptop, about 0.1 ms each; the first formula takes 3 ms more.

## Where the letters come from

The shapes and measures are those of Latin Modern Math 1.959 by GUST, under the [GUST Font License](data/LICENSE-FONT.txt). The names of the signs come from
[KaTeX](https://github.com/KaTeX/KaTeX), under the [MIT license](data/LICENSE-KATEX.txt). `data/make.py` makes the tables of `src/` from both.
