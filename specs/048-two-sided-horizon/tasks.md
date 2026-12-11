# Tasks: The horizon counts both sides' attacks (048, v5 retune R2b)

**Input**: `specs/048-two-sided-horizon/` (spec with clarifications Q1 and Q2, plan, research R1 to R5, data-model,
contracts/horizon-attack-knob.md, quickstart)

**Working rules**: as in 047. Measurements and suites run alone. No edits to `sim/` or tracked docs during a run. Times from `date`
(Eastern). No pipes on gating commands. Background jobs via `run_in_background`. Never overwrite the `runs/v5-r0`, `046-evidence` or
`047-evidence` caches.

## Phase 1: Setup

- [X] T001 Start `specs/048-two-sided-horizon/validation-log.md`: the base (`main` 192069f), research R1 and R2.
- [X] T002 Write `specs/048-two-sided-horizon/scripts/acceptance.py` from 047's (research R5): modes `identity`, `grid`, `choose`,
      `panel --h N`, `report [--h N]`; caches in `runs/048-evidence/sides/`; FR-008 rule with loss screens on rain and b2thr; the move
      mix columns.

## Phase 2: Foundational

- [X] T003 Add `horizonAttack` (`0`/`1`) to `CANDIDATE_KEYS` in `sim/gauntlet.mjs`.

## Phase 3: User Story 1 - Each horizon turn includes both actives' attacks (P1)

- [X] T004 [US1] Write `sim/test/two_sided_horizon.test.mjs` (research R4, eight groups) before the change; run it: red.
- [X] T005 [US1] Add `horizonAttack` to `sim/policy/expectimax2.mjs` (research R1 and R2), called in `leafValue`'s 047 roll-forward
      before each `endOfTurn` when the knob is on. Add a header note and export it in `_internal`. Run the new test: green.
- [X] T006 [US1] Node suite inside `sim/` alone; log it. Commit `feat(048)`; push.
- [X] T007 [US1] `acceptance.py identity` alone (SC-002); log it.

## Phase 4: User Story 2 - Re-tune H (P1)

- [X] T008 [US2] `acceptance.py grid` in the background (alone), then `choose`. Log the grid, the move mix on heal (SC-004), speed,
      and the chosen H (SC-003).

## Phase 5: User Story 3 - Panel and v5 verdict (P1)

- [X] T009 [US3] `acceptance.py panel --h <chosen>` in the background (alone), then `report --h <chosen>`. Copy the evidence to **Not run: FR-008 kept H = 0 (see the validation log).**
      `specs/048-two-sided-horizon/evidence/`.
- [X] T010 [US3] Log SC-005 (the v5 verdict; b2thr and rain against the reference) and SC-006 (speed). **Not run: FR-008 kept H = 0 (see the validation log).**

## Phase 6: Polish

- [X] T011 [P] README (the player paragraph, limitations, the v5 retune lines); `docs/ARCHITECTURE.md` (the player row).
- [X] T012 [P] FUTURE-FEATURES, `docs/v4-retune-research.md` §7, RUN-STATE.
- [X] T013 Gates alone: Node, then the full pytest in the background; log both and update the README counts. Check
      `git diff main --stat`. Commit, push, and merge to `main` (the knob is off in v4, so the merge does not depend on the v5 verdict);
      push.

## Dependencies

T001 and T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009 → T010 → T011 and T012 → T013.
