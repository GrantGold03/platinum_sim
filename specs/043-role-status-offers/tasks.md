# Tasks: The optimizer offers status moves by each species' role

**Input**: `specs/043-role-status-offers/` (spec, plan, research R1 to R10, data-model, contracts/role-check.md, quickstart)

**Tests**: requested by the spec (SC-001 to SC-003 are unit-testable; the rest are measurements).

**Working rules**:
- Run measurements and suites alone: `pgrep -a -x node; pgrep -a pytest` must be empty first.
- Never edit `sim/`, `src/` or tracked docs while a run or suite is going; stage changes in the scratchpad.
- Read times from `date`, in US Eastern. Never pipe a gating command into `tail` or `head`.
- Wait on a background job by running the job itself in the background (never a `pgrep -f` loop).
- Stage only the files meant. Push every commit that touches code, with the attribution line on every commit.
- `sim/` is not edited by this feature (FR-015).

## Phase 1: Setup (pre-feature evidence, before any code change)

- [X] T001 Start `specs/043-role-status-offers/validation-log.md` (both code hashes, the ledger version sha256:5fb6fea51f6ce310, the
      branch's code equal to `main` 9ab976b). Copy 042's `acceptance.py` to `specs/043-role-status-offers/scripts/acceptance.py`
      (`runs/043-evidence`, seed `043-ident`) and give it the sides `main`, `branch`, `branch-off` (`--no-status-offers`) and `check` (a
      quick run on the six species of `runs/042-evidence/teams/check.json`), each printing the winner, levels, clear rate, the
      setup/role-check entries with runs and wall time; keep `strip_volatile` and the snapshot; a `compare` mode that checks FR-014
      and SC-003. Copy `paired_policies.py` and `build_check_team.py` from 042's `scripts/`.
- [X] T002 Run alone, on the unchanged code: `acceptance.py --side main --workers 16` (B2 quick) and `--side check` (named
      `check-main`); copy the results to `specs/043-role-status-offers/evidence/pre/`. Log the times. Commit `docs(043): pre-feature
      evidence and scripts`; push.

## Phase 2: Foundational (the switch-off, before any offer)

- [X] T003 Add `status_offers: bool = True` to `OptimizeRequest` in `src/platsim/optimizer/api.py`; `--no-status-offers` in
      `src/platsim/cli.py`; in `src/platsim/optimizer/run.py` put it in the job fingerprint and `provenance.optimizer.request` only when
      False (research R8); check `src/platsim/web/` for a request-options list and add it there only if one exists (log the finding).
- [X] T004 Create `tests/unit/test_role_offers.py` with the switch-off test (contract invariant 6): `member_candidates(...,
      status_offers=False)` gives a `summary()` equal to today's for Garchomp, Blissey and Gliscor (today's summaries captured from `main`
      into `tests/fixtures/role_offers_off_summaries.json` by a one-off script in `specs/043-role-status-offers/scripts/`), and the request's
      fingerprint without the option equals today's.

## Phase 3: User Story 1 — each member is offered the sets its role calls for (P1)

**Goal**: roles, offered moves, values and role sets in the candidates. **Independent test**: `uv run pytest
tests/unit/test_role_offers.py -q` with no battle.

- [X] T005 [US1] Tests for the role rule (R2) in `tests/unit/test_role_offers.py`: Garchomp, Infernape, Weavile, Rotom attacker;
      Gliscor, Milotic, Snorlax bulky; Blissey, Umbreon support; Azumarill and Medicham attacker through the doubling (`doubled_by`
      set); the 88 final-stage legal species split 51 / 23 / 14.
- [X] T006 [US1] Implement `role_of(species) -> dict` (`role`, `offence`, `bulk_max`, `doubled_by`) and the constants
      `ROLE_BULKY_MIN = 80`, `DOUBLING_ABILITIES`, `ROLE_BOUND = {"attacker": 2, "bulky": 3, "support": 3}` in
      `src/platsim/optimizer/candidates.py`.
- [X] T007 [US1] Tests for the groups (R1): each group's effects read from `sim/policy/expectimax2.mjs` (`SELF_BOOSTS`, `FOE_DROPS`
      `_2` keys) plus the fixed ones; Roar, Whirlwind, the one-stage drops, Leech Seed, Ingrain, Aqua Ring, Wish, Dream Eater, weather,
      Reflect, Light Screen, Spikes, Taunt, Substitute never in a group; the positive control: Raichu's Thunder Wave (through Pichu) and
      Gardevoir's Calm Mind (through Kirlia) found, Luxray's Thunder Wave not (TM73 post-game).
