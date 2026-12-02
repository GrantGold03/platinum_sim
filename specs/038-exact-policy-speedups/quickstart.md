# Quickstart: validating feature 038

1. **Before any change** (alone): three runs of `node sim/bench.mjs --policy expectimax2-v4 --json`, one of `--policy expectimax2-v2`,
   `uv run platsim bench --policy expectimax2-v4 --workers 16`, and the profile harness under Shift. Record them all.
2. **After each story's commit**: `(cd sim && node --test test/replay.test.mjs test/policy_speedups.test.mjs)`, then three runs of the
   v4 bench. Keep the story if it gains at least 1%; otherwise revert it.
3. **Control modes**: `PLATSIM_X2_CHECK=1 node sim/bench.mjs --policy expectimax2-v4` must show mismatches 0 and nonzero checks.
   `PLATSIM_AI_FREEZE=1` with the replay test must pass.
4. **After all stories**: the pool bench, the profile harness, the Node suite, the fast mode and the full pytest.
