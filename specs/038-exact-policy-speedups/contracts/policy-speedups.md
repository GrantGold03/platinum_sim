# Contract: exact battle-player speedups

- **Decisions**: for `expectimax2-v1`, `-v2` and `-v4`, every player choice, every per-decision trainer-AI draw count and every result
  digest equal the fixture in `sim/test/replay_prof_a.json`. The fixture is unchanged.
- **`PLATSIM_X2_CHECK=1`**: every merge is also computed the old way, every reused outcome list is recomputed, and every damage-table
  key is checked one-to-one against the old string key, per decision. A difference throws `Error('x2 check: ...')`.
  `X2_CHECK_STATS` counts the checks.
- **`PLATSIM_AI_FREEZE=1`**: memoised outcome lists are deep-frozen, so a write throws.
- **`node sim/bench.mjs`**: unchanged output, plus `x2_check_stats` when `PLATSIM_X2_CHECK=1`.
