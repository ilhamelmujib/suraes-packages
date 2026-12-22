# <Product or area>: product requirements for <milestone>

| | |
|---|---|
| **Status** | draft / waiting for decisions / in progress / met |
| **Version** | 1.0 (history in section 13) |
| **Facts checked** | <date>, against commit `<sha>` of <repository> |
| **Owner** | <who answers section 9> |
| **Next review** | <events that trigger one, and a latest date> |

<One paragraph: what this document decides, and who it is written for. Say that a reader who
has never seen the project should be able to start work from it.>

| File | Read it for |
|---|---|
| **PRD.md** (this one) | the goal, the rules, the state today, the gates, the open decisions, how to work here |
| [work-packages.md](work-packages.md) | the work itself: one block per package |
| [benchmarks.md](benchmarks.md) | what was measured, how to repeat it, and the targets |
| [evidence.md](evidence.md) | outside facts, each with a source and a date |

**To start on a task:** read sections 0, 2, 3 and 10, then your package's block.

## 0. At a glance

> Fill: last, from sections 6 and 9 and the package table. Update it in every commit that moves
> a gate line or a package.

| Gate | Lines ticked | What holds it back |
|---|---|---|
| <Gate 1> | <n> of <m> | <the open lines, with the package or decision> |

| Work packages | Count | Which |
|---|---|---|
| done | | |
| started | | |
| not started | | |

**The next three steps**, in order:

1. <step, and who it needs>
2. <step>
3. <step>

## 1. The goal

> Fill: one sentence a user would recognise, in a quote block. Then where things stand against
> it in two sentences.

> <A user does X, without Y, and can tell Z.>

**Users, in order.**

1. <the main user, and what they need>
2. <the next>

**How we know it worked.** <the last gate, in one sentence>

**Not goals for <milestone>.**

- <something a reader might expect, and why it is out>

## 2. Rules that do not bend

> Fill: three to six constraints that decide designs: the platform, the language, security, the
> standard of proof. A rule that can be traded away belongs in section 9.

1. **<Rule>.** <What it rules out, and why.>
2. **A number is measured or it is not written.** Say on what, when and how.
3. **"Done" names where it was tried.** Use the levels of section 3.
4. **No secret in the repository, a log or a process list.**

## 3. Where things stand

> Fill: from reading and running the code, never from a roadmap. Every row has a level.

| Level | Means |
|---|---|
| **written** | the code exists and compiles |
| **tested** | automated tests cover it |
| **tried** | run by hand in a realistic setting |
| **in use** | used by real users, or in production |

> Replace these four with the levels that fit the project; keep them few and ordered.

### By <platform, component or customer>

| <Thing> | Highest level | What that covers | What is missing |
|---|---|---|---|
| | | | |

### By area

| Area | Level | Note |
|---|---|---|
| | | |

## 4. What stops <milestone> today

> Fill: each blocker with its evidence (a file, a test, a measurement) and the package that
> removes it. Strike through a blocker that is fixed in code and still waits for its proof.

| # | Blocker | Evidence | Package |
|---|---|---|---|
| 1 | **<what fails, in user terms>** | <where it was seen> | WP-01 |

These are already right, so do not redo them:

- <thing>

## 5. Against the alternatives

> Fill: optional. Only facts from [evidence.md](evidence.md). End with what to claim and what
> not to claim yet.

| | Us today | <Alternative A> | <Alternative B> |
|---|---|---|---|
| <capability> | | | |

**What to lead with:** <…>

**What not to claim yet:**

- <claim>: <why it is not true yet>

## 6. The gates

A gate is passed when every line is true and each has a link to its proof. A line that cannot
be met is changed here with the owner's agreement, not skipped. Tick a line in the same commit
as its proof, with the date and the commit.

### <Gate 1>: <what it means for a user>

- [ ] <A fact someone else can check> (WP-01).

### <Gate 2>: <…>

- [ ] <…>

## 7. The order of work

```
WP-01 ─┐
WP-02 ─┴─► WP-03 ─► <gate>
```

**Why this order.** <the one reason that decides it>

**What can go on without the owner.** <packages with no open decision>

## 8. Risks

| Risk | Likelihood | Effect | What to do |
|---|---|---|---|
| | low / medium / high / certain | | |

## 9. Decisions for the owner

Work that depends on one of these stops until it is answered. When the owner answers, write the
answer and the date in the last column. Leave the question as it was, and update the packages
it blocks.

| # | Question | Recommendation | Blocks | Answer (date) |
|---|---|---|---|---|
| 1 | | | WP-.. | open |

## 10. How to work here

**Repositories and tools.** <what to clone, what to build, which versions>

```sh
<the commands that format, test and build; one line each, with a comment>
```

**Where things are.**

| To change | Look in |
|---|---|
| | |

**Rules of the house.**

- <branch, commit, language and test rules>
- Write what was **not** checked, and where.

**Several agents.**

1. **One package, one agent.** Set the status to `started (<who>, <date>)` and push that alone
   before you start. Pick another package if someone claimed it in the last day.
2. **Look before you edit.** `git status`, `git log -5`, and the change times of your files.
3. **Status travels with the code.** The commit that changes behavior updates the package, sections
   0, 3 and 4, and the changelog.
4. **Say the level.** "Done" without a level is read as "written".
5. **Review another agent's work as code.** Run the checks yourself; strike claims you could not
   repeat.

**Traps that have cost time before.**

- <trap, and how to avoid it>

## 11. Keeping this true

Whoever finishes a package ticks its gate line, updates sections 0, 3 and 4, and gives the date
and the proof. If the code and this document disagree, the code is right: fix the document in
the same commit. Change "Facts checked" only after reading sections 3 and 4 against the code.

## 12. Words used here

| Word | Means here |
|---|---|
| **package** (WP-nn) | one block of work-packages.md |
| **gate** | a list in section 6 |
| **level** | one of the levels in section 3 |

## 13. History of this document

| Version | Date | Commit | What changed |
|---|---|---|---|
| 1.0 | <date> | `<sha>` | first version |
