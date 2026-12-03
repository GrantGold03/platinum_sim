# Tasks: Exact battle-player speedups (merge pre-key, damage-outcome memo, damage-table key)

**Input**: `specs/038-exact-policy-speedups/` (spec, plan, research R1 to R5, data-model, contracts, quickstart)

**Tests**: requested by the spec.

**Working rules**:
- Run measurements and suites alone: `pgrep -a -x node; pgrep -a pytest` must be empty first.
- Never edit `sim/` or `src/` while a run or suite is going.
- Read times from `date`, in US Eastern.
- Never pipe a gating command into `tail` or `head`.
- Stage only the files meant, push every code commit, and put the attribution line on every commit.
- The replay fixture is never re-recorded in this feature.

## Phase 1: Setup (before any code change)

- [X] T001 Start `specs/038-exact-policy-speedups/validation-log.md`. Record:
      - the before-values: code hashes, the ledger version, and the diff against `main` (empty);
      - the profile summary, with a pointer to `evidence/profile-REPORT5.md`.
- [X] T002 Make the baseline measurements on `main`'s code, alone. Save the outputs to `runs/038-evidence/bench/` and copy them to
      `evidence/`:
      - three runs of `node sim/bench.mjs --policy expectimax2-v4 --json`;
      - one run of `--policy expectimax2-v2 --json`;
      - one run of `uv run platsim bench --policy expectimax2-v4 --workers 16`;
      - the profile harness under Shift (`evidence/run_gauntlets.mjs --policy expectimax2-v4`).

      Record the medians and digests.

## Phase 2: Foundational

- [X] T003 In `sim/policy/expectimax2.mjs`:
      - add the control-mode scaffolding: `PLATSIM_X2_CHECK`, the exported `X2_CHECK_STATS` and a `x2Mismatch(msg)` helper that
        throws;
      - keep today's merge as `mergeReference(out)` and today's key as `dmgKeyReference(...)`, the references for the controls.

      In `sim/bench.mjs`, report `x2_check_stats` deltas when the control mode is on. Create `sim/test/policy_speedups.test.mjs` with
      the child-process runner (015's pattern). Run the replay test (unchanged). Commit `feat(038): control-mode scaffolding`; push.

## Phase 3: User Story 1 - The bucketed merge (Priority: P1)

- [X] T004 [US1] Implement F in `resolveTurn` (R1):
      - single live branch: return it;
      - otherwise count pre-keys, compute the full signature only for repeated pre-keys, and emit in first-appearance order with
        today's summation order;
      - in the control mode, compare with `mergeReference(out)` (same length, same branch objects in the same order, exactly equal
        `p`).
- [X] T005 [US1] Tests in `policy_speedups.test.mjs`:
      - constructed branches with equal pre-keys but different full signatures (a benched mon's HP) stay separate;
      - equal full signatures merge into the first one's position;
      - a mix keeps today's order;
      - the control mode on one battle per policy (v1, v2, v4; FR-005) reports mismatches 0 and `mergeChecks > 0`.
- [X] T006 [US1] Replay (v1, v2, v4) unchanged. Then three v4 bench runs alone; it is kept if the median is at least 1.01× T002's.
      Log it and make Commit `feat(038): bucketed end-state merge (F)`; push. If it is under 1.01×, try the numeric pre-key (R1); if
      still under, revert with a new commit and log.

## Phase 4: User Story 2 - The damage-outcome memo (Priority: P1)

- [X] T007 [US2] Before the memo, check every caller of `damageOutcomes` (`execMove`, `applyHit`, the matchup code) for writes to the
      list or its objects (R2). Copy where a caller writes, and record the finding.
- [X] T008 [US2] Implement E:
      - `X.outcomes` in `makeContext`;
      - entry ids assigned in `damageTable` when an entry is stored;
      - the lookup after `berry` is computed;
      - deep-freeze under `PLATSIM_AI_FREEZE=1`;
      - in the control mode, recompute and compare (`outcomeChecks`).
- [X] T009 [US2] Tests:
      - each key part distinguishes (HP, max HP, effect, berry);
      - two decisions share nothing;
      - the control mode on one battle per policy (mismatches 0) and the freeze guard (the replay test under `PLATSIM_AI_FREEZE=1` in
        a child process) pass;
      - positive control: a corrupted memo entry, through a test-only hook, is caught by the control mode.
- [X] T010 [US2] Replay unchanged. Three v4 bench runs; it is kept if the median is at least 1.01× the figure after US1. Log it and
      make Commit `feat(038): damage-outcome memo (E)`; push, or revert and log.

## Phase 5: User Story 3 - The damage-table key (Priority: P2)

- [X] T011 [US3] Implement I (R3): `dmgKeyParts` lists every part once. Try form (a), then (b) if (a) gains under 1%. In the control
      mode, build `dmgKeyReference` beside it and check one-to-one per decision (`keyChecks`).
- [X] T012 [US3] Tests:
      - the one-to-one control on one battle per policy (mismatches 0);
      - positive control: a key that drops one part (stages) is caught;
      - Metronome and Choice items still distinguish (a constructed state).
- [X] T013 [US3] Replay unchanged. Three v4 bench runs; it is kept if the median is at least 1.01× the figure after US2. Log it and
      make Commit `feat(038): compact damage-table key (I)`; push, or revert and log.

## Phase 6: User Story 4 - Measured and recorded (Priority: P2)

- [X] T014 [US4] On the final code, alone:
      - three v4 bench runs and one v2;
      - the 16-worker pool bench (the pool digest equals the single-process digest);
      - `PLATSIM_X2_CHECK=1` bench (all counters nonzero, 0 mismatches);
      - the profile harness under Shift.

      Record the ratios against T002 (SC-003: at least 1.05× single-process v4).
- [X] T015 [US4] Docs:
      - the validation log;
      - `README.md` (the run-time section: the new single-process and pool figures);
      - `FUTURE-FEATURES.md` section 7 (each item's measured gain; D and H left for 039; the order note);
      - the `RUN-STATE.md` START HERE.

## Phase 7: Polish & Gates

- [X] T016 Run the gates alone and record them in the validation log and `evidence/gates.txt`, with the README counts:
      - the vendored engine diff is empty;
      - the `sim` diff is as planned;
      - the hashes;
      - Node `npm test` exits 0;
      - the fast mode exits 0;
      - the full `uv run pytest -q --durations=25` exits 0, with its wall time against 037's 1 h 47 min.
- [ ] T017 Make the closing commit `docs(038): gates recorded; feature closed on its branch`; push. Then merge by the owner's rule
      (full pytest passed), push, record the merge in `RUN-STATE.md` and report. If SC-003 is missed, stop and report to the owner.

## Dependencies & Execution Order

- T001 and T002 come before any code. T003 comes before every story.
- US1, US2 and US3 run in that order, because each is measured against the figure before it. US4 comes after them. T016 and T017
  come last.

## Implementation Strategy

Each story is one commit with one measurement. A story that does not pay is reverted, which is not a failure. The feature succeeds
if SC-003 holds with the kept items.
