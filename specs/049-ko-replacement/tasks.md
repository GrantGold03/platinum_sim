# Tasks: The position score sees who the trainer sends in after a knockout (049, v5 retune R3a)

**Input**: `specs/049-ko-replacement/` (the spec with clarifications Q1 to Q3, the plan, research R1 to R6, the data model,
`contracts/match-weight-knob.md`, the quickstart)

**Working rules**: as in 047 and 048.
- Measurements and suites run alone. No edits to `sim/` or tracked docs during a run.
- Times come from `date`, in Eastern. No pipes on gating commands. Background jobs run through `run_in_background`.
- Never overwrite the `runs/v5-r0`, `046-evidence`, `047-evidence` or `048-evidence` caches.

## Phase 1: Setup

- [X] T001 Start `specs/049-ko-replacement/validation-log.md`: the base (`main` 6712323), the 2026-12-14 diagnosis (copy the
      scratchpad trace scripts `trace_cf.mjs`, `hybrid.mjs`, `dump_mime.mjs` and `hyb_log.mjs`, with their outputs, into
      `specs/049-ko-replacement/evidence/trace/`), and research R1 to R3.
- [X] T002 Write `specs/049-ko-replacement/scripts/acceptance.py` from 048's (research R6):
      - modes `identity`, `grid`, `choose`, `panel --w W` and `report [--w W]`;
      - caches in `runs/049-evidence/sides/`;
      - the FR-009 rule, with b2thr picking w and stall, heal and rain as loss screens;
      - `lost_at` per trainer and voluntary switches as columns;
      - panel arms: the reference, the base, `matchW=W`, `horizon=1`, and `matchW=W&horizon=1`.

## Phase 2: Foundational

- [X] T003 Add `matchW` to `CANDIDATE_KEYS` in `sim/gauntlet.mjs` (contract: a decimal from 0 to 2 in steps of 0.05; anything else
      undefined).

## Phase 3: User Story 1 - A knockout's score reflects the predicted replacement (P1)

- [X] T004 [US1] Write `sim/test/ko_replacement.test.mjs` (research R5, seven groups, including the `matchW` key parse) before the
      change; run it: red.
- [X] T005 [US1] In `sim/policy/expectimax2.mjs`, implement research R1 to R3 and add a header note:
      - factor `race(X, T, mm, foe)` out of `matchupScore`, keeping `matchupScore`'s results identical;
      - add the `matchW` term in `leafValue` (clone, `replaceFainted`, 047's horizon, the leaf, plus `w × clamp(race, -1, 1)`);
      - export `race` and `replaceFainted` in `_internal`.
      Run the new test: green.
- [X] T006 [US1] Run the Node suite inside `sim/` alone (FR-005: digests unchanged) and log it. Commit `feat(049)`; push.
- [X] T007 [US1] Run `acceptance.py identity` alone (SC-002: v4 with 0 discordant on b2 and stall against `main`) and log it.
- [X] T008 [US1] Write `specs/049-ko-replacement/evidence/trace/lucian.mjs` (US1 scenario 2). It re-scores the diagnosis position
      (b2thr seed index 45 onward: Lucian, Weavile vs Mr. Mime) at w = 0 and each grid w, with H = 0 and 1. Log the root scores.

## Phase 4: User Story 2 - Tune w (P1)

- [X] T009 [US2] Run `acceptance.py grid` in the background (alone), then `choose`. Log the grid, the losses at Lucian (SC-004),
      the voluntary switches, speed, and the chosen w with its reason (SC-003).

## Phase 5: User Story 3 - Panel and v5 verdict (P1)

- [X] T010 [US3] **Not run: FR-009 kept the knob off (see the validation log).** Run `acceptance.py panel --w <chosen>` in the background (alone), then `report --w <chosen>`. Copy the reports to
      `specs/049-ko-replacement/evidence/`. If FR-009 turned the knob off, mark this task and T011 as not run, with the reason.
- [X] T011 [US3] **Not run: FR-009 kept the knob off.** Log SC-005 (the v5 verdict for both candidates; b2thr, rain and the stall gap against the reference), SC-004's
      second half (the losses at Lucian for w with H = 1, against H = 1 alone), and SC-006 (speed).

## Phase 6: Polish

- [ ] T012 [P] Update the README (the player paragraph, the limitations, the v5 retune lines) and `docs/ARCHITECTURE.md` (the
      player row).
- [ ] T013 [P] Update FUTURE-FEATURES, `docs/v4-retune-research.md` §6 (the owner's R3 scoping, 2026-12-14) and §7, and RUN-STATE.
- [ ] T014 Run the gates alone: Node, then the full pytest in the background. Log both and update the README counts. Check
      `git diff main --stat`. Commit, push, and merge to `main` (the knob is off in v4, so the merge does not depend on the v5
      verdict); push.

## Dependencies

T001 and T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009 → T010 → T011 → T012 and T013 → T014.

## Implementation strategy

US1 is the MVP: the term exists, is tested, and leaves v4 unchanged. US2 tunes it, and US3 gives the verdict. Each story ends at a
logged checkpoint.
