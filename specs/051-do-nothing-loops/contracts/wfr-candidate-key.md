# Contract: the `wFR` candidate key and the `noprog` count

## Candidate key (`sim/gauntlet.mjs`, `CANDIDATE_KEYS`)

- `expectimax2-v4?<keys>&wFR=<w>` sets the model option `wFR` to `<w>`.
- Accepted `<w>`: `^\d(\.\d{1,2})?$`, value ≤ 2, and a multiple of 0.05. Examples: `0.25`, `0.5`, `1`, `1.0`, `2`.
- Rejected (`invalid_policy`, "bad value for wFR"): `-0.1`, `2.05`, `0.33`, `abc`, empty. A repeated key is rejected as for every
  key.
- Without the key, the options are exactly today's (byte-identical decisions; FR-005).
- The v5 candidate with the weight: `expectimax2-v4?kPly2=2&hitClear=1&horizon=1&wFR=<w>`.

## `noprog` count (`specs/051-do-nothing-loops/scripts/noprog.py`)

- `stretches(log_lines, min_len=3) -> list[dict]` for one battle's log (a list of protocol lines). Pure; no I/O.
- `reduce_side(gauntlet_logs, trainers) -> dict` for one side: the `noprog` block in data-model.md.
- Same input, same output (deterministic; matchups sorted by turns, then names).
