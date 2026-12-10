# Quickstart: 046 validation

1. Node suite (inside `sim/`): `(cd sim && npm test)`. Expect all pass, including `hit_clear.test.mjs`, with the replay and
   determinism digests unchanged.
2. Knob parse: a gauntlet request with `player_policy: "expectimax2-v4?kPly2=2&hitClear=1"` runs; `hitClear=2` fails with
   `invalid_policy`.
3. Measurement, run alone (`pgrep -a -x node; pgrep -a pytest` empty first):
   `uv run python specs/046-move-hit-clear/scripts/acceptance.py identity` (SC-002), then `... panel` (SC-003 to SC-005), then
   `... report`. Results go in `runs/046-evidence/`, with copies in the spec's `evidence/`.
4. Gates: Node, then the full pytest (about 2 h). `git diff main --stat` shows only `sim/policy/expectimax2.mjs`,
   `sim/gauntlet.mjs`, the new test, the scripts and the docs.
