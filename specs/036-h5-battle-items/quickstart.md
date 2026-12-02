# Quickstart: validating feature 036

1. Pre-feature side (`acceptance.py --side main`); `order_counts.py` on the B2 winner (200 full-log gauntlets, `main`'s code) picks the
   Quick Claw and Zoom Lens holders; build the three check teams; save one full-log gauntlet of each on `main`'s code for the
   switch-off checks.
2. `(cd sim && node --test test/battle_items.test.mjs test/replay.test.mjs)`.
3. Three player checks (alone), one per item, model on vs that item's knob off, plus the controls.
4. `uv run pytest tests/unit/test_battle_items.py`; acceptance `--side branch --runs 2000`; gates (Node, full pytest).
