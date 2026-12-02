# Tasks: H5, the last battle items (Light Ball, Big Root)

**Input**: `specs/037-h5-light-ball-big-root/` (spec, plan, research R1 to R5, data-model, contracts, quickstart)

**Tests**: requested by the spec.

**Working rules**:
- Run measurements and suites alone: `pgrep -a -x node; pgrep -a pytest` must be empty first.
- Never edit `sim/` or `src/` while a run or suite is going; stage changes in the scratchpad.
- Read times from `date`, in US Eastern.
- Never pipe a gating command into `tail` or `head`.
- Stage only the files meant.
- Push every commit that touches code, with the attribution line on every commit.
- Add no signature or cache-key content (Big Root is static item data).
- The knob off must equal today's player: run the switch-off check, and record a model-on run that differs.

## Phase 1: Setup (pre-feature evidence, before any code change)

- [X] T001 Start `specs/037-h5-light-ball-big-root/validation-log.md`. Record the before-values: both code hashes and the ledger
      version; the diffs against `main` must be empty. Copy 036's scripts into `specs/037-h5-light-ball-big-root/scripts/`:
      - `acceptance.py`, with `runs/037-evidence`, seed `037-ident` and `NEW_ITEMS = {"light_ball", "big_root"}`;
      - `attribution.py`, allowing only a trailing run of these two items in this order, and no new extras;
      - `equal_levels.py`, with master `037-equal|B2`;
      - `hand_check.py`, `paired_policies.py` and `one_gauntlet.py`.

      Drop `order_counts.py`.
- [X] T002 Run the pre-feature side alone: `acceptance.py --side main --workers 16`, with outputs in `runs/037-evidence/`. Copy them to
      `evidence/pre/` and log.
- [X] T003 On `main`'s code:
      - Build `runs/037-evidence/teams/b4-bigroot.json` from B4's team (`runs/bench-010/B4/result.json`, built as in 036's
        `b4-sludge.json`). Roserade takes its best-ranked set containing `MOVE_GIGA_DRAIN` from B4's result and holds `big_root`. The
        team must validate.
      - Save one full-log gauntlet of the team with plain `expectimax2-v4`, master `037-switchoff-br`.

      Copy to `evidence/`, log, and make Commit 1 `docs(037): pre-feature evidence and scripts`; push.

## Phase 2: Foundational (engine against game)

