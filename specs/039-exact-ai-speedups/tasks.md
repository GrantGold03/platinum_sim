# Tasks: Exact trainer-AI speedups (D, H)

**Working rules**: as in 038:
- measurements and suites alone, with no edits to `sim/` during a run;
- times from `date`;
- interleaved A/B pairs are the figure of record;
- every code commit pushed, with the attribution line.

## Phase 1: Setup

- [ ] T001 Start `validation-log.md` with the before-values (hashes, ledger) and the profile pointers
      (`evidence/profile-D-callers.txt`, `profile-H-callers.txt`).
- [ ] T002 Write the A/B script `runs/039-evidence/bench/ab.sh A B N`: swap the changed `sim/ai` files between two saved code
      states, run N interleaved v4 bench pairs, and restore and verify the working copy.

## Phase 2: User Story 1 - D, constants hoisted (P1)

- [ ] T003 [US1] Add `hoisted(C, build)` in `sim/ai/constants.mjs`: a WeakMap per table and a last-table fast path.
- [ ] T004 [US1] Use records in `calcdamage.mjs` (calcDamage's case labels and types; moveType), `adapter.mjs` (battlerAbility,
      moveEffectsMask), `cmds/battler.mjs` (battlerSpeed, LoadBattlerAbility) and `choose.mjs` (checkInvalidMoves).
- [ ] T005 [US1] Tests in `sim/test/ai_speedups.test.mjs`:
      - every record field equals `C.get(name)`;
      - a second (cold) table gets its own record;
      - positive control: a wrong field is detected.
- [ ] T006 [US1] Run replay, AI golden and the adapter tests. Then five A/B pairs against `main`'s code. Keep the story if the median
      ratio is at least 1.01, and commit and push it; otherwise revert. Log the result.

## Phase 3: User Story 2 - H, battler reads per decision (P1)

- [ ] T007 [US2] Memoise `moveEffectsMask` and `battlerAbility` per battler in `createAdapter`, reset in `beginDecision`; under
      CHECK, recompute and compare (`CHECK_STATS.checks`); add `_corruptBattlerMemo` for tests.
- [ ] T008 [US2] Tests:
      - CHECK on one Aaron battle per policy has `checks > 0` and 0 mismatches;
      - a changed effect between decisions is seen;
      - the positive control is reported under CHECK and ignored without it.
- [ ] T009 [US2] Run replay and the adapter tests, then five A/B pairs against the code after US1. Keep or revert, commit, log.

## Phase 4: User Story 3 - Measured (P2)

- [ ] T010 [US3] Final batch against `main`'s code:
      - five v4 pairs, v2, the pool and Shift on both sides;
      - `PLATSIM_AI_CHECK=1` on the full set.
- [ ] T011 [US3] Docs: the validation log, README (039 table), FUTURE-FEATURES section 7, and RUN-STATE.

## Phase 5: Gates and merge

- [ ] T012 Gates, alone, into `evidence/gates.txt`: the engine diff, hashes, the Node `npm test` and the full pytest.
- [ ] T013 Make the closing commit, merge to `main` by the owner's rule, push, and record. If SC-003 is missed, stop and report.

## Dependencies

T001 and T002 come first, then US1, then US2 (each measured against the state before it), then US3, then T012 and T013.
