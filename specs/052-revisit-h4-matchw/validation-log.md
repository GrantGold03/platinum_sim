# Validation log: 052

## T001 inputs (2026-12-17)

- v5's and the reference's 2,000-gauntlet sides for all 8 teams are in `runs/051-evidence/sides/`. All 16 carry
  `sim_code_hash` `sha256:d136a6b8...`.
- 047's H = 4 sides exist for stall, heal and rain in `runs/047-evidence/sides/`.
- `runs/050-evidence/steps.json` is present.

## T002 to T004 the runner and the verdict test

`uv run pytest tests/unit/test_rev052_verdict.py -q`: **9 passed in 0.04s**. The cases include the ref rule both ways (−0.82
with its interval reaching −0.3 passes; an interval upper end of −0.6 fails), the gap rule, both comparisons, and `best()`'s ties.

**Dry check (no new battles):** the report code was run on 047's cached H = 4 sides against 051's bases:

| team | vs v5 (levels) | vs reference (levels) |
|---|---|---|
| stall | +2.750 [+2.167, +3.333] | +3.700 |
| heal | **−0.552 [−0.722, −0.381]** | −0.482 |
| rain | −0.013 | −0.062 |

If T005's control holds (the rerun equals 047's sides), H = 4 fails against v5 on heal by this rule, whatever the other teams
show. The panel still runs for the control and the other five teams.

## T005 H = 4 panel (2026-12-17, 10:52:32 to 11:17:16 AM EST; `runs/052-evidence/panel-h4.md`)

Controls:
- the bases were reused: all 16 carry the pool's hash `sha256:d136a6b8...`;
- H = 4 equals 047's sides gauntlet for gauntlet on stall (1,763), heal (1,474) and rain (1,704).

| team | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress turns per gauntlet (v5) | failed moves (v5) | gauntlets/s (v5) |
|---|---|---|---|---|---|
| b2thr | −0.008 [−0.044, +0.027] | −0.063 | 8.40 (8.63) | 11 (6) | 11.3 (12.4) |
| b2 | −0.029 | −0.020 | 0.53 (0.50) | 10 (1) | 13.1 (13.6) |
| check | −0.144 [−0.285, −0.003] | −0.070 | 0.95 (0.76) | 0 (1) | 12.0 (13.3) |
| stall | **+2.750 [+2.167, +3.333]** | +3.700 | 3.31 (4.50) | 6,061 (670) | 9.1 (11.0) |
| heal | **−0.552 [−0.722, −0.381]** | −0.482 | 2.62 (4.64) | 1,951 (454) | 9.3 (11.9) |
| rain | −0.013 | −0.062 [−0.122, −0.001] | 0.87 (0.88) | 7 (7) | 12.2 (13.8) |
| ref | −0.588 [−1.103, −0.073] (not supported past −0.5) | +0.294 | 2.48 (1.68) | 65 (58) | 11.8 (13.9) |
| bench | −0.126 | −0.184 | 1.65 (1.64) | 273 (258) | 11.3 (13.1) |

- **Against v5: FAIL on heal** (−0.552). The ref team's −0.588 is not a supported loss: its interval reaches −0.073 (clarify Q1).
  The stall gap narrows from 0.1705 to 0.047.
- **Against the reference: PASS.** The worst team is heal at −0.482, and the stall gap narrows from 0.2015 to 0.047.
- **Overall: FAIL.** H = 4 nearly closes the stall gap (+2.75 levels on stall) at a cost of 0.05 of a level past the limit on
  heal.
- No-progress turns fall on stall (4.50 to 3.31) and heal (4.64 to 2.62), while failed moves rise (mostly forced: 047's
  correction).
- Speed is 0.67 to 0.96 times v5's.
