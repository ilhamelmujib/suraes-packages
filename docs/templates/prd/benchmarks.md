# Benchmarks and targets

Part of the [<topic> PRD](PRD.md). Everything under "Measured" was run on <date>. <Say plainly
what was not measured: "No figure here comes from a phone.">

**Reference machine:** <model, cores, memory, OS, tool versions>. Code: commit `<sha>`. Load: <how
quiet the machine was; mark rows run on a quiet machine>.

## Measured

### <What>

| Case | Median | p95 | Runs | Notes |
|---|---|---|---|---|
| | | | | <quiet / busy; anything unusual> |

**How it was measured.** <the command, or a link to "Repeating the measurements">

## Measured earlier, or by others

> Fill: figures you did not measure this time. Label each with who measured it, when, and on what.
> A competitor's figure is "published by <them>".

| Figure | Value | Source | Date |
|---|---|---|---|

## Targets

> Fill: one table per place the target is checked. A target has a number, a unit, where it is
> measured, and which gate needs it.

### On the reference machine (CI can check these)

| Measure | Today | Gate <1> | Gate <2> |
|---|---|---|---|

### <On real hardware, in production, …>

| Measure | Today | Gate <1> | Gate <2> |
|---|---|---|---|

## Repeating the measurements

```sh
<exact commands, from a clean checkout, with the environment they need>
```
