# Implementation Plan: 052, revisit H = 4 and matchW ≤ 0.5 on the full panel

**Branch**: `052-revisit-h4-matchw` | **Date**: 2026-12-17 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/052-revisit-h4-matchw/spec.md`. Clarified: Q1, the ref team fails a candidate only on
a supported loss; Q2, the matchW weights are 0.1, 0.25 and 0.5.

## Summary

This feature only measures; no player code changes. The plan:
- adds one runner, `specs/052-revisit-h4-matchw/scripts/rev052.py`, built on 051's `fr051.py`. It reuses 051's no-progress
  reduction, `rows_for`, the table and the report writer.
- reuses v5's and the reference's 2,000-gauntlet sides from `runs/051-evidence/sides/` when their code hash equals the pool's.
  Otherwise it reruns them and checks them against 051's sides.
- plays four candidates on the eight R0 teams, one candidate per invocation, H = 4 first:
  - v5 with H = 4;
  - v5 with matchW 0.1, 0.25 and 0.5.
- checks H = 4's sides on stall, heal and rain gauntlet for gauntlet against 047's cached H = 4 grid sides (the positive control).
- states each candidate's verdict under FR-006, with the ref team judged on a supported loss (Q1). The verdict is a small pure
  function with its own unit test.
- writes a summary that lists every passing candidate and names the best (the largest stall gain against v5).

## Technical Context

**Language/Version**: Python 3.14 (`uv`) for measurement; Node (`sim/`) unchanged.

**Primary Dependencies**:
- `specs/051-do-nothing-loops/scripts/fr051.py`: the patched `R0.reduce_logs` (noprog and `-immune`), `run`, `rows_for`,
  `table`, `fmt_lv` and `write_md`, loaded by path;
- `research/v5-retune/r0_baseline.py`: `run_side`, `team_requests`, `TEAM_ORDER`, `SIDES`, `assert_idle`, `eastern_now`;
- `specs/050-v5-register/scripts/levels.py`: `change`, `gap`, `steps`, `load_side`, `LIMIT`, `REF`, `V5_CAND`;
- `runs/050-evidence/steps.json`.

**Storage**:
- New sides go to `runs/052-evidence/sides/` (gitignored).
- The reports go to `runs/052-evidence/panel-<cand>.md/json` and `summary.md/json`. They are copied into
  `specs/052-revisit-h4-matchw/evidence/`.

**Testing**: `tests/unit/test_rev052_verdict.py` covers the verdict function: the ref rule, the other teams' point rule, the gap
and the "best" choice. The full pytest and the Node suite run at the gates.

**Target Platform**: this machine, 16 workers, local only.

**Performance Goals**: none. Expected wall time: H = 4 about 35 minutes; matchW about 80 minutes per weight, about 4 hours in all.

**Constraints**:
- No edit to `sim/` (FR-002).
- Runs one at a time, with `assert_idle` first (FR-009).
- No edits to `sim/` or tracked docs while a run is going.

**Scale/Scope**: 4 candidates × 8 teams × 2,000 gauntlets = 64,000 gauntlets.

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | no game rule or model change |
| II. Showdown engine | Pass | untouched |
| III. Legality | Pass | untouched |
| IV. Reproducible, honest | Pass | R0 seeds, paired on `first_seeds`; levels with 95% intervals; the rule, the weights and the "best" rule are stated before any run |
| V. Positive controls | Pass | the code hash check, or reruns, for v5 and the reference; H = 4 against 047's sides; the verdict's unit test has cases that must fail |
| VI. Reference-first | Pass | judged against v5 and the reference |
| VII. Competent player | Pass | the panel's levels are the owner's measure of play |

Post-design re-check: unchanged.

## Project Structure

### Documentation (this feature)

```text
specs/052-revisit-h4-matchw/
├── spec.md, plan.md, research.md, data-model.md, quickstart.md, tasks.md
├── contracts/report.md          # the report and verdict format
├── checklists/requirements.md
├── scripts/rev052.py            # the runner
├── evidence/                    # copies of the panel and summary reports, run logs
└── validation-log.md
```

### Source Code (repository root)

```text
tests/unit/test_rev052_verdict.py   # the verdict function (FR-006, clarify Q1)
README.md, docs/v4-retune-research.md, docs/FUTURE-FEATURES.md, RUN-STATE.md   # results (FR-007)
```

**Structure Decision**: the feature is one script and one unit test, as in 051. Nothing under `sim/` or `src/` changes.

## Complexity Tracking

None.
