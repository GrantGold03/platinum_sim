# Quickstart: validating 040

Check first that nothing else is running: `pgrep -a -x node; pgrep -a pytest` should print nothing.

1. **Unit cases**: `node --test sim/test/weather.test.mjs`. Every rule passes, and so do the knob and the engine comparisons.
2. **Replay**: `node --test sim/test/replay.test.mjs`. v1, v2 and v4 match the fixture. Before the default flips, v4 runs with the knob
   off.
3. **Key control**: `PLATSIM_X2_CHECK=1 node sim/bench.mjs --policy 'expectimax2-v4?weather=1'`. It reports 0 mismatches.
   `PLATSIM_AI_CHECK=1` the same way, also 0.
4. **Player check**, three teams on fresh seeds:
   ```
   uv run python specs/040-weather-in-player/scripts/paired_policies.py \
     --a 'expectimax2-v4?weather=1' --b 'expectimax2-v4?weather=0' --teams bench,ref,b2main --runs 2000 \
     --master-suffix 040 --out runs/040-evidence/pairs
   ```
   Expected: no supported loss, with the per-trainer tally printed. The pairing control (`--self`) shows 0 discordant pairs.
5. **Flip the default, then re-record v4**:
   `node sim/bench.mjs --policy expectimax2-v4 --record sim/test/replay_prof_a.json`. The replay test passes on the new fixture.
6. **Acceptance on both codes**: 037's `acceptance.py` and `equal_levels.py` (B2 quick, 2,000 pairs at equal levels), and the
   36-member snapshot.
7. **Gates**: the Node suite (`node --test sim/test/`) and the full pytest.
