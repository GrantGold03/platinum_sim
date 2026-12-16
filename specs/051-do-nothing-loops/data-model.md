# Data model: 051

## Full Restore weight `wFR` (model option, now a candidate key)

- **Meaning:** the leaf's value per usable trainer Full Restore (`leafScore`: `v -= wFR * fr`).
- **Values:** today 0.1 (`V2_OPTS`, inherited by v4 and v5; v1 has no leaf weights). As a key: a decimal 0 to 2 in steps of 0.05
  (`0`, `0.25`, `1`, `1.5`); anything else is rejected with `invalid_policy` (FR-007).
- **Default:** absent key = the version's own value; no version's value changes (FR-012).

## Side (R0 cache entry, extended)

Unchanged fields: `team`, `key`, `policy`, `master`, `n`, `cleared`, `first_seeds`, `lost_at`, `wall_s`, `gauntlets_per_s`,
`sim_code_hash`, `end`, `counts` (`turns`, `attacks`, `status_moves`, `switch_*`, `moves`, `failed`).

New in `counts`:
- `failed` also counts `-immune` results (FR-002), keyed by move as before.
- `noprog`: `{ "min_len": 3, "stretches": int, "turns": int, "by_matchup": [[trainer, player_active, trainer_active, stretches,
  turns], ...] (top 10 by turns) }`.

## No-progress stretch

- **Fields:** gauntlet index, battle index, trainer, player's active and trainer's active at the start, first turn, length, the
  player's actions (move names, `switch>Species`).
- **Rules:** see research R4. Starts at the first turn without progress; ends at a turn with progress, a trainer switch, or the
  battle's end; kept only if its length is at least 3.

## Level change row (from 050, per team and base)

`team, base, cand, change, change_ci95, step, levels, levels_ci95, fails, approx` (050's `change()`), computed once against v5 and
once against the reference. A setting passes on a team when `fails` is false in both.

## Verdict

Per setting and base: 050's `setting_verdict()` (worst team, no team fails, stall gap before and after, gap narrows). The
setting passes only when both verdicts pass (clarify Q2).
