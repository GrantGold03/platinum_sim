# Tasks: The optimizer offers the field-effect moves with their items (044a)

**Input**: `specs/044-field-effect-offers/` (spec with clarifications Q1 to Q5, plan, research R1 to R10, data-model,
contracts/field-check.md, quickstart)

**Tests**: requested by the spec (SC-001 to SC-003 are unit-testable; the rest are measurements).

**Working rules**:
- Run measurements and suites alone: `pgrep -a -x node; pgrep -a pytest` must be empty first.
- Never edit `sim/`, `src/` or tracked docs while a run or suite is going; stage changes in the scratchpad.
- Read times from `date`, in US Eastern. Never pipe a gating command into `tail` or `head`.
- Wait on a background job by running the job itself in the background (never a `pgrep -f` loop).
- Stage only the files meant (never `.claude/scheduled_tasks.lock`, `held_items.md` or the owner's untracked `.specify/` files). Push
  every commit that touches code, with the attribution line on every commit.
- `sim/` is not edited by this feature (FR-012).

## Phase 1: Setup (pre-feature evidence, before any code change)

- [X] T001 Start `specs/044-field-effect-offers/validation-log.md` (both code hashes, the ledger version sha256:5fb6fea51f6ce310, the
      branch's code equal to `main` d135027). Copy 043's `specs/043-role-status-offers/scripts/acceptance.py` to
      `specs/044-field-effect-offers/scripts/acceptance.py` (`runs/044-evidence`, seed `044-ident`) with the sides `main`, `branch`,
      `branch-off` (`--no-field-offers`) on B2 quick and `check-main`, `check`, `check-off` on 043's check team
      (`runs/043-evidence/teams/check.json`'s six species), each printing the winner, levels, clear rate, every role-check entry (kind,
      member, moves, item, value, looks, verdict) with runs and wall time; keep `strip_volatile` and the snapshot; a `--compare` mode
      checking SC-003 (`branch-off` = `main`, `check-off` = `check-main`, without the volatile fields) and FR-013.
- [X] T002 Run alone, on the unchanged code: `acceptance.py --side main --workers 16` and `--side check-main --workers 16`; copy the
      results to `specs/044-field-effect-offers/evidence/pre/`. Log the times. Commit `docs(044a): pre-feature evidence and scripts`;
      push.

## Phase 2: Foundational (the switch-off, before any offer)

- [X] T003 Add `field_offers: bool = True` to `OptimizeRequest` in `src/platsim/optimizer/api.py`; `--no-field-offers` in
      `src/platsim/cli.py`; in `src/platsim/optimizer/run.py` put it in the job fingerprint and `provenance.optimizer.request` only when
      False (R7); pass it with `status_offers` through `_build_cands` and the rebuilds in `src/platsim/optimizer/allocation.py`. The field
      offers are active only when both `status_offers` and `field_offers` are on.
- [X] T004 Before any change to `candidates.py`, write `specs/044-field-effect-offers/scripts/capture_off_summaries.py` and run it on
      `main`'s code: today's `member_candidates(...).summary()` (status offers on) for Garchomp, Floatzel, Rotom and Blissey into
      `tests/fixtures/field_offers_off_summaries.json`, and today's `move_value` lists for every attack of the B2, benchmark, reference
      and check teams' species into `tests/fixtures/move_values_main.json`. Create `tests/unit/test_field_offers.py` with the switch-off
      tests (contract invariant 1): `member_candidates(..., field_offers=False)` matches the stored summaries; the fingerprint of a request
      without the option equals today's.

## Phase 3: User Story 1 — each member is offered the field sets it can use (P1)

**Goal**: weather valuation, sets under each weather, screen options, the scoring rule. **Independent test**: `uv run pytest
tests/unit/test_field_offers.py -q`, no battle.

- [X] T005 [P] [US1] Tests for the weather valuation (R2, R10) in `tests/unit/test_field_offers.py`: `move_value(..., weather=None)` is
      bit-identical to today's for every attack of the B2, benchmark, reference and check teams' species (against
      `tests/fixtures/move_values_main.json` from T004); under rain Floatzel's Waterfall is x1.5 and a Fire move x0.5; Thunder's
      accuracy factor 1.0 in rain and 0.5 in sun; Blizzard's 1.0 in hail; Solar Beam x0.5 in rain, sand and hail and its charge weight
      lifted in sun; a special move against a Rock-type League mon x2/3 in sand, a physical one unchanged.
- [X] T006 [US1] Implement `move_value(..., weather: str | None = None)` in `src/platsim/optimizer/candidates.py` per R2: the weather
      factors multiplied after today's product, with today's code path untouched when `weather is None`; constants
      `WEATHERS = ("rain", "sun", "hail", "sand")`, `WEATHER_MOVE_EFFECT`, `WEATHER_ROCK_EFFECT`, `WEATHER_ABILITY` read from the decomp
      effect and hold-effect names (R1).
- [X] T007 [P] [US1] Tests for the offers (R1, R3, SC-001): Floatzel offered Rain Dance (TM18) and Hail (TM07) weather sets, each the move
      plus three attacks re-ranked under the weather and held with Damp Rock / Icy Rock; Garchomp's Sandstorm by level-up only; a species
      that learns Sandstorm only by TM37 offered none (TM37 has 0 copies); a member whose ability sets weather w is not a setter of w;
      `weather_attacks[w]` has four attacks for every member and weather; Rotom's `screen_options` holds Reflect, Light Screen and both,
      each with Light Clay, best first; FR-009: no field set enters the screen's pool (`_member_options` and `_member_extra_options`
      in `run.py` return the same options with the field offers on and off); every weather set and screen option passes `realize` and the independent validator in a team
      (SC-002) for the B2, benchmark, reference and check teams' species.
- [X] T008 [US1] Implement the sets in `member_candidates` (`field_offers=True`) in `src/platsim/optimizer/candidates.py`: per weather,
      the attacks re-valued and run through `pool_by_marginal` / `rank_sets` / `choose_sets` (k = 1) with `_repaired`, giving
      `weather_attacks[w]` (four) and, for a learner, `weather_sets[w]` (the move plus three); `screen_options` (each learnable subset of
      {Reflect, Light Screen} plus the best 4 - k attacks); `MemberCandidates` fields of data-model.md; `summary()` adds them only when on;
      field sets are never added to the screened options (FR-009). Update the module docstring's step 8.
- [X] T009 [P] [US1] Tests for the scoring rule (R4): `g_w`, `s_w` on hand-computed coverage for Floatzel under rain; the League term
      positive for rain (Flint's Fire moves) and its sign for sun; the chip term for sand and hail from the League's non-immune mons
      (Rock, Steel, Ground, Sand Veil; Ice, Snow Cloak, Ice Body; Magic Guard) minus the team's; a weather with `V_w <= 0` for every setter
      is left out (spec story 1 scenario 2); screens: `R` and `LS` from the League's physical/special shares (50 / 40, Cynthia 5 / 18,
      weighted), and the option with the best value minus loss chosen; ties to the lower slot.
- [X] T010 [US1] Implement `field_plan(cands, team) -> FieldPlan` in `src/platsim/optimizer/candidates.py` (data-model.md: `weathers`
      ordered by value with their two best setters, `screen`, `league_terms`), and `field_set_item(weather | "screens")` returning the
      rock or Light Clay by hold effect. Run `uv run pytest tests/unit/test_field_offers.py tests/unit/test_role_offers.py -q` and the
      existing candidate tests (`tests/unit/test_marginal_coverage.py` and the other `tests/unit/test_*candidate*` files); log; measure
      the candidate build time per team with offers on and off (plan: 043 was 5.7 s).

## Phase 4: User Story 2 — the role check plays the field sets with their items (P1)

**Goal**: the field phase (FR-003a, FR-006, FR-007, FR-010). **Independent test**: unit tests on a fake pool; a quick run's entries
(T018, T020).

- [X] T011 [P] [US2] Tests for the weather team (R6) in `tests/unit/test_field_offers.py`: the setter holds its weather set and the rock;
      each teammate without status moves gets `weather_attacks[w]`; a teammate with a phase-1 status set keeps its status moves and has
      its attack slots refilled under the weather; items by 043's `role_set_item` rule (a Charcoal holder losing its Fire moves under rain
      gets its first candidate); a teammate whose re-ranked set needs a single-copy TM already used keeps its current set (`kept: true`);
      `team_changes` lists each slot's moves and items before and after; a two-setter team gives both setters the move and the rock, with
      TM18 used once (the second setter must learn Rain Dance by another source, else it is unbuildable and skipped).
