# Work packages

Part of the [<topic> PRD](PRD.md). Each block can be handed to one person or one agent. Read
sections 0, 2, 3 and 10 of the PRD first.

**How a block reads.** *Why* is the problem. *Done when* is the contract: every line is checked by
somebody other than its author. *Design* is a starting point from reading the code; depart from it
when the code says otherwise, and say so in the commit. *Needs* names what you cannot get alone.

**Size:** S is one sitting, M a few, L many, with a review in between. Split anything bigger.

**Status** says what is in the code today: `not started`, `started (<who or commit>, <date>)`,
`blocked (<decision or package>)`, or `done (<date>)`. A package is *done* only when every line
of its *Done when* is ticked. Whoever changes a status updates this table and the block in the
same commit.

| ID | Package | For | Size | Depends on | Needs | Status |
|---|---|---|---|---|---|---|
| [WP-01](#wp-01-title) | <title> | <gate> | S | | | not started |

---

## WP-01: <Title>

**Why.** <The problem as a user or developer meets it, with the evidence: a file, a log, a number.>

**Scope.** <What is in.>
**Out of scope.** <What a reader might expect and is not in.>

**Design.**
- <Where in the code, and the approach. Name files and functions.>
- <The first step that teaches the most, if there is one: "upload a trivial app first".>
- <Security and failure behavior: what fails loudly instead of succeeding quietly.>

**Done when.**
- [ ] <A check someone else can repeat: a test name, a command and its output, a build accepted.>
- [ ] <A failure gives one sentence that says what to do.>
- [ ] <The docs and the PRD's sections 3 and 4 are updated.>

**Needs.** <Decisions, accounts, hardware, another team.> **Risk.** <What could make it larger.>

**Status, <date> (<commit>).** <What is in, at which level, with the tests that cover it.>
**Still open:** <every unticked line and anything not checked, plainly.>

---
