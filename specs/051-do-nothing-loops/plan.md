# Implementation Plan: 051, the Full Restore weight against do-nothing loops

**Branch**: `051-do-nothing-loops` | **Date**: 2026-12-16 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/051-do-nothing-loops/spec.md` (clarified: Q2 both comparisons; Q3 the Full Restore
weight, replacing Q1).

## Summary

The do-nothing loops come from the trainer's Full Restores (research R1): the search correctly predicts that damage into Full
Restore range, or a status, makes the trainer heal, but it counts the spent Full Restore at only `wFR` = 0.1, so a stall that
keeps HP beats forcing the heal. The plan:
- makes `wFR` a candidate key (one entry in `CANDIDATE_KEYS`; no version changes);
- adds a no-progress count from the game logs to every side's counts;
- runs a grid of weights {0.25, 0.5, 0.75, 1.0} on stall, heal and b2thr against v5 and against the reference, choosing by FR-009;
- runs the chosen weight on the full panel and states the verdict under the owner's rule, both ways.

## Technical Context

**Language/Version**: Node (`sim/`); Python 3.14 (`uv`) for measurement.

**Primary Dependencies**:
- `sim/gauntlet.mjs` (`CANDIDATE_KEYS`, `parseCandidate`);
- `sim/policy/expectimax2.mjs` (`leafScore`'s `wFR`, unchanged; `scoreActions` for the position tests);
- `research/v5-retune/r0_baseline.py` (`run_side`, `team_requests`, `reduce_logs`, seeds, `SIDES`);
- `specs/050-v5-register/scripts/levels.py` (`change`, `setting_verdict`, `steps`, `load_side`) and `runs/050-evidence/steps.json`.

**Storage**: JSON side caches in `runs/051-evidence/sides/` (gitignored `runs/`); reports `grid.md/json`, `panel.md/json`
there, copied into `specs/051-do-nothing-loops/evidence/`.

**Testing**:
- Node: a new `sim/test/wfr_key.test.mjs` (key parsing, no-key identity, `wFR=0.1` equals v5, the Gardevoir and Blissey
  positions; built from a replayed gauntlet, as 050's test does).
- pytest: a new `tests/unit/test_noprog_count.py` (hand-built logs, US1 scenarios 1 to 3).
- Gates: the Node suite inside `sim/`, then the full pytest.

**Target Platform**: this Linux machine, local.

**Project Type**: simulator library + measurement scripts.

**Performance Goals**: none new; the key changes a constant, so speed is unchanged (measured anyway, SC-006). The count adds a
Python pass over logs the run already returns.

**Constraints**: without the key, byte-identical (FR-005); no version's `wFR` changes, no registration, no default change (FR-012);
no new game values.

**Scale/Scope**: three stories, two layers (one Node line, one Python script), about 16 tasks. Runs: about 33 sides, about 1.5 h;
gates about 2 h.

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | no game rule changes; the Full Restore prediction stays the decomp-ported trainer AI's and the leaf's TAI:4092 slot rule |
| II. Showdown engine | Pass | untouched |
| III. Legality | Pass | untouched |
| IV. Reproducible, honest | Pass | without the key byte-identical; the reruns must equal 047's caches; the grid and rule stated before the run; the cause and the rejected fixes recorded |
| V. Positive controls | Pass | the identity reruns; `wFR=0.1` equals v5; the count's hand-built logs, and the Gardevoir loop among heal's top matchups |
| VI. Reference-first | Pass | judged against v5 and the reference (clarify Q2) |
| VII. Competent player | Pass | a competent player makes the trainer spend its Full Restores and plays around their range (owner, 2026-12-16) |

Post-design re-check: unchanged.

## Project Structure

### Documentation (this feature)

```text
specs/051-do-nothing-loops/
├── spec.md, plan.md, research.md, data-model.md, quickstart.md
├── contracts/wfr-candidate-key.md
├── checklists/requirements.md
├── scripts/noprog.py          # the count (pure)
├── scripts/fr051.py           # grid, panel, report
├── evidence/diagnosis/        # R0 to R2 scripts and outputs
├── evidence/                  # grid and panel reports (copied from runs/051-evidence)
├── validation-log.md
└── tasks.md
```

### Source Code (repository root)

```text
sim/gauntlet.mjs                 # + wFR in CANDIDATE_KEYS
sim/test/wfr_key.test.mjs        # new
tests/unit/test_noprog_count.py  # new
research/v5-retune/r0_baseline.py  # unchanged; fr051.py wraps reduce_logs and sets SIDES
README.md, docs/v4-retune-research.md, RUN-STATE.md, FUTURE-FEATURES.md   # results
```

**Structure Decision**: the existing layout. The count lives with the feature's scripts, like 050's `levels.py`, and is tested
from `tests/unit` as 018's `paired_policies.py` is.

## Complexity Tracking

None.
