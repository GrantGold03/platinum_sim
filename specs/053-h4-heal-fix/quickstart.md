# Quickstart: 053

Prerequisites: on branch `053-h4-heal-fix`; `pgrep -a -x node; pgrep -a pytest` empty; cached sides present
(`runs/051-evidence/sides/heal__expectimax2-v4_kPly2_2_hitClear_1_horizon_1__2000.json`,
`runs/052-evidence/sides/heal__expectimax2-v4_kPly2_2_hitClear_1_horizon_4__2000.json`).

## Phase A (read-only)

```sh
uv run python specs/053-h4-heal-fix/scripts/diag053.py replay      # both players, 2,000 heal gauntlets, decision logs
uv run python specs/053-h4-heal-fix/scripts/diag053.py report      # identity check, pairing, counts -> runs/053-evidence/diag.md
node specs/053-h4-heal-fix/scripts/diag053.mjs breakdown <g> <trainer> <turn>   # one position, H = 1 vs H = 4
```

Expected: identity `2000/2000 equal` for both players; `v5only` 428 and `h4only` 263 (from the cached sides); a leading kind with
its share. Then STOP for the owner (FR-012).

## Phase B (after approval)

```sh
node --test sim/test/                                              # new key tests + unchanged defaults
uv run python specs/053-h4-heal-fix/scripts/fix053.py identity     # reruns equal cached sides under the new hash
uv run python specs/053-h4-heal-fix/scripts/fix053.py grid         # if the fix has a strength
uv run python specs/053-h4-heal-fix/scripts/fix053.py panel        # eight teams, verdict
```