- [X] T012 [US2] Implement `weather_team(winner, cands, weather, setters, led)` in `src/platsim/optimizer/run.py` (R6), realizing the team
      under the copy limits and returning the team and its `team_changes`.
- [X] T013 [P] [US2] Tests for the field phase on a fake pool (contract order and invariants 2 to 5) in `tests/unit/test_field_offers.py`,
      with a stubbed battle function returning constructed outcomes: phase-1 entries unchanged and first; weathers tried in value order;
      setter B tested after setter A whether or not A was adopted, on top of A when A was adopted; after an adoption the other weathers
      recorded `skipped: weather <w> adopted`; a member adopted in phase 1 never a setter (`skipped: member adopted in phase 1`); an
      unbuildable setter skipped and the next-placed member used; the screen setter not a member adopted as a weather setter; at most one
      weather, two setters, one screen setter in the final team; every entry carries the data-model.md keys.
- [X] T014 [US2] Implement `_field_check` in `src/platsim/optimizer/run.py`, called by `_role_check` after its loop when the field offers
      are on (R5, contracts/field-check.md): the current team's outcome cache carried over; 043's `sequential_verdict` and batch scheme on
      master `<seed>|setup`; the entries of data-model.md appended to the same `entries` list after phase 1's (stored in
      `ls_state["setup_check"]`, so resume works unchanged), their times in `entry_s`, progress as `prog("setup_check", ...)` (the
      web's ETA stage), and `winner_after_setup` checkpointed after the field phase. Update the module docstring's stage 5.
- [X] T015 [US2] Report (FR-010, R8): the field entries render in `src/platsim/report/` wherever role-check entries render (kind, weather
      or screens, item, value, setters, team changes, skips); one sentence on R4's scoring rule as search tuning in
      `provenance.optimizer.heuristics` (on only); an adopted rock or Light Clay carries its item source label in the member rows
      (FR-010); tests for both settings in `tests/unit/test_field_offers.py`.
- [X] T016 [US2] Run the existing optimizer and report tests (`uv run pytest tests/unit -q` and the optimizer integration tests by name,
      including `tests/integration/test_optimize_small.py`'s determinism test); fix a fixture only where a stored candidate summary gains
      the new keys, each listed in the validation log. Commit `feat(044a): field offers and the field phase`; push.
- [ ] T017 [US2] Run alone: `acceptance.py --side branch-off --workers 16` and `--side check-off --workers 16`; `--compare`: identical
      to `main` / `check-main` without the volatile fields (SC-003, FR-008). Also confirm `--no-status-offers` still reproduces the
      pre-043 result with the 043 test `tests/unit/test_role_offers.py`'s switch-off. Log.

## Phase 5: User Story 3 — accepted on both codes (P2)

- [ ] T018 [US3] Run alone: `acceptance.py --side branch --workers 16`; `--compare` against `main`: FR-013 (identical winner, levels and
      sets with no field set adopted, or a field set adopted and the final average level not higher); every field entry with its runs and
      wall time; the extra role-check time on B2 (FR-014). Log.
- [ ] T019 [US3] Run alone: `acceptance.py --side check --workers 16`; compare with `check-main`: the weathers and screens tested, setters,
      team changes, adoptions, final levels and the extra time (FR-014, SC-005). Log, with each adoption's or rejection's p-value.

## Phase 6: Polish

- [ ] T020 [P] README.md (FR-011): the field offers; the weather team (every teammate re-ranked); the two-phase role check, two setters
      per weather, one weather, one screen setter; R4's scoring rule as search tuning; not offered and why (TM37 post-game, Weather Ball,
      speed abilities not valued; the League's own weather abilities not scored); `--no-field-offers`; the measured cost.
- [ ] T021 [P] FUTURE-FEATURES.md (044a done; 044b next; any finding under "For the v4 retune"), RUN-STATE.md START HERE; fix the stale
      docstrings RUN-STATE lists for `run.py` (v2 named; "4 x confirm_min") since this feature edits that file; the validation log's
      summary.
- [ ] T022 Gates, alone: `git diff main -- sim/` empty (FR-012, FR-009), then `(cd sim && npm test)` and `uv run pytest -q
      --durations=25`; record in `specs/044-field-effect-offers/evidence/gates.txt` and the validation log. Commit `docs(044a): gates
      recorded`; push.
- [ ] T023 If FR-013, SC-003 and both gates pass: fast-forward `main` to the branch, push, record the merge in RUN-STATE. Otherwise report
      to the owner and stop.

## Dependencies

- T001 → T002 (pre-feature runs on unchanged code) → T003 → T004 → US1 (T005–T010) → US2 (T011–T017) → US3 (T018–T019) → Polish
  (T020–T023).
- Inside US1: T005 before T006; T007 before T008 (needs T006); T009 before T010 (needs T008).
- Inside US2: T011 → T012; T013 → T014 (needs T012); T015 after T014.

## Parallel examples

- T005, T007, T009 (test sections of one file, independent): written together before T006, T008, T010.
- T011 and T013 together before T012 and T014.
- T020 and T021 (docs) together after T019.

## Implementation strategy

MVP = US1 + US2 (the offers and the field phase), with the switch-off proving `main` is reproducible. US3 is measurement. 23 tasks,
under the size limit; if the work grows, the split line is the screens (T007's screen part, T009's screen part, the screen step of
T014) into their own feature.
