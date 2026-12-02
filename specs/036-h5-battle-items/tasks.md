# Tasks: H5, battle items (Quick Claw, Zoom Lens, Black Sludge)

**Input**: `specs/036-h5-battle-items/` (spec, plan, research R1 to R6, data-model, contracts, quickstart)

**Tests**: requested by the spec.

Working rules: measurements and suites alone (`pgrep -a -x node; pgrep -a pytest` empty first); never edit `sim/` or `src/` while a run
or suite is going (stage in the scratchpad); times from `date`, US Eastern; never pipe a gating command into `tail`/`head`; stage only the
files meant; push every commit touching code; attribution line on every commit; new signature or cache-key content only when an item is
held (signatures seed the AI samples); each knob off must equal today's player (the switch-off check per item, with a discriminating
model-on run recorded).

## Phase 1: Setup (pre-feature evidence, before any code change)

- [X] T001 Start `specs/036-h5-battle-items/validation-log.md` (before-values: both code hashes, the ledger version; diffs against `main`
      empty) and copy 035's scripts into `specs/036-h5-battle-items/scripts/` (`acceptance.py` with `runs/036-evidence`, seed `036-ident`,
      `NEW_ITEMS = {"quick_claw", "zoom_lens", "black_sludge"}`; `attribution.py` allowing only a trailing run of these three items in their
      order, no new extras; `equal_levels.py` master `036-equal|B2`; `hand_check.py`; `paired_policies.py`; `one_gauntlet.py`) and a new
      `order_counts.py` (from 035's `repeats.py`: per member, turns where both actives used a move and the foe's came first; and uses of a
      move with `0 < accuracy < 100` in those turns; self-tested on a hand-made log)
- [X] T002 Pre-feature side alone: `acceptance.py --side main --workers 16` (outputs to `runs/036-evidence/`); copy to `evidence/pre/`; log
- [X] T003 On `main`'s code: `order_counts.py` on the B2 winner, 200 gauntlets, master `036-order`; pick the Quick Claw holder (most turns
      moving second; ties to the earlier slot) and the Zoom Lens holder (most missable-move uses while moving second); build
      `runs/036-evidence/teams/b2-quickclaw.json`, `b2-zoomlens.json` and `b4-sludge.json` (B4's team from `runs/bench-010/B4/result.json`
      with Roserade holding `black_sludge`), each must validate; save one full-log gauntlet of each with plain `expectimax2-v4` (masters
      `036-switchoff-qc`, `-zl`, `-bs`); copy to `evidence/`; log; Commit 1 `docs(036): pre-feature evidence and scripts`; push

## Phase 2: Foundational (engine against game)

