# Tasks: 051, the Full Restore weight against do-nothing loops

**Input**: `spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/wfr-candidate-key.md`, `quickstart.md`.
**Tests**: requested by the spec (SC-001 to SC-003); written before the code they test.
**Rules**: measurements and suites run alone (`pgrep -a -x node; pgrep -a pytest` empty first); no edits to `sim/` or tracked docs
during a run; gating commands never piped; times from `date`, Eastern; every step logged in `validation-log.md`.

## Phase 1: Setup

- [X] T001 Create `specs/051-do-nothing-loops/validation-log.md` with the R0 to R2 diagnosis summary (times, controls, results,
  pointers to `evidence/diagnosis/`) and the clarify decisions (Q2; Q3 replacing Q1)

## Phase 2: Foundational

(none: the two stories' code is independent; US3 needs both)

## Phase 3: User Story 1 - The no-progress count (Priority: P1)

**Goal**: every side's counts carry `noprog` (FR-001 to FR-003) and `failed` includes `-immune` (FR-002).
**Independent test**: the hand-built logs give their stated stretches.

- [X] T002 [P] [US1] Write `tests/unit/test_noprog_count.py` (loads `specs/051-do-nothing-loops/scripts/noprog.py` by path, as
  `tests/unit/test_paired_policies.py` does): a 5-turn Wish loop log gives one stretch of 5 with the trainer and both actives;
  a log with poison `-damage` on `p2a` every turn gives none; a switch loop (player `switch` lines, trainer active unchanged, no
  `p2a` damage) gives one stretch; a 2-turn pause gives none (min length 3); a `-heal|p2a|...|[from] item: Full Restore` turn
  breaks a stretch; a `p2a` switch ends one; duplicated `|split|` lines do not double-count; the output is deterministic.
  Run it red (no module yet).
- [X] T003 [US1] Write `specs/051-do-nothing-loops/scripts/noprog.py`: `stretches(lines, min_len=3)` and `reduce_side(logs,
  trainers)` per research R4 and the contract; T002 green
- [X] T004 [US1] Write `specs/051-do-nothing-loops/scripts/fr051.py` part 1: imports `r0_baseline` (as `levels.py` does), sets
  `R0.SIDES = runs/051-evidence/sides`, wraps `R0.reduce_logs` so each side's `counts` also gets `noprog` (from `noprog.py`) and
  `failed` counts `-immune` too; the trainer per battle from the gauntlet result; mode `count-check`: v5 on heal's first 200
  seeds (scratch cache folder, no report) printing the top matchups, with Gardevoir vs Alakazam (Lucian) expected among them
  (US1 scenario 4 positive control; the full check comes with T009's reruns)

## Phase 4: User Story 2 - The weight as a candidate key (Priority: P1)

**Goal**: `wFR` settable per candidate (FR-004 to FR-007); without it, nothing changes.
**Independent test**: key parsing, identity at 0.1, and the diagnosis positions' flips.

- [X] T005 [P] [US2] Write `sim/test/wfr_key.test.mjs`: (a) `playerPolicyFor` accepts `wFR=0`, `0.25`, `1`, `1.0`, `2` and
  rejects `-0.1`, `2.05`, `0.33`, `abc`, empty and a repeated key with `invalid_policy` (contract); (b) the v5 candidate name with
  `&wFR=0.1` plays two full gauntlets (heal seeds from R0, `log: 'full'`) identical to `expectimax2-v5`, with a control that
  `&wFR=1` differs in at least one decision; (c) the Gardevoir position (heal R0 seed 17, Lucian turn 7) scores Wish highest at
  0.1 and an attack highest at 0.25; the Blissey position (stall seed 22, Cynthia turn 44) scores Stealth Rock highest at 0.5 and
  Toxic at 0.75 (research R2); the Roserade position (stall seed 11, Bertha turn 9) scores Toxic Spikes highest at every grid
  weight (US2 scenario 3, logged). Seeds come from `deriveSeed("v5-r0|<team>", i, 0)` (`sim/seeds.mjs`). The heal and
  stall worker teams are not under `sim/` (R0's teams are in the gitignored `runs/v5-r0/teams/`), so T005 first writes them to a
  fixture `sim/test/wfr_positions.json` (the R0 `team_requests` output for heal and stall, data only). Run red.
- [X] T006 [US2] Add `wFR` to `CANDIDATE_KEYS` in `sim/gauntlet.mjs` (matchW's parser shape: `^\d(\.\d{1,2})?$`, ≤ 2, multiple
  of 0.05; comment `// 051: the leaf's value per usable trainer Full Restore (v5 retune R3)`); T005 green
- [X] T007 [US2] US2 scenario 4 (hand-built leaf): in `sim/test/wfr_key.test.mjs`, a leaf with one usable Full Restore scored
  at w and at 0.1 differs by exactly -(w - 0.1) × the count of usable Full Restores (`_internal.leafValue` on a root state with
  `horizon` 0)
- [X] T008 [US2] Node suite inside `sim/` (`npm test`), alone: all pass, digests unchanged (SC-003 first half); log the count

## Phase 5: User Story 3 - Grid, choice, panel and verdict (Priority: P1)

**Goal**: the chosen weight and the verdict under the owner's rule, both ways (FR-008 to FR-010).
**Independent test**: the reports in `runs/051-evidence/`.

- [X] T009 [US3] `fr051.py` part 2, mode `grid`: on stall, heal and b2thr, run v5 (`expectimax2-v4?kPly2=2&hitClear=1&horizon=1`)
  and the reference (`expectimax2-v4?kPly2=2`) at 2,000, assert each equals 047's cached side gauntlet for gauntlet (print
  "identity ok"; stop if not); then the four weights; convert each against both bases with 050's `change()` and
  `runs/050-evidence/steps.json`; choose by FR-009; write `runs/051-evidence/grid.md/json` with rates, levels and intervals,
  `noprog` and `failed` counts, speed and the choice with its reason
- [X] T010 [US3] Run the grid alone (about 1 h; nothing else running); log start and end times, the identity result, every
  weight's rows and the choice in `validation-log.md`
- [ ] T011 [US3] `fr051.py` part 3, mode `panel --w <w>`: the remaining five teams (b2, check, rain, ref, bench) for v5, the
  reference and the chosen weight (identity-checked as in T009), plus the grid's three; both verdicts with 050's
  `setting_verdict()`; the stall gap; `noprog` before and after; speed; `runs/051-evidence/panel.md/json`. If no weight qualified
  in T010, the panel is skipped and the finding logged (FR-009)
- [ ] T012 [US3] Run the panel alone (about 40 min); log the verdict and both comparisons in `validation-log.md`; copy the grid
  and panel reports and the side summaries (no logs) to `specs/051-do-nothing-loops/evidence/`

## Phase 6: Polish

- [ ] T013 [P] README: the `wFR` key in the candidate-key list, 051's result and cost, test counts after the gates (FR-011)
- [ ] T014 [P] `docs/v4-retune-research.md` §2 C and §7: the cause (Full Restores), the result, and that the no-progress count is
  standard output (FR-011); FUTURE-FEATURES and RUN-STATE: 051's result and next (the 047 / 049 revisit)
- [ ] T015 Gates, alone: Node inside `sim/` (`npm test`), then the full `uv run pytest` (about 2 h); log both outputs' summary
  lines
- [ ] T016 Commit per phase and push; after both gates pass, merge `051-do-nothing-loops` into `main` and push

## Dependencies

- T001 first. US1 (T002 to T004) and US2 (T005 to T008) are independent. US3 (T009 to T012) needs T004 and T006, and T008 green.
- T013 and T014 after T012; T015 after T013 and T014; T016 last.

## Parallel opportunities

- T002 and T005 (different files, both red-first tests).
- T013 and T014.

## Implementation strategy

US1 and US2 together are the measurable change; US3 decides whether it helps. A null or failing result is recorded and merged
with the key in place and no version changed (as 048 and 049).