- [X] T008 [US1] Implement `status_group(move) -> str | None` and `offered_status_moves(legal) -> dict[group, list[move]]` in
      `src/platsim/optimizer/candidates.py`, parsing the player's tables as `expectimax_self_boosts()` does.
- [X] T009 [US1] Tests for the values (R3): Blissey's Toxic beats Sing; Stealth Rock's value equals the hand sum over the League
      (Aaron's Yanmega and Vespiquen 1/2, Flint's Fire types and Togekiss 1/4, Bertha's resisted ones 1/16 or 1/32 per the type chart);
      no League mon has Magic Guard (from `trainers.json` `ability`); Toxic Spikes halved for Aaron (Drapion) and Cynthia (Roserade);
      a status move scores 0 against an immune opponent (Toxic vs Scizor, Bronzong; Thunder Wave vs Gliscor, Hippowdon).
- [X] T010 [US1] Implement `status_value(const_member, move, level) -> float` (R3: inflict, rocks, tspikes, drop2; heal and protect
      by fixed order; setup by `boost_score`), using each League mon's own ability from `trainers.json`, in
      `src/platsim/optimizer/candidates.py`; a move whose value is 0 (no League mon affected) is not offered (spec Edge Cases).
- [X] T011 [US1] Tests for the role sets (R4, contract invariants 1 to 5): Garchomp's sets each have at most 1 status move and 3
      attacks, its first is today's setup set; Blissey's first Support set is {Softboiled, Toxic, Protect, Stealth Rock}; Gliscor's sets
      have at most 2 status moves; every set's moves legal at the reference level (`MS.sources`); sets of a member differ in a status
      move; at most six shapes kept; a species with no offered status move gets none and a reason; Roserade's Toxic Spikes (through
      Roselia, Lv 28) appears in a role set with a `pre_evo_level_up` source; SC-002: every role set of the species of the benchmark,
      reference, B2 and check teams and Blissey passes `realize` and the independent validator in a team.
