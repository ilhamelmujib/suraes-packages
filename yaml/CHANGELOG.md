# Changelog

## Unreleased

- The fields and methods of `Value` that programs use are marked
  `public`. suraes now refuses the use of a private one from another package, so programs
  need this version with the next suraes. No change in behaviour.

## 0.1.0

- YAML 1.2 reader: block and flow collections, plain, quoted, literal and folded scalars,
  anchors and aliases, core-schema tags, directives, several documents (`parse`, `parseAll`).
- `decode[T]` and `encode[T]` for any `@derive(Json)` type; `emit`, `emitAll`, `toJson`, `fromJson`.
- `Value` with `get`, `at`, `path` and `as*` accessors.
- Passes all 402 cases of the yaml-test-suite: invalid documents are refused with the line and
  column (comments need a space before `#`, directives, document markers and tabs in the wrong
  place, wrongly indented continuation lines, multi-line implicit keys, repeated anchors).
- `MAX_NODES` (alias-bomb guard) and `MAX_DEPTH` limits.
