# Quickstart: validating 041

Check first that nothing else is running: `pgrep -a -x node; pgrep -a pytest` should print nothing.

1. **Unit cases**: `node --test sim/test/drainheal.test.mjs`. Every rule in research R1 passes, with the knob and the engine
   comparisons.
2. **Replay**: `node --test sim/test/replay.test.mjs`. v1, v2 and v4 match the fixture (the replay teams carry none of the moves).
3. **Key control**: `PLATSIM_X2_CHECK=1 PLATSIM_AI_CHECK=1 node sim/bench.mjs --policy 'expectimax2-v4?drainHeal=1' --json`: 0
   mismatches in both modes.
4. **Standing teams' identity**: `one_gauntlet.py` (or the paired script with full logs) on bench, ref and today's B2 winner, knob on
   against off, 200 gauntlets: identical logs apart from `|t:|`.
5. **Player check** on the check team (research R3), fresh seeds:
   ```
   uv run python specs/041-drains-heals-in-player/scripts/paired_policies.py \
     --a 'expectimax2-v4?drainHeal=1' --b 'expectimax2-v4?drainHeal=0' --teams file:runs/041-evidence/teams/check.json \
     --runs 2000 --master-suffix 041-dh1 --out runs/041-evidence/pairs
   ```
   Expected: no supported loss; the per-trainer tally and the move-use counts printed. `--self` first: 0 discordant pairs.
6. **Flip the default**; the replay test still passes (the v4 entry is unchanged, or the change is explained).
7. **Acceptance on both codes**: `acceptance.py` (B2 quick identical, snapshot identical).
8. **Gates**: `(cd sim && npm test)` and `uv run pytest -q --durations=25`.
