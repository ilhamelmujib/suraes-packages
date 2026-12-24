# Progress
base = real HEAD 600491c4fcea1c2ebc5d9f2d49c8412ac0d71066
baseline: counter 5352496 bytes, build 1.70-1.74s; lists_test 2.18-2.30s (14 pass)
- [x] foundation.sur (git mv from lib), parts import foundation, pascal.py engine (ui/tools/rename), tools/door.py -> src/lib.sur (compiles), tests renamed by engine (--internal lib)
- decisions: tabs->tabScreens, navigator->navigatorFrom, section->RowGroup, badge->CountBadge, hero->SharedElement, shortcut->KeyShortcut; consts TOUCH_SIZE etc (clash Touch/Form); CASE_PAIRS allowlist (pre-existing camera/Camera..)
- TODO: examples/tools/bench/apps, components_* tests by hand, docs, names.md, CHANGELOG, API.txt, verification, measurements, patch
- forwarding-door variant DONE & verified (linux 25/25, windows 25 ok, web 71/71, android+ios builds, suite 704, tools/app 48). Commit tagged in scratch repo as 'forwarding'.
- NEW PLAN (coordinator): public import door; rebase onto real HEAD >= bbe7aaa; delete door.py; internal helpers; api.sh check; redo verify+measure both variants.
- measurements forwarding variant: see meas/bench.out