- [X] T004 Engine checks, part 1 of `sim/test/light_ball_big_root.test.mjs`. Use constructed League battles with the party reordered,
      and heal where needed.
      - **Light Ball**: a Pikachu holder's Thunderbolt (special) and Return (physical) engine damage over seeded turns always falls
        inside `calcDamage`'s 16 rolls with the item. A Raichu holder matches `calcDamage` without the doubling. Compare per roll
        against the exact 16-roll set, not a bucketed average. Compare critical hits against the critical-hit rolls, or exclude them.
        Exclude KO-capped hits, or heal the target so no hit is capped (036's test-setup lessons).
      - **Big Root**: a holder's Giga Drain heal in the engine equals `floor(max(1, floor(d/2)) × 130/100)` for the observed damage `d`,
        and without the item the heal is `max(1, floor(d/2))`.
      - Leech Seed, Ingrain, Aqua Ring, Liquid Ooze and Heal Block are recorded as not occurring in League play (research R2).

      Each difference from the game gets a ledger entry in `src/platsim/divergence/mechanics.py`. League-relevant ones are corrected
      in `sim/item_patches.mjs`, the ledger is regenerated with `platsim divergences`, and `tests/integration/test_divergences.py` must
      be green. Re-record T003's reference if anything was patched.
- [X] T005 Record part 1's results and any ledger entry in the validation log.

## Phase 3: User Story 1 - The battle player knows both items (Priority: P1)

- [X] T006 [US1] `sim/policy/expectimax2.mjs`, at the drain heal (`:920`): when the attacker's item has `HOLD_EFFECT_LEECH_BOOST` and
      `X.opts.bigRoot !== false`, the heal becomes `floor(heal × (100 + itemParam) / 100)` before the maximum-HP cap. The knob defaults to on (`!== false`), per FR-003, once T010 passes. Update the header
      comment (Big Root; Light Ball already in the damage code since the port).
- [X] T007 [US1] `sim/gauntlet.mjs`: add `CANDIDATE_KEYS.bigRoot` (`0|1`, comment `// 037`).
- [X] T008 [US1] Part 2 of `sim/test/light_ball_big_root.test.mjs`:
      - `calcDamage` power ×2 for a Pikachu with `light_ball`, both classes, and no change for a Raichu holder (pinned values);
      - in `resolveTurn`, a Big Root Giga Drain heals ×130/100 with the cap, and without the item the heal is today's;
      - `bigRoot: false` gives today's heal;
      - the knob parses, and bad values are `invalid_policy`.
- [X] T009 [US1] Run the new test, `replay.test.mjs` (byte-identical) and `expectimax2.test.mjs`. Then:
      - run the switch-off check: `bigRoot=0` on T003's team must give a log identical to the reference apart from `|t:|`, and record
        whether the model-on log differs;
      - confirm greedy is unchanged (recorded).

      Make Commit 2 `feat(037): the player models Big Root (knob)`; push.
- [X] T010 [US1] Run the player check alone (FR-009, R5):
      - `--self` first;
      - then `--a expectimax2-v4 --b 'expectimax2-v4?bigRoot=0'` on `b4-bigroot.json`, plus `ref`, 2,000 pairs, Shift, master
        `037-br1`;
      - `ref` must agree exactly;
      - a second set (`037-br2`), pooled, if the first leans against the model at p < 0.2.

      Record the rates, the discordant counts, p and gauntlets per second. A supported loss stops the feature at a report to the owner.

## Phase 4: User Story 2 - The optimizer offers both items (Priority: P2)

- [X] T011 [US2] `src/platsim/optimizer/candidates.py`:
      - add constants `LIGHT_BALL_EFFECT`, `BIG_ROOT_EFFECT` and `BIG_ROOT_MOVES` (the nine moves, R4);
      - in `extra_item_candidates`, after Black Sludge, append Light Ball for `SPECIES_PIKACHU` (any set), then Big Root for a set with
        a `BIG_ROOT_MOVES` move, each via `_item_for_effect`;
      - add `037` to the docstring.
- [X] T012 [US2] `tests/unit/test_light_ball_big_root.py`:
      - Light Ball only for Pikachu (Pichu and Raichu sets get none);
      - Big Root for a set with each kind (Giga Drain, Leech Seed, Dream Eater) and none for a set without;
      - the 36-member snapshot gains only the trailing items (0 defects).

      Update the whole-list pins in `test_h4_items.py`, `test_shell_bell.py`, `test_resist_berries.py`, `test_kings_rock.py`,
      `test_lum_berry.py`, `test_choice_items.py`, `test_metronome.py` and `test_battle_items.py` to ignore the two items. Run with
      `test_optimizer_candidates.py` (exit status kept).
- [X] T013 [US2] Run the hand check: one team build with a Pikachu showing `light_ball` offered, in at most 10 s. Run the fast suite
      (exit status kept) and log. Make Commit 3 `feat(037): Light Ball and Big Root offered`; push.

## Phase 5: User Story 3 - Measured on both codes (Priority: P3)

- [X] T014 [US3] Run the branch side alone: `acceptance.py --side branch --workers 16 --runs 2000`. Record the screened-team count and
      wall time against `main`'s, and copy the evidence.
- [X] T015 [US3] Apply the merge rule (FR-010). Any one of these means no merge, a record and a stop:
      - a supported equal-level loss;
      - a level difference above 1.0;
      - an attribution defect;
      - a non-identical identity row.

      Otherwise record which members took which item. No B2 member has a Pikachu or a Big Root move, so an unchanged B2 winner with
      no new offers is the expected result. The 36-member snapshot shows where the offers land.
- [X] T016 [US3] Docs:
      - the validation log;
      - `README.md`: a 037 block (the two items; that Light Ball was already applied; Big Root valued only on the draining attacks
        until the status-move work; the player check; the measurement change per Principle VII), plus the item list, the player
        description and the counts;
      - `FUTURE-FEATURES.md`: H5 done apart from Light Clay and the weather rocks; Dream Eater's heal and sleep condition added to the
        status-move work; Big Root's status-heal value noted there;
      - the `RUN-STATE.md` START HERE.

## Phase 6: Polish & Gates

- [ ] T017 Run the gates alone and record them in the validation log and `evidence/gates.txt`, with the README counts:
      - the vendored engine diff is empty;
      - the `sim`, `src` and `data` diffs are as planned;
      - the hashes and the ledger version;
      - Node `npm test` exits 0;
      - the full `uv run pytest -q --durations=25` exits 0.
- [ ] T018 Make the closing commit `docs(037): gates recorded; feature closed on its branch`; push. Then, by the owner's rule (full
      pytest passed and the merge rule holds), fast-forward `main`, push, record the merge in `RUN-STATE.md` and report to the owner. A
      stopped feature waits for the owner.

## Dependencies & Execution Order

- T001 → T002 → T003 come before any code change. T004 and T005 come before T006 (engine corrections first).
- US1 (T006 to T010) comes before US2 (T011 to T013). A supported loss at T010 stops the feature.
- US3 comes after US2. T017 and T018 come last.

## Parallel Opportunities

- T006 and T007 touch different files. T008 comes after both.

## Implementation Strategy

The MVP is US1 with its check. Then the offer (US2) and the acceptance (US3).