- [X] T004 Engine checks in `sim/test/battle_items.test.mjs` part 1 (constructed League battles with the party reordered; both sides healed
      before each turn where needed): Quick Claw: a slower holder moves first on about 20% of 200 seeded turns (binomial 95% band), a faster
      holder always; Zoom Lens: a slower holder's 80-accuracy move hits on about 96% of seeded turns (band), the same holder moving first on
      about 80%; the switch-in case recorded; Black Sludge: a Poison holder below full HP heals maxHP/16, at full HP nothing, a non-Poison
      holder loses maxHP/8. Each difference from the game: a ledger entry in `src/platsim/divergence/mechanics.py`; League-relevant ones
      corrected in `sim/item_patches.mjs` (035's rule), the ledger regenerated with `platsim divergences`, `tests/integration/test_divergences.py`
      green; then T003's switch-off references re-recorded on the patched engine
- [X] T005 Record part 1's results (per case, with the seeded rates) and any ledger entry in the validation log

## Phase 3: User Story 1 - The battle player knows the three items (Priority: P1)

- [X] T006 [US1] `sim/policy/expectimax2.mjs` `speedInfo` (R1): with `X.opts.quickClaw !== false` and a Quick Claw on either active
      Pokemon, evaluate the port once per claw outcome (each holder's `speedRand` forced to a triggering or a non-triggering value; confirm
      how the view supplies `speedRand` first) and weight 0.2 / 0.8 per holder; otherwise today's call unchanged
- [X] T007 [US1] `hitChance(X, S, u, t, rec, targetMoved = false)`: Zoom Lens x120/100 (integer, after Wide Lens) when `targetMoved` and
      `X.opts.zoomLens !== false`; `execMove` passes `targetMoved` (the foe's action this turn was a move and ran before this one); every
      other caller unchanged
- [X] T008 [US1] `endOfTurn`: Black Sludge beside Leftovers (Poison below full: +max(1, floor(maxHP/16)); other types without Magic Guard:
      -max(1, floor(maxHP/8))) when `X.opts.blackSludge !== false`; header comment updated for all three
- [X] T009 [US1] `sim/gauntlet.mjs`: `CANDIDATE_KEYS.quickClaw`, `zoomLens`, `blackSludge` (`0|1`, comment `// 036`)
- [X] T010 [US1] `sim/test/battle_items.test.mjs` part 2: `speedInfo` pFirst 0.2 for a slower claw holder, 1 for a faster one, today's value
      without a claw and with `quickClaw: false` (today's reading from the AI state's draw, pinned); a foe's priority move (Quick Attack) against a claw
      holder's normal move goes first in `resolveTurn` whatever the claw; hit chance x1.2 for Zoom Lens only with `targetMoved`, and
      in `resolveTurn` only on the second-mover branch; Black Sludge's three cases in `resolveTurn`; each knob off: no change; the knobs
      parse, bad values are `invalid_policy`
- [X] T011 [US1] Run the new test, `replay.test.mjs` (byte-identical), `expectimax2.test.mjs`; switch-off per item (each knob off on its
      team: log identical to T003's reference apart from `|t:|`; record whether the model-on log differs); greedy unchanged (recorded);
      Commit 2 `feat(036): the player models Quick Claw, Zoom Lens, Black Sludge (knobs)`; push
- [X] T012 [US1] Three player checks, alone (FR-010, R6), each: `--self` first, then `--a expectimax2-v4 --b 'expectimax2-v4?<knob>=0'` on
      its team plus `ref`, 2,000 pairs, Shift, its fresh seeds (`036-qc1`, `036-zl1`, `036-bs1`); `ref` must agree exactly; a second set if it
      leans against at p < 0.2, pooled; record rates, discordant counts, p, gauntlets per second; a supported loss stops the feature at a
      report to the owner

## Phase 4: User Story 2 - The optimizer offers the three items (Priority: P2)

- [X] T013 [US2] `src/platsim/optimizer/candidates.py`: constants for the three hold effects; in `extra_item_candidates`, after Metronome:
      Zoom Lens (a missable attack), Quick Claw (an attack), Black Sludge (a Poison-type member, any set), each via `_item_for_effect`;
      docstring (036)
- [X] T014 [US2] `tests/unit/test_battle_items.py`: each rule on fixed sets (a missable attack, a sure-hit set, a no-attack set, a Poison and
      a non-Poison member); the 36-member snapshot gains only the trailing items (0 defects). Update the whole-list pins in
      `test_h4_items.py`, `test_shell_bell.py`, `test_resist_berries.py`, `test_kings_rock.py`, `test_lum_berry.py`, `test_choice_items.py`,
      `test_metronome.py` to ignore them; run with `test_optimizer_candidates.py` (exit kept)
- [X] T015 [US2] Hand check (team build at most 10 s) and the fast suite (exit kept); log; Commit 3 `feat(036): Quick Claw, Zoom Lens, Black
      Sludge offered`; push

## Phase 5: User Story 3 - Measured on both codes (Priority: P3)

- [ ] T016 [US3] Branch side alone: `acceptance.py --side branch --workers 16 --runs 2000`; record the screened-team count and wall time
      against `main`'s; copy evidence
- [ ] T017 [US3] Merge rule (FR-011): a supported equal-level loss, a level difference above 1.0, an attribution defect or a non-identical
      identity row: no merge, record and stop; otherwise record which members took which item
- [ ] T018 [US3] Docs: validation log; `README.md` (036 block: the three items, the Quick Claw correction, any engine correction, the three
      player checks, the measurement change per Principle VII; the item list; the player description; counts); `FUTURE-FEATURES.md` (H5
      first batch done; the rest of H5 remains); `RUN-STATE.md` START HERE

## Phase 6: Polish & Gates

- [ ] T019 Gates alone: vendored engine diff empty; `sim`, `src`, `data` diffs as planned; hashes and ledger version; Node `npm test` exit 0;
      full `uv run pytest -q --durations=25` exit 0; record in the validation log and `evidence/gates.txt`; README counts
- [ ] T020 Closing commit `docs(036): gates recorded; feature closed on its branch`; push; report to the owner; merge only on the owner's go

## Dependencies & Execution Order

- T001 → T002 → T003 before any code change; T004, T005 before T006 (engine corrections first).
- US1 (T006 to T012) before US2 (T013 to T015); a supported loss at T012 stops the feature. US3 after US2; T019, T020 last.

## Parallel Opportunities

- T006, T007, T008 touch different functions of one file: sequential. T009 alongside them (another file).

## Implementation Strategy

MVP = US1 with its three checks. Then the offer (US2) and the acceptance (US3).