- [X] T012 [US1] Implement the shapes `ROLE_SHAPES` and the role-set builder in `member_candidates` (new keyword `status_offers=True`):
      attacks by the best-coverage subset with `_repaired`; `MemberCandidates.role`, `role_sets`, `status_values`; `summary()` adds them
      only when on; `setup_moveset` unchanged (an Attacker's first shape is it). Update the module docstring's step 6 in
      `src/platsim/optimizer/candidates.py`.
- [X] T013 [US1] Pass `req.status_offers` through `_build_cands` (pass A and B) and the allocation's rebuilds in
      `src/platsim/optimizer/run.py` and `src/platsim/optimizer/allocation.py`; run `uv run pytest tests/unit/test_role_offers.py -q` and
      the existing candidate tests (`tests/unit/test_marginal_coverage.py` and the other `tests/unit/test_*candidate*` files); log.

## Phase 4: User Story 2 — the optimizer tests the role sets (P1)

**Goal**: the role check. **Independent test**: unit tests of the rule; a quick run's entries (T019, T022).

- [X] T014 [P] [US2] Tests in `tests/unit/test_role_offers.py`: the sequential rule `sequential_verdict(looks)` on constructed
      outcomes (adopt at p < 0.05 when ahead; stop at p >= 0.5; stop when not ahead; four batches at most; a tie never adopts); the item
      rule R7 (a Charcoal holder whose role set keeps no Fire move gets the set's first candidate; a Sitrus Berry holder keeps it);
      `_paired` with a start index reproduces seeds i in [N, 2N); FR-006: a constructed team whose two members' role sets both need
      TM76 (and two needing TM06) builds the first and records the second as "not buildable ... skipped", not counted toward the bound.
- [X] T015 [US2] Implement in `src/platsim/optimizer/run.py`: `_paired(..., start=0)`; `sequential_verdict`; the current team's
      outcomes cached by batch while it is unchanged; `role_set_item(member, role_set, led)` (R7).
- [X] T016 [US2] Implement the role check in the `level_search` stage of `src/platsim/optimizer/run.py` (R5, R6): per member in slot
      order, shapes in order, at most `ROLE_BOUND[role]` tested, skips not counted; the setup set one fixed batch (today's entry plus
      `kind`, `role`, `shape`, `item`, `batches`); role sets sequential with `looks`; first adoption ends the member; with
      `status_offers=False` the loop and entries are today's exactly. Update the module docstring's stage 5.
- [X] T017 [US2] Report: `role` in the member rows and the prune summaries; one sentence on roles, shapes and the scoring rule in
      `provenance.optimizer.heuristics` (on only); the CSV's member rows gain a `Role` column (on only) in `src/platsim/report/`; tests
      in `tests/unit/test_role_offers.py` (or the existing report test file) for both settings.
- [X] T018 [US2] Run the existing optimizer and report tests (`uv run pytest tests/unit -q` and the optimizer integration tests by
      name, including `tests/integration/test_optimize_small.py`'s determinism test, extended to assert that every setup-check entry
      carries `kind`); fix a fixture only where a stored candidate summary gains the new keys, each listed in the validation log. Commit
      `feat(043): role offers and the role check`; push.
- [ ] T019 [US2] Run alone: `acceptance.py --side branch-off --workers 16`; `compare` against `evidence/pre/` main: identical without
      the volatile fields (SC-003). Log.

## Phase 5: User Story 3 — the stall gap is measured (P2)

**Goal**: the measurement (FR-012). **Independent test**: the run and its record.

- [ ] T020 [US3] Build the stall team with `specs/043-role-status-offers/scripts/build_check_team.py`: 042's check team with Blissey's
      set → Softboiled, Toxic, Protect, Stealth Rock (`realize`, the independent validator, `load_and_validate`); write
      `runs/043-evidence/teams/stall.json`; log both teams' Blissey lines.
- [ ] T021 [US3] Write `specs/043-role-status-offers/scripts/stall_gap.py` (from `paired_policies.py`: the same policy
      `expectimax2-v4`, the two teams as the arms, Shift, master `043-stall`, a pairing control, the per-trainer tally, use counts of
      Softboiled, Toxic, Protect, Stealth Rock and Blissey's attacks); run alone, 2,000 pairs, 16 workers; record clear rates, p, the
      tally and the counts in the validation log and `evidence/stall/`.

## Phase 6: User Story 4 — accepted on both codes (P3)

- [ ] T022 [US4] Run alone: `acceptance.py --side branch --workers 16`; `compare` against main: FR-014 (identical winner, levels and
      attack sets with no role set adopted, or a role set adopted and the final average level not higher); the role-check entries'
      runs and wall times; log.
- [ ] T023 [US4] Run alone: `acceptance.py --side check --workers 16` on the branch; compare with `check-main` (T002): the roles, the
      sets tested, adoptions, final levels and the extra time with Support and Bulky members (SC-005); log.

## Phase 7: Polish

- [ ] T024 [P] README.md: the roles and their rule, the thresholds as search tuning, the offered and not-offered moves with reasons
      (post-game TMs, 044, Roar/Whirlwind), the role check and its sequential test, `--no-status-offers`, the measured cost (FR-013).
- [ ] T025 [P] FUTURE-FEATURES.md (043 done; the stall gap and any role threshold finding under "For the v4 retune"), RUN-STATE.md
      START HERE; the validation log's summary.
- [ ] T026 Gates, alone: `git diff main -- sim/` empty (FR-015, FR-009; the replay tests run inside `npm test`), then `npm test` and
      `uv run pytest -q --durations=25`; record in `specs/043-role-status-offers/evidence/gates.txt`
      and the validation log. Commit `docs(043): gates recorded`; push.
- [ ] T027 If FR-014 and both gates pass: fast-forward `main` to the branch, push, record the merge in RUN-STATE. Otherwise report to
      the owner and stop.

## Dependencies

- T001 → T002 (pre-feature runs on unchanged code) → T003 → T004 → US1 (T005–T013) → US2 (T014–T019) → US3 (T020–T021) and US4
  (T022–T023) → Polish (T024–T027).
- US3 needs only US1's role sets for the Blissey set's legality; it can run after T013, but it is a measurement and runs alone.
- Inside US1: each test task [P] before its implementation; T012 needs T006, T008, T010.

## Parallel examples

- T005, T007, T009, T011 (tests, one file but independent sections): written together before T006–T012.
- T024 and T025 (docs) together after T023.

## Implementation strategy

MVP = US1 + US2 (the offer and its test), with the switch-off proving `main` is reproducible. US3 and US4 are measurements. If the
task count grows past 30, split US3 into its own feature (spec, Assumptions).
