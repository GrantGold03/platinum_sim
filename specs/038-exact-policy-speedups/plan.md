# Implementation Plan: Exact battle-player speedups (merge pre-key, damage-outcome memo, damage-table key)

**Branch**: `038-exact-policy-speedups` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/038-exact-policy-speedups/spec.md`

## Summary

All three changes are in `sim/policy/expectimax2.mjs`. Each is one commit, measured on its own, and reverted if it gains under 1%
(clarified).

- **F (US1)**: in `resolveTurn`, after dropping the zero-weight branches:
  - with a single live branch, return it as is;
  - otherwise build a pre-key per branch (`turn|activeIdx0,hp0,status0|activeIdx1,hp1,status1`), count the pre-keys, compute
    `signature()` only for branches whose pre-key count is above 1, and merge those by the full key. Branches with a unique pre-key
    pass through unmerged.

  The output order must be today's: the first-seen order of merged keys over the live branches (R1).
- **E (US2)**: `X.outcomes`, a per-decision Map on the decision context, keyed `(damage-table entry id, t.hp, t.maxhp, effect, berry)`.
  The entry id is a small integer assigned when `damageTable` stores an entry in `X.dmg`, and `null` tables are not memoised. Lists
  are deep-frozen under `PLATSIM_AI_FREEZE=1`.
- **I (US3)**: the `damageTable` key becomes a compact key of the same parts, built from integers (R3). Every part is listed in one
  helper, `dmgKeyParts`.
- **Control modes**: `PLATSIM_X2_CHECK=1` runs today's merge beside F, recomputes every reused outcome list for E, and builds the old
  string key beside the new one for I, checking a one-to-one mapping per decision. Any difference throws, and counters go to
  `X2_CHECK_STATS`. The default Node suite runs one battle per policy with the control mode on, in a child process (015's pattern,
  `ai_adapter.test.mjs`).

## Technical Context

**Language/Version**: Node v22 (`sim/`); Python 3.12 (`uv`) for `platsim bench`

**Primary Dependencies**: `sim/policy/expectimax2.mjs` (`resolveTurn`, `signature`, `damageOutcomes`, `damageTable`, `makeContext`);
`sim/bench.mjs`; `sim/test/replay.test.mjs` with `replay_prof_a.json`; the profile harness (`evidence/run_gauntlets.mjs`,
`hooks5.mjs`)

**Storage**: `runs/038-evidence/` (local), with copies in `specs/038-exact-policy-speedups/evidence/`

**Testing**: the replay test (v1, v2, v4, unchanged fixture); new `sim/test/policy_speedups.test.mjs` (the constructed merge cases,
the control-mode child process for each item, the freeze guard, the key one-to-one check, a positive control that a corrupted memo
is caught); Node suite, fast mode, full pytest

**Target Platform**: this machine, single process and 16 workers, measurements alone

**Project Type**: CLI/library

**Performance Goals**: v4 single process at least 1.05× the same-session `main` (SC-003); each kept item at least 1% on its own

**Constraints**: byte-identical decisions; no new state fields that enter `signature()`; vendored engine untouched

**Scale/Scope**: four stories, one source file plus a test, about 20 tasks

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | no game rule changes |
| II. Showdown is the engine | Pass | untouched |
| III. Legality | Pass | untouched |
| IV. Reproducible | Pass | byte-identical decisions, proven by the replay fixture |
| V. Positive controls | Pass | control modes plus a corrupted-memo positive control; each item must justify itself (≥ 1%) |
| VI. Reference-first | Pass | the old computations stay as the control mode's reference; before and after times recorded |
| VII. Competent player | Pass | no decision changes |

## Project Structure

```text
specs/038-exact-policy-speedups/  plan.md research.md data-model.md quickstart.md contracts/ evidence/ tasks.md validation-log.md
sim/policy/expectimax2.mjs        F (resolveTurn merge), E (damageOutcomes memo), I (damageTable key), control mode, X2_CHECK_STATS
sim/bench.mjs                     report X2_CHECK_STATS deltas when PLATSIM_X2_CHECK=1 (as it does for CHECK_STATS)
sim/test/policy_speedups.test.mjs NEW
```

## Phase 0: Research — [research.md](research.md) R1 to R5. Phase 1: [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md).

## Post-design Constitution Check

Unchanged: all pass.

## Complexity Tracking

None: four stories within the size guideline, the measurement story included.
