# evals

Tests for what a language model answers. A list of questions, checks in code or by another model, and a build that fails
when an answer became worse. Like promptfoo.

```sh
suraes add evals                # writes evals = "0.1" in suraes.toml
```

The questions, `eval/questions.tsv`: what is wanted, a tab, the question. `-` says that there is no answer.

```
returns.md	How many days do I have to return?
-	What is the capital of France?
```

The test:

```suraes
import pkg.evals

@test
fun theAnswersAreGood() fails Error {
    let report = evals.run(evals.questions("eval/questions.tsv")?) { q ->
        let a = shelf.ask(q.ask)?                      // your program
        q.said(a.text)
            .that("finds its page", if q.want.isEmpty { !a.isFound } else { a.sources.any { s -> s.name == q.want } })
            .by(judge, "The answer is polite and short.")
    }
    report.noWorse("eval/kept.json")?
}
```

```
good: 14 before, 13 now
worse: 1
  bad   How many days do I have to return?
        not: finds its page
        said: The answer is not in these texts.
```

## The checks

- **`.that(name, isGood)`** is a check in code. Use it wherever code can tell. `why:` says more about what went wrong.
- **`.by(ai, claim)`** lets a model of [`llm`](../llm) judge what code cannot see. It costs a question to that model, and
  a judge can be wrong too: a local model of 2B judged 2 of 4 easy cases wrongly. Take a good one, and read some of its
  judgements before you trust it.
- `q.want` is a word that your own checks understand: the name of a page, a number, a phrase.
- When your program fails on a question, that one is not good, and the others go on.
- An answer without any check is not good either, so a forgotten check is seen.

`evals.run` takes `times: 3` for a model that does not always say the same: good is more than half. It asks one question
after another; `evals.runTogether` asks 4 side by side, or `atOnce`, which is shorter to wait for with a real model.

## What fails a build

- `report.noWorse("eval/kept.json")` fails when a question that went well in the kept run does not any more. The first
  run on your computer makes the file; commit it. In CI it has to be there. When a change is as it should be, run once
  with `EVALS_KEEP=1`, and the change is in the Git diff, one question on a line.
- `report.needs(0.9)` fails when less than 90% went well; without a number, when not all did.

To compare two models or prompts, run both: `print(new.against(old).text())`. `keep` and `evals.read` write and read a
run.

## What it does not do

- No service, no accounts and no pictures: a report is text, and a kept run is JSON.
- It does not count what a run costs.
- Questions with more than a word of what is wanted: make the list of `evals.Question` yourself, in code or from your own
  file.

[examples/shop.sur](examples/shop.sur) compares two prompts without a key. [docs-qa](../examples/docs-qa) and
[helpdesk](../examples/helpdesk) check their search with it.
