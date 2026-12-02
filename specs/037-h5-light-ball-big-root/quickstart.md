# Quickstart: validating feature 037

1. **Pre-feature evidence**: run the pre-feature side (`acceptance.py --side main`). Build the Big Root check team
   (`runs/037-evidence/teams/b4-bigroot.json`). Save one full-log gauntlet of it on `main`'s code for the switch-off check.
2. **Node tests**: `(cd sim && node --test test/light_ball_big_root.test.mjs test/replay.test.mjs)`.
3. **Player check**: run the Big Root check alone, model on against `bigRoot=0`, plus the controls.
4. **Python tests and acceptance**: `uv run pytest tests/unit/test_light_ball_big_root.py`, then the hand check (a Pikachu team), then
   acceptance with `--side branch --runs 2000`.
5. **Gates**: the Node suite and the full pytest suite.
