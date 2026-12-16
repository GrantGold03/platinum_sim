# Quickstart: validating 051

All local, no paid compute. Nothing else may run during a measurement (`pgrep -a -x node; pgrep -a pytest` empty).

1. **The key** (Node, inside `sim/`): `node --test test/wfr_key.test.mjs`. Expect: `wFR` accepted and rejected as in the contract;
   no key gives today's options; at `wFR=0.1` the scores equal v5's exactly; the Gardevoir and Blissey hand-checked flips.
2. **The count** (pytest): `uv run pytest tests/unit/test_noprog_count.py`. Expect the US1 hand-built logs to give their stated
   stretches.
3. **The grid** (about 1 h): `uv run python specs/051-do-nothing-loops/scripts/fr051.py grid`. Expect v5's and the reference's
   reruns on stall, heal and b2thr to equal 047's caches gauntlet for gauntlet (printed as "identity ok"), then each weight's
   change in levels against both bases, the `noprog` counts and the choice by FR-009 in `runs/051-evidence/grid.md`.
4. **The panel** (about 40 min): `uv run python specs/051-do-nothing-loops/scripts/fr051.py panel --w <chosen>`. Expect all eight
   teams, both comparisons, the stall gap and the verdict in `runs/051-evidence/panel.md`.
5. **Gates:** `cd sim && npm test` (every digest unchanged), then the full `uv run pytest` (about 2 h).
