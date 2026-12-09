# Tasks: The optimizer offers the drain and over-time heal moves, and Dream Eater beside a sleep move (045)

**Input**: `specs/045-drain-heal-offers/` (spec with clarifications Q1 to Q4, plan, research R1 to R10, data-model,
contracts/heal-check.md, quickstart)

**Tests**: requested by the spec (SC-001 to SC-003 are unit-testable; the rest are measurements).

**Working rules**:
- Run measurements and suites alone: `pgrep -a -x node; pgrep -a pytest` must be empty first.
- Never edit `sim/`, `src/` or tracked docs while a run or suite is going; stage changes in the scratchpad.
- Read times from `date`, in US Eastern. Never pipe a gating command into `tail` or `head`.
- Wait on a background job by running the job itself in the background (never a `pgrep -f` loop).
- Stage only the files meant (never `.claude/scheduled_tasks.lock`, `held_items.md` or the owner's untracked `.specify/` and
  `.claude/skills/speckit-assess-*` files). Push every commit that touches code, with the attribution line on every commit.
- `sim/` is not edited by this feature (FR-011). No wall time in any role-check entry (044a's trap).

## Phase 1: Setup (pre-feature evidence, before any code change)

- [X] T001 Start `specs/045-drain-heal-offers/validation-log.md` (code hashes, ledger version, the branch's code equal to `main`
      d1a7f5d). Copy `specs/044-field-effect-offers/scripts/acceptance.py` to `specs/045-drain-heal-offers/scripts/acceptance.py`
      (`runs/045-evidence`; 044a's seeds kept, so the `main` sides can be compared with 044a's runs) with the sides
      `main`, `branch`, `branch-off` (`--no-heal-offers`) on B2 quick and `check-main`, `check`, `check-off` on the check team
      (Roserade, Blissey, Gliscor, Milotic, Gardevoir, Lucario), each printing the winner, levels, clear rate and every role-check entry
      (kind, member, moves, item, value, score, looks, verdict); `--compare` checks SC-003 on both teams and FR-012 on B2, and prints the
      heal entries' time from state.json `setup_check_entries_s`.
- [X] T002 The `main` sides: if 044a's `runs/044-evidence/b2-branch` and `check-branch` results carry the same code hashes as `main`
      (d1a7f5d) and the same request, copy them as `main` and `check-main` and log the hash check; else run `--side main` and
      `--side check-main` alone (about 12 minutes each). Copy to `specs/045-drain-heal-offers/evidence/pre/`. Commit `docs(045):
      pre-feature evidence and scripts`; push.

## Phase 2: Foundational (the switch-off, before any offer)

- [X] T003 Add `heal_offers: bool = True` to `OptimizeRequest` in `src/platsim/optimizer/api.py`; `--no-heal-offers` in
      `src/platsim/cli.py`; in `src/platsim/optimizer/run.py` put it in the job fingerprint and `provenance.optimizer.request` only when
      False (R7); pass it through `_build_cands` and the rebuilds in `src/platsim/optimizer/allocation.py`; `member_candidates(...,
      heal_offers=True)`; the fake `member_candidates` in `tests/unit/test_marginal_coverage.py` accepts the keyword.
- [X] T004 Before any change to `candidates.py`, write `specs/045-drain-heal-offers/scripts/capture_off_summaries.py` and run it on
      `main`'s code: `member_candidates(...).summary()` for Milotic, Blissey, Gardevoir, Roserade and Garchomp at Lv 55 into
      `tests/fixtures/heal_offers_off_summaries.json`. Create `tests/unit/test_heal_offers.py` with the switch-off tests (contract
      invariant 1): `member_candidates(..., heal_offers=False)` matches the stored summaries; the fingerprint of a request without the
      option equals today's; with `heal_offers=False` the role check never calls the heal phase.

## Phase 3: User Story 1 — each member is offered the sets it can use (P1)

**Goal**: offers, sleep pairing, scoring. **Independent test**: `uv run pytest tests/unit/test_heal_offers.py -q`, no battle.

- [X] T005 [P] [US1] Tests (R1, R2, R4, R10, SC-001) in `tests/unit/test_heal_offers.py`: Milotic's `heal_moves` holds Aqua Ring;
      Gardevoir's holds Wish with no Big Root factor; Roserade's holds Leech Seed and Ingrain; Blissey's `sleep_offer` pairs its best
      sleep move with Dream Eater; a Dream Eater learner with no sleep move (Absol) has no `sleep_offer` and no Dream Eater in its pool;
      Garchomp has none of the fields filled; `status_group` of the four heal moves is still None; the attack pool and `chosen` of every
      named member equal the fixture's; Leech Seed's value is 0 against a constructed all-Grass League list.
- [X] T006 [US1] Implement in `src/platsim/optimizer/candidates.py`: `HEAL_EFFECTS` (R1 effect names), `heal_kind(move)`,
      `BIG_ROOT_FACTOR` from Big Root's param (30), `heal_value(member, move, br)` and `sleep_value(member, sleep_move, br)` per R4 (043's
      `STATUS_STAY`, `_can_inflict`, `_league_mons`, weights), `_heal_offers(...)` returning `heal_moves`, `sleep_offer` and
      `best_attacks` {1, 2, 3}; called at the end of `member_candidates` when `status_offers and heal_offers and pool`; new
      `MemberCandidates` fields (data-model.md) in `summary()` only when on; the module docstring's step 9.

