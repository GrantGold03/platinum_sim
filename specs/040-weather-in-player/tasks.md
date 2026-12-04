# Tasks: Weather in the battle player

**Input**: `specs/040-weather-in-player/` (spec, plan, research R1 to R6, data-model, contracts, quickstart)

**Tests**: requested by the spec.

**Working rules**:
- Run measurements and suites alone: `pgrep -a -x node; pgrep -a pytest` must be empty first.
- Never edit `sim/` or `src/` while a run or suite is going; stage changes in the scratchpad.
- Read times from `date`, in US Eastern.
- Never pipe a gating command into `tail` or `head`.
- Stage only the files meant.
- Push every commit that touches code, with the attribution line on every commit.
- Until T013 flips it, the knob defaults to **off**, so the branch's default play equals `main`'s. Every new path is read only with
  the knob on (research R6).

## Phase 1: Setup (pre-feature evidence, before any code change)

- [X] T001 Start `specs/040-weather-in-player/validation-log.md`. Record the before-values: both code hashes and the ledger version;
      the diffs against `main` must be empty. Copy 037's scripts into `specs/040-weather-in-player/scripts/`:
      - `acceptance.py`, with `runs/040-evidence`, seed `040-ident` and `NEW_ITEMS = set()`;
      - `attribution.py`, allowing no new trailing items and no new extras;
      - `equal_levels.py`, with master `040-equal|B2`;
      - `paired_policies.py`, adding a per-trainer tally of the losing trainer per side (R5);
      - `one_gauntlet.py`.
- [X] T002 Run the pre-feature side alone: `acceptance.py --side main --workers 16`, with outputs in `runs/040-evidence/`. Copy them to
      `evidence/pre/` and log.
- [X] T003 On `main`'s code, save one full-log gauntlet of the `bench` team with plain `expectimax2-v4` (master `040-switchoff`), as
      the knob-off reference. Make Commit 1 `docs(040): pre-feature evidence and scripts`; push.

## Phase 2: Foundational (engine against game)

- [X] T004 Engine part of `sim/test/weather.test.mjs`, on constructed engine battles (seeded):
      - **W1/W3**: a weather move's turn count with and without its rock;
      - **W2**: Hail against Snow Warning (the engine fails, recorded);
      - **W4**: expiry with no chip on the ending turn;
      - **W6**: an entry ability over move weather;
      - **W9**: Solar Beam in sand against the game's damage-halving formula (the size of the difference, recorded);
      - **W12**: Thunder in sun and rain;
      - **W14**: Synthesis in sun, sand and Cloud Nine;
      - **W17**: Rest through Leaf Guard in sun works in the engine, as in the game's `subscript_rest.s` (equal).

      Each result must agree with research R1's table.
- [X] T005 Add the ledger entries for W2 and W9 (accepted, with impact; data-model) in
      `src/platsim/divergence/mechanics.py`. Regenerate with `platsim divergences`. `tests/integration/test_divergences.py` must be
      green. Log, and record the new ledger version.

## Phase 3: User Story 1 - The player predicts weather (Priority: P1)

- [X] T006 [US1] `sim/gauntlet.mjs`: add `CANDIDATE_KEYS.weather` (`0|1`, comment `// 040`). In `sim/policy/expectimax2.mjs`, leave V4_OPTS without
      `weather` (absent = off; the 018 test pins V4_OPTS), with the flip in T013. Add a helper `wxOn(X) = X.opts.weather === true`.
- [X] T007 [US1] State and keys, in `sim/policy/expectimax2.mjs`:
      - `rootState` adds `weatherTurns` from `battle.field.weatherState?.duration`;
      - `cloneState` copies it;
      - with `wxOn`, `signature` appends weather and turns, and `dmgKey`, `dmgKeyRest` and `dmgKeyReference` include the weather;
      - `damageTable` sets `base.field.weather = S.weather`;
      - `shadowBattle` overrides `field` with the predicted weather and `weatherState.duration`.
- [X] T008 [US1] Setting weather, with `wxOn`:
      - in `statusMove`, the four weather moves set or fail per data-model, including Hail's quirk and the rocks via `holdEffect`
        `HOLD_EFFECT_EXTEND_*` plus `itemParam`;
      - Light Clay: Reflect and Light Screen get `5 + itemParam` for a `HOLD_EFFECT_EXTEND_SCREENS` holder;
      - in `doSwitch`, the entry abilities Drizzle, Drought, Sand Stream and Snow Warning (skipped if already permanent), beside
        Intimidate.
- [X] T009 [US1] Effects and the end of turn, with `wxOn`:
      - a Cloud Nine / Air Lock helper over both actives;
      - `hitChance`: Thunder 50 in sun and sure-hit in rain, Blizzard sure-hit in hail;
      - Solar Beam's sun skip respects Cloud Nine;
      - `HEAL_HALF_MORE_IN_SUN`: 2/3, 1/4 or 1/2 (W14);
      - `statusImmune`: Leaf Guard in sun (major status and Yawn);
      - `endOfTurn`: the countdown and expiry first (W4). On a non-ending turn: the sand and hail chip (existing), Ice Body +1/16 in
        hail, Dry Skin ±1/8, and Solar Power −1/8 in sun, all before Leftovers, Black Sludge and burn (W5). Magic Guard skips the
        losses. With Cloud Nine, only the count runs.

      Update the header notes and KNOWN GAPS (weather now modelled under the knob; Rain Dish, Hydration and fog not reachable).
