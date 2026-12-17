# Tasks: 052, revisit H = 4 and matchW ≤ 0.5 on the full panel

**Input**: `specs/052-revisit-h4-matchw/` (spec, plan, research, data-model, contracts/report.md, quickstart).

**Tests**: one unit test file for the verdict (plan; FR-006, clarify Q1).

## Phase 1: Setup

- [X] T001 Confirm the inputs exist: v5's and the reference's 2,000-gauntlet sides for all 8 teams in `runs/051-evidence/sides/`,
  047's H = 4 sides for stall, heal and rain in `runs/047-evidence/sides/`, and `runs/050-evidence/steps.json`. Record the
  check in `specs/052-revisit-h4-matchw/validation-log.md`.

## Phase 2: Foundational (the runner and the verdict)

- [X] T002 Write `tests/unit/test_rev052_verdict.py`, loading `specs/052-revisit-h4-matchw/scripts/rev052.py` by path, with
  hand-built 050-style rows. Cases:
  - a non-ref team at −0.51 levels fails;
  - at −0.49 it passes;
  - ref at −0.8 with interval upper end −0.3 passes;
  - ref with interval upper end −0.6 fails;
  - a gap that does not narrow fails;
  - the candidate passes only if both comparisons pass;
  - `best()` picks the largest stall gain against v5, with ties within 0.05 going to the faster candidate (R5), and returns
    none when nothing passes.
- [X] T003 Write `specs/052-revisit-h4-matchw/scripts/rev052.py` to contracts/report.md:
  - load 051's `fr051.py` (its `R0.reduce_logs` patch) and 050's `levels.py` by path;
  - `CANDS` (data-model);
  - `bases()` reuses 051's sides when the hash matches and otherwise reruns them into `runs/052-evidence/sides/` and requires
    equality with 051's sides (research R2);
  - the H = 4 control against 047's sides (R3);
  - `verdict()` and `best()` (R4, R5), pure;
  - `panel --cand` writes `panel-<cand>.md/json`, with the Lucian column;
  - `summary` writes `summary.md/json`;
  - `assert_idle` runs first.
- [X] T004 Run `uv run pytest tests/unit/test_rev052_verdict.py -q`, and paste the result into the validation log.

## Phase 3: User Story 1, H = 4 on all eight teams (P1)

**Independent test**: `panel-h4.md` has all eight teams in both comparisons, the three controls pass, and the verdict is stated.

- [X] T005 [US1] Run `rev052.py panel --cand h4`, alone, with its output in the scratchpad. Record the start and end times
  (Eastern), the controls, the table and the verdict in the validation log.

## Phase 4: User Story 2, matchW 0.1, 0.25 and 0.5 on all eight teams (P1)

**Independent test**: `panel-mw<w>.md` for each weight, with the verdict and speed.

- [X] T006 [US2] Run `rev052.py panel --cand mw0.25`, alone, and record it in the validation log, with its speed against v5's
  (expected 3.5 to 4 times slower: the control that the term is on, research R3).
- [X] T007 [US2] Run `rev052.py panel --cand mw0.1`, alone, and record it as in T006.
- [ ] T008 [US2] Run `rev052.py panel --cand mw0.5`, alone, and record it as in T006.
- [ ] T009 [US2] Run `rev052.py summary`, and record the passing list and the best (FR-006) in the validation log.

## Phase 5: User Story 3, the record (P2)

- [ ] T010 [US3] Copy `runs/052-evidence/*.md` and `*.json` (not the sides) and the run outputs into
  `specs/052-revisit-h4-matchw/evidence/`.
- [ ] T011 [US3] Update `README.md`, `docs/v4-retune-research.md` (§7 next steps, the 047 and 049 notes) and
  `docs/FUTURE-FEATURES.md` with each verdict, the gains and losses in levels, and the speed (FR-007). No player is registered
  (FR-008).

## Phase 6: Polish and gates

- [ ] T012 Confirm `git diff main --stat -- sim/ src/` is empty (FR-002, SC-005).
- [ ] T013 Node gate: `npm test` inside `sim/`, alone. Record the count.
- [ ] T014 Full pytest gate, alone. Record the counts and time.
- [ ] T015 Update RUN-STATE.md, commit, push, and merge to `main` after both gates.

## Dependencies

- T001 → T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009 → T010 → T011 → T012 → T013 → T014 → T015.
- There is no parallel work: measurements and suites run one at a time (FR-009).
- MVP: through T005 (H = 4's verdict).
