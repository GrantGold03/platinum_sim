# Implementation Plan: Seeds-test timestamp flake

**Branch**: `032-seeds-test-timestamp` | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/032-seeds-test-timestamp/spec.md`

## Summary

`sim/test/seeds.test.mjs` compares two same-seed Showdown battle logs raw, including the wall-clock `|t:|<seconds>` lines,
so it fails when the two replays straddle a second boundary. The test will compare logs after `stripTimestamps`
(already exported by `sim/gauntlet.mjs:112`, prefix match on `|t:|`), keep its three strength assertions (same seed
equal, different seed different, `|turn|` present) on the stripped logs, and gain a self-check on fixed hand-made lines
that fails under the old raw comparison. One file changes; the engine and both code hashes are untouched.

## Technical Context

**Language/Version**: JavaScript (ES modules), Node as installed for `sim/` (the suite's existing runtime)

**Primary Dependencies**: `node:test`, `node:assert/strict`; `sim/showdown.mjs`, `sim/seeds.mjs`, `sim/gauntlet.mjs` (existing)

**Storage**: N/A

**Testing**: Node suite `cd sim && npm test` (`node --test test/*.test.mjs`); fast pytest `uv run pytest -m "not battle_sim"` — together the merge gate (owner's rule 2026-11-30: the full suite is required only when a change affects the battle worker, i.e. alters `sim_code_hash` or touches `src/platsim/sim/`; this feature does neither)

**Target Platform**: this Linux machine

**Project Type**: CLI/library (simulator and optimizer); this feature touches one test file only

**Performance Goals**: none; the test's run time stays about the same (it already plays three 10-turn battles)

**Constraints**: no change under `sim/` outside `sim/test/`, none under `src/`; `sim_code_hash` and `platsim_code_hash` equal `main`'s (`sim/test/` is excluded from the engine hash, `src/platsim/version.py:33`)

**Scale/Scope**: one test file, about 20 lines changed

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I Decomp is ground truth | No game data touched | Pass (not affected) |
| II Showdown is the engine | Engine untouched; Showdown's log format unchanged and only read | Pass |
| III Legality | No outputs change | Pass (not affected) |
| IV Reproducible evaluation | The required determinism test (same seed → same battle log) is kept and made reliable: it compares every seed-determined line; only wall-clock lines are dropped | Pass |
| V Verified claims, positive controls | The different-seed control is kept after stripping; the new self-check is itself shown failing against the old comparison (SC-001) before it is trusted | Pass |
| VI Reference-first speed | No speed change | Pass (not affected) |
| VII Competent human player | Player untouched | Pass (not affected) |
| Workflow | Goes through Spec Kit; local suites green and recorded in a validation log; RUN-STATE updated | Pass |

No violations; Complexity Tracking is empty.

## Project Structure

### Documentation (this feature)

```text
specs/032-seeds-test-timestamp/
├── plan.md              # This file
├── research.md          # Phase 0
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── checklists/requirements.md
├── validation-log.md    # written during implement
└── tasks.md             # /speckit-tasks
```

No `contracts/`: the feature exposes no interface; `stripTimestamps` is reused as is.

### Source Code (repository root)

```text
sim/
├── gauntlet.mjs            # stripTimestamps (read only, unchanged)
└── test/
    └── seeds.test.mjs      # the only code change
```

**Structure Decision**: edit `sim/test/seeds.test.mjs` in place; import `stripTimestamps` from `../gauntlet.mjs`
(eight test files already import from it).

## Post-design Constitution Check

Re-checked after research and design: unchanged, all pass. The design adds no file under the hashed trees.

## Complexity Tracking

None.
