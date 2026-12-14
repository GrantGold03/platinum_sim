# Tasks: The v5 acceptance rule in levels, and registering expectimax2-v5 (050)

**Input**: `specs/050-v5-register/` (the spec with clarification Q1, the plan, research R1 to R5, the data model,
`contracts/expectimax2-v5.md`, the quickstart)

**Working rules**: as in 047 to 049.
- Measurements and suites run alone. No edits to `sim/` or tracked docs during a run.
- Times come from `date`, in Eastern. No pipes on gating commands. Background jobs run through `run_in_background`.
- Never overwrite the `runs/v5-r0` or `04x-evidence` caches.

## Phase 1: Setup

- [ ] T001 Start `specs/050-v5-register/validation-log.md`: the base (`main` 70e74de), the owner's restated rule, clarify Q1, and
      research R1 to R4.
- [ ] T002 Write `specs/050-v5-register/scripts/levels.py` (research R1 to R3):
      - mode `calibrate`: lowered team copies in `runs/050-evidence/teams/`, legality with fallback (FR-002), and sides in
        `runs/050-evidence/m1-sides/`;
      - mode `judge`: steps, the v5 verdict (FR-004) and the history in levels (FR-008), written to
        `runs/050-evidence/levels-report.{md,json}`;
      - mode `identity`: `expectimax2-v5` against the candidate on b2 and stall, 200 each, and v4 against `main`'s R0 sides.

## Phase 2: User Story 1 - Points per level (P1)

- [ ] T003 [US1] Run `levels.py calibrate` in the background (alone). Log each team's step with its interval, any fallback, and
      the b2thr check against R0's calibration (SC-001).

## Phase 3: User Story 2 - The v5 verdict (P1)

- [ ] T004 [US2] Run `levels.py judge`. Copy the report to `specs/050-v5-register/evidence/`. Log every team's change in levels,
      the stall gap and the verdict (SC-002).

## Phase 4: User Story 3 - Register expectimax2-v5 (P1; only if T004 passes)

- [ ] T005 [US3] Write `sim/test/v5_registration.test.mjs` (research R5) before the change; run it: red.
- [ ] T006 [US3] Add `EXPECTIMAX2_V5`, `V5_OPTS` and `expectimax2v5` to `sim/policy/expectimax2.mjs` (with a header note), and
      register it in `sim/gauntlet.mjs`. Run the new test: green.
- [ ] T007 [US3] Run the Node suite inside `sim/` alone (FR-006: digests unchanged) and log it. Commit `feat(050)`; push.
- [ ] T008 [US3] Run `levels.py identity` alone (SC-003, SC-004) and log it.
      If T004 fails, mark T005 to T008 as not run, with the reason.

## Phase 5: User Story 4 - The history in levels (P2)

- [ ] T009 [US4] From T004's report, log 046 to 049's results in levels, and which settings would pass the restated rule (SC-005).

## Phase 6: Polish

- [ ] T010 [P] Update the README: the player list with `expectimax2-v5` (default unchanged), the restated rule and the calibration.
- [ ] T011 [P] Update `docs/v4-retune-research.md`: in §6, the restated rule replaces 2026-12-09's, which is kept as history (FR-007);
      add §7's result.
- [ ] T012 [P] Update FUTURE-FEATURES (next: the do-nothing-moves fix), the ARCHITECTURE player row, and RUN-STATE.
- [ ] T013 Run the gates alone: Node, then the full pytest in the background. Log both and update the README counts.
- [ ] T014 Check `git diff main --stat`. Commit, push, merge to `main`, and push.

## Dependencies

T001 and T002 → T003 → T004 → (T005 → T006 → T007 → T008, if T004 passes) → T009 → T010 to T012 → T013 → T014.
