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