## Phase 4: User Story 2 — the role check plays the heal and sleep sets (P1)

**Goal**: the heal phase. **Independent test**: the fake-pool tests below; one quick run in T014.

- [X] T007 [P] [US2] Tests for the set rule (R3) in `tests/unit/test_heal_offers.py`: a member with no status moves gets the move plus
      `best_attacks[3]` (sleep: sleep move + Dream Eater + `best_attacks[2]`); a member holding Recover + Toxic would keep one attack beside
      Recover, Toxic and Aqua Ring, so it is skipped (`skipped: fewer than two attacks`); a member holding Recover gets Recover, Aqua Ring and
      `best_attacks[2]`; a set already holding a sleep move adds only Dream Eater; under an adopted weather the attacks come from
      `weather_attacks[w][n]`.
- [X] T008 [US2] Implement `heal_set(member_spec, mc, weather, br_free)` in `src/platsim/optimizer/run.py` per R3 and R4 (value, loss,
      score; the best of the member's heal and sleep sets), and the item rule of R5 (`heal_item`: Big Root when free and raised, else
      `role_set_item` without Big Root).
- [X] T009 [P] [US2] Tests for the phase with a fake `play` and `wteam` (contract): members tested in score order, ties to the lower slot;
      each at most once; Big Root to the first adopted user and the next Big Root set falls back (its entry names the item and
      `big_root: false`); a refused team recorded `not buildable`; a member adopted in phase 1 still tested; phases 1 and 2's entries
      unchanged and before the heal entries; with `field` off the heal phase still runs after phase 1 (FR-007); no entry has a
      `seconds` key; an adopted set replaces the member in the returned winner (so result.json, the CSV and the spreadsheet report it
      by the existing path, FR-009).
- [X] T010 [US2] Implement `_heal_phase(play, winner, cands, levels, led, consts, wteam, weather, entries)` in
      `src/platsim/optimizer/run.py` and call it from `_role_check` after the field phase (or after phase 1 when `field` is off) when
      `req.heal_offers`; `_field_phase` returns the adopted weather (or the call site reads it from the entries) so the heal phase can use
      it; the docstring's stage 5; the provenance heuristics sentence (`run.py`, after 044a's) names the heal scoring rule as search
      tuning (FR-005).
- [X] T011 [US2] Extend `tests/integration/test_optimize_small.py`'s kind assertion to `heal` and `sleep`, still no `seconds` key.
- [X] T012 [P] [US2] Tests (SC-002): each member's best heal or sleep set for the B2 and check teams' species at Lv 55
      and 100 (the teams with learners of the moves) passes `validate()` (a list of violations, empty).
- [X] T013 Run `uv run pytest -q tests/unit/test_heal_offers.py tests/unit/test_field_offers.py tests/unit/test_role_offers.py
      tests/unit/test_marginal_coverage.py` alone; fix; commit `feat(045): heal and sleep-set offers and the heal phase`; push.

## Phase 5: User Story 3 — accepted on both codes (P2)

- [X] T014 [US3] Run alone: `acceptance.py --side branch`, `--side branch-off`, `--side check`, `--side check-off` (about 12 to 15
      minutes each), then `--compare`. Log SC-003 (both teams), FR-012 (B2), every heal entry and the extra time (FR-013) in
      `validation-log.md`; copy the results to `specs/045-drain-heal-offers/evidence/`. If a set was adopted, check its CSV member row names its moves and
      item and the validator passes (US2 scenario 5). If FR-012 fails, stop for the owner.
- [X] T015 [US3] README: a 045 section (the offers, the set rule, the scoring rule named as search tuning, Big Root's single copy and
      fallback, Dream Eater only beside the member's own sleep move, what is not offered), `--no-heal-offers`, a Known-limitations
      bullet if nothing is adopted.

## Phase 6: Polish

- [X] T016 [P] `docs/ARCHITECTURE.md`: the heal phase and its switch; FUTURE-FEATURES: 045 done and any finding for the retunes;
      RUN-STATE START HERE.
- [X] T017 Gates alone: `(cd sim && npm test)` (inside `sim/`) and `uv run pytest -q --durations=25` (about 2 h); `git diff main --
      sim/` empty; record in `specs/045-drain-heal-offers/evidence/gates.txt`; mark tasks; commit `docs(045): acceptance, README,
      gates`; push; merge to `main` without asking when FR-012 and both gates pass; push `main`.

## Dependencies

T001 → T002 (before any code change) → T003, T004 (before T006) → US1 (T005, T006) → US2 (T007 to T013) → US3 (T014, T015) → T016,
T017. Within a phase, [P] test tasks can be written beside their implementation task.

## Parallel examples

- US1: T005 (tests) beside T006 (code), different files.
- US2: T007, T009 and T012 (tests in `test_heal_offers.py`) beside T008 and T010 (`run.py`).

## Implementation strategy

MVP is US1 + US2 (the offers played by the role check); US3 is the acceptance and the merge rule. 17 tasks, one layer.