- [X] T010 [US1] Player part of `sim/test/weather.test.mjs`, constructed states for story 1, scenarios 1 to 13:
      - each transition;
      - Fire damage in predicted sun at ×1.5 against the knob-off table;
      - two states differing only in weather never share a view or a damage entry;
      - the shadow AI reads the predicted weather (Swift Swim speed);
      - Light Clay;
      - the knob parses, and bad values are `invalid_policy`;
      - `weather: false` gives exactly today's results on a constructed Flint turn.
- [X] T011 [US1] Run the new test, `replay.test.mjs` (byte-identical, knob off by default) and `expectimax2.test.mjs`. Then:
      - run the switch-off check: `weather=0` on T003's team gives a log identical to the reference apart from `|t:|`;
      - record that the model-on log differs, and where;
      - run `PLATSIM_X2_CHECK=1` and `PLATSIM_AI_CHECK=1` with `expectimax2-v4?weather=1` on the benchmark set: both 0 mismatches;
      - confirm greedy is unchanged (recorded).

      Make Commit 2 `feat(040): the player models weather (knob, off by default)`; push.

## Phase 4: User Story 3 - The change is measured reference-first (Priority: P2)

- [X] T012 [US3] Run the player check alone (FR-007, R5):
      - `--self` first (0 discordant);
      - `--a 'expectimax2-v4?weather=1' --b 'expectimax2-v4?weather=0' --teams bench,ref,b2main --runs 2000`, Shift, master suffix
        `040-wx1`;
      - a second set (`040-wx2`), pooled, on any team leaning against the model at p < 0.2;
      - the conditions control (030's).

      Record per team: the rates, the discordant counts, p, the Flint and Bertha tallies, and gauntlets per second (the speed cost). A
      supported loss on any team stops the feature at a report to the owner.
- [X] T013 [US3] When T012 passes, flip V4_OPTS to `weather: true`. Re-record the v4 replay entry
      (`node sim/bench.mjs --policy expectimax2-v4 --record sim/test/replay_prof_a.json`). Confirm that v1, v2 and
      `expectimax2-v4?weather=0` still match the old fixture: keep the old file in the scratchpad and run a comparison. Record the
      digests. Make Commit 3 `feat(040): weather model on by default in v4; replay v4 re-recorded`; push.

## Phase 5: User Story 4 - Accepted on both codes (Priority: P3)

- [ ] T014 [US4] Run the branch side alone: `acceptance.py --side branch --workers 16 --runs 2000`. Record the screened-team count and
      wall time against `main`'s, and copy the evidence.
- [ ] T015 [US4] Apply the merge rule (FR-009). Any one of these means no merge, a record and a stop:
      - a supported equal-level loss;
      - a level difference above 1.0;
      - a candidate snapshot that is not identical.

      Identity-evaluation differences are expected (weather changes play); each is reported, not treated as a defect.
- [ ] T016 [US4] Docs:
      - the validation log;
      - `README.md`: a 040 block (what the player now models, the per-team change and the speed cost per Principle VII, the two
        accepted engine differences), plus the player description, KNOWN GAPS and the counts;
      - `FUTURE-FEATURES.md`: 040 done, 041 next;
      - the `RUN-STATE.md` START HERE.

## Phase 6: Polish & Gates

- [ ] T017 Run the gates alone and record them in the validation log and `evidence/gates.txt`, with the README counts:
      - the vendored engine diff is empty;
      - the `sim`, `src` and `data` diffs are as planned;
      - the hashes and the ledger version;
      - Node `npm test` exits 0;
      - the full `uv run pytest -q --durations=25` exits 0.
- [ ] T018 Make the closing commit `docs(040): gates recorded; feature closed on its branch`; push. Then, by the owner's rule (full
      pytest passed and the merge rule holds), fast-forward `main`, push, record the merge in `RUN-STATE.md` and report to the owner. A
      stopped feature waits for the owner.

## Dependencies & Execution Order

- T001 → T002 → T003 come before any code change. T004 and T005 come before T006.
- US1 runs T006 → T007 → T008 → T009 → T010 → T011 (one file, in sequence).
- US3 (T012, T013) comes after US1. A supported loss at T012 stops the feature.
- US4 comes after T013. T017 and T018 come last.
- Story 2 (the engine against the game) is Phase 2 (T004, T005).

## Parallel Opportunities

- T004 (the engine test) and T006 (the knob in `sim/gauntlet.mjs`) touch different files.
- Most tasks edit `expectimax2.mjs` and run in sequence.

## Implementation Strategy

The MVP is US1 with the knob off: no play changes and the model is testable. The default flips only after the three-team check.
