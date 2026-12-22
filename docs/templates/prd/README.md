# PRD template

A set of four files for planning a release that more than one person or AI agent will work on.
It was made from the [multiplatform PRD](../../multiplatform/PRD.md), which is the worked example:
when a section here is unclear, look at how that one fills it.

| File | Holds | Changes |
|---|---|---|
| [PRD.md](PRD.md) | the goal, rules, current state, blockers, gates, decisions, how to work | at every gate line and every decision |
| [work-packages.md](work-packages.md) | the work, one block per package | at every commit that moves a package |
| [benchmarks.md](benchmarks.md) | measurements, how to repeat them, targets | when something is measured again |
| [evidence.md](evidence.md) | outside facts (rules, competitors, prices), each with a source and a date | each release and each quarter |

Drop `benchmarks.md` if nothing in the work is measured, and `evidence.md` if nothing depends
on outside facts. Keep the other two.

## How to use it

1. Copy the folder to `docs/<topic>/`. Replace every `<angle bracket>` placeholder, and delete
   each `> Fill:` line once its section is written.
2. **Research before writing section 3.** Read the code and run it. Do not copy from a roadmap
   or a README: the multiplatform PRD found seven blockers that its roadmap did not list.
3. **Write sections 3 and 4 from evidence.** Give every claim a level (written, headless,
   simulated, device, or your own scale) and a proof: a file, a test, a log, a command.
4. **Write the gates (section 6) before the packages.** A gate line is a fact that someone else
   can check. Each package then exists to make gate lines true.
5. Split the work into packages small enough for one agent: S, M or L, never "XL".
6. Put every question that only the owner can answer in section 9, with a recommendation. Work
   that depends on an open decision says so in its *Needs* column.
7. Fill section 0 last, from sections 6 and 9 and the package table.

## Rules the template is built on

- **The code is right; the document follows.** A document that disagrees with the code is
  fixed in the same commit.
- **"Done" says where it was tried.** Compiling is not running. Running on a simulator is not
  running on a device.
- **A number is measured or it is not written.** Say on what, when and how. A competitor's
  figure is labelled as theirs.
- **Status travels with the code.** The commit that changes behavior updates the package's status.
- **Say what was not checked.** Every status note ends with what is still open.
- **One package, one agent.** An agent claims a package before it starts (section 10 of the PRD).
- **Write for a stranger.** Write for someone who has never seen the project, an AI agent
  included. Say where files are, how to run the checks, and which traps cost time before.

## Writing style

- Plain words, short sentences, active voice. Name the file, the function, the command.
- Dates in full ("22 December 2026"), never "today" or "last week".
- Tables for things to compare or count; prose for reasons.
- No marketing words. "Fast" is a number; "robust" is a test.

## Checking a PRD made from this template

Before calling a new PRD ready, check that:

- [ ] Every row of section 3 has a level, and every blocker in section 4 has evidence and a package.
- [ ] Every gate line can be checked by someone other than its author.
- [ ] Every package has *Why*, *Scope*, *Done when* and a status.
- [ ] Every decision has a recommendation and names what it blocks.
- [ ] Section 0 agrees with sections 6 and 9 and the package table.
- [ ] A newcomer can run the checks of section 10 without asking anything.
