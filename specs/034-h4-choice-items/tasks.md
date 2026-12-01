# Tasks: H4, Choice items

**Input**: `specs/034-h4-choice-items/` (spec, plan, research R1 to R8, data-model, contracts, quickstart)

**Tests**: requested by the spec (Node unit tests, engine checks, pytest for the offer rules and the extra set).

Working rules for every task: measurements and suites run alone (`pgrep -a -x node; pgrep -a pytest` empty first); never edit `sim/`
or `src/` while a run or suite is going (stage changes in the scratchpad); times from `date`, US Eastern; never pipe a gating command
into `tail`/`head`; stage only the files meant (no `git commit -a`); push every commit touching `sim/`, `src/` or `tests/`;
attribution line on every commit.

## Phase 1: Setup (pre-feature evidence, before any code change)

- [X] T001 Start `specs/034-h4-choice-items/validation-log.md` (before-values: both code hashes, the ledger version from the worker
      hello; `git diff --stat main -- src sim tests pyproject.toml` empty) and copy 033's scripts into
      `specs/034-h4-choice-items/scripts/`: `acceptance.py` (`runs/034-evidence`, identity seed `034-ident`, `NEW_ITEMS =
      {"choice_specs", "choice_band", "choice_scarf"}`, holders reported per winner), `attribution.py` (an appended-items list may gain
      `choice_specs` at its end; new extras allowed only of kind `choice_item` held with `choice_specs`; every pre-feature extra
      unchanged; anything else a defect), `equal_levels.py` (master `034-equal|B2`), `hand_check.py` (each B2 member's trailing
      Specs and its `choice_item` extra or the drop reason), `paired_policies.py`, `one_gauntlet.py`
- [X] T002 Run the pre-feature side alone: `uv run python specs/034-h4-choice-items/scripts/acceptance.py --side main --workers 16 >
      runs/034-evidence/acceptance-main.txt 2> runs/034-evidence/acceptance-main.err; echo exit=$?`; copy outputs and the 36-member
      snapshot to `specs/034-h4-choice-items/evidence/` (outputs under `evidence/pre/`); log
- [X] T003 Build `runs/034-evidence/teams/b2-specs.json` (the B2 winner from T002 with Rotom's `wise_glasses` replaced by
      `choice_specs`; it must pass validation) and, still on `main`'s code, save one full-log gauntlet of it with plain
      `expectimax2-v4` (`one_gauntlet.py`, master `034-switchoff`) as `runs/034-evidence/switchoff-main.json`; copy both to
      `evidence/`; log; Commit 1 `docs(034): pre-feature evidence and scripts`; push

## Phase 2: Foundational (engine against game)

- [X] T004 Engine-versus-game checks (FR-005, FR-015, research R1 to R3) in `sim/test/choice_items.test.mjs` part 1 (033's pattern:
      constructed League battles with the party reordered): the Choice lock starts on the first announced move (a hit; a miss, found by
      looping seeds up to 40 as 033's tests did, failing with a message if none misses; a status move) and disables the other moves; a full-paralysis turn does not lock; switching out ends it;
      a locked move with no PP leads to Struggle, and Struggle does not lock; Specs' Special Attack and Band's Attack: damage with the
      item vs without on the same seed, compared with the game's stat x150/100 (integer) through `sim/damage.mjs`'s ranges; Scarf:
      on a speed pair the x1.5 flips, the holder moves first, and the player's `speedInfo` (`sim/ai/cmds/battler.mjs:116`) agrees.
      Every difference: a ledger entry in `data/divergences.json` with its League impact; none expected beyond possible boost rounding
- [X] T005 Run `sim/test/choice_items.test.mjs` part 1 alone (`--test-name-pattern=^engine`, exit kept); record each case and any
      ledger entry in the validation log

## Phase 3: User Story 1 - The battle player knows a Choice holder is locked (Priority: P1)

**Goal**: the v4 look-ahead restricts a locked holder to its move. **Independent Test**: the model cases in
`sim/test/choice_items.test.mjs` part 2; replay byte-identical; the switch-off log check.

- [X] T006 [US1] `sim/policy/expectimax2.mjs`: `CHOICE_EFFECTS = new Set(['HOLD_EFFECT_CHOICE_ATK', 'HOLD_EFFECT_CHOICE_SPATK',
      'HOLD_EFFECT_CHOICE_SPEED'])`; model field `choiceSlot` (default -1) on every Pokemon in `rootState` (from
      `p.volatiles.choicelock?.move`: `p.moveSlots.findIndex((s) => s.id === move)`, else -1) and copied by `cloneState` /
      `shadowBattle` as the other per-mon fields are; included in `signature`; in `execMove`, after the PP and `lastMoveId` lines: `if
      (X.opts.choiceLock !== false && act.slot >= 0 && u.item && CHOICE_EFFECTS.has(holdEffect(X, u.item))) u.choiceSlot = act.slot;`;
      in `doSwitch`, `old.choiceSlot = -1` and the incoming `m.choiceSlot = -1`; in `playerMoveActs`, when `m.choiceSlot >= 0`: only
      that slot if `m.pp[slot] > 0`, else a Struggle act (`{ kind: 'move', slot: -1, id: 'struggle', rec: moveInfo(X.gd, 'struggle')
      }`); update the header comment's held-items list ("Choice items (034): the lock is modelled in the look-ahead; Specs/Band boost in
      the damage, Scarf in the turn order")
- [X] T007 [US1] `sim/gauntlet.mjs`: `CANDIDATE_KEYS.choiceLock: (v) => (v === '0' ? false : v === '1' ? true : undefined)` with the
      comment `// 034: the reference arm of the player check`
- [X] T008 [US1] `sim/test/choice_items.test.mjs` part 2 (via `_internal`): after a Specs holder's move in `resolveTurn`, the
      resulting state's `choiceSlot` is that slot and the second-ply action list (export `playerMoveActs` in `_internal`) holds only
      it; `doSwitch` frees it; a lock in the live battle (`choicelock` volatile set by playing one turn) reaches `X.root`; no PP on the
      locked move: the list is Struggle, and a `resolveTurn` with that Struggle action deals damage to the foe (the model can carry it
      out; Struggle's quarter-HP recoil is not modelled today, a known gap for the README); a holder asleep (status `slp`) gets no lock that turn; a non-holder never locks; with
      `choiceLock: false` no lock is ever set and the action list equals today's; `expectimax2-v4?choiceLock=0|1` parse, `?choiceLock=2`
      is `invalid_policy`
- [X] T009 [US1] Run `sim/test/choice_items.test.mjs`, `sim/test/replay.test.mjs`, `sim/test/expectimax2.test.mjs` (exit kept; replay
      byte-identical; V4_OPTS pin unchanged); switch-off check: replay T003's gauntlet with `expectimax2-v4?choiceLock=0` on the branch,
      same master: log identical to `main`'s apart from `|t:|` lines, and record whether plain `expectimax2-v4` differs on that seed
      (033's lesson: a single seed may not discriminate); greedy unchanged (it picks from the request's move list; FR-008), recorded;
      Commit 2 `feat(034): the player models the Choice lock (knob choiceLock)`; push
- [X] T010 [US1] Player check, alone (FR-010, R8): `paired_policies.py --battle-style shift --master-suffix 034-fresh1`, first `--self`
      on `file:runs/034-evidence/teams/b2-specs.json` (0 discordant), then `--a expectimax2-v4 --b 'expectimax2-v4?choiceLock=0'
      --teams file:runs/034-evidence/teams/b2-specs.json,ref --runs 2000 --workers 16 --out runs/034-evidence/pairs`; `ref` holds no
      Choice item, so its arms must agree exactly (non-zero discordant = defect, stop); record clear rates, discordant counts, exact
      McNemar p; if the Specs team leans against the model (p < 0.2), a second fresh set `034-fresh2` and the pooled result; a
      supported loss (alpha 0.05, on the decision set or pooled) stops the feature at a report to the owner

## Phase 4: User Story 2 - The optimizer offers Choice Specs (Priority: P2)

**Goal**: Specs appended last for special sets; one Specs extra set per special attacker; Band and Scarf only under the post-game
option. **Independent Test**: `tests/unit/test_choice_items.py`; the 36-member snapshot differs from `main` only by a trailing
`choice_specs` and new `choice_item` extras.

- [X] T011 [US2] `src/platsim/optimizer/candidates.py`: constants `CHOICE_SPATK_EFFECT = "HOLD_EFFECT_CHOICE_SPATK"`,
      `CHOICE_ATK_EFFECT = "HOLD_EFFECT_CHOICE_ATK"`, `CHOICE_SPEED_EFFECT = "HOLD_EFFECT_CHOICE_SPEED"`, `CHOICE_SPECS = "choice_specs"`;
      helper `_strongest_attack(const, moveset, level)` (014's measure, shared with `held_item_candidates`, which then calls it, no
      behaviour change); `extra_item_candidates(const_member, moveset, led, level=100)`: after the Lum append, when the set has an
      attack: the strongest attack's category picks Specs (special) or Band (physical) via `_item_for_effect`, then Scarf via
      `_item_for_effect`; the one caller in `member_candidates` passes `level`; docstring extended (034)
- [X] T012 [US2] (build rule superseded by T024: the coverage rule, research R7a) `src/platsim/optimizer/candidates.py` `member_candidates`, after 031's block (research R7): when `size == 4`, Specs has
      a copy and the member's strongest legal attack is special: the four best special attacks of `legal` by `sum(move_value(const, m,
      level))` (ties by key); `dropped_extras["choice_item"]` with reason "fewer than four special attacks", "only duplicates of
      offered sets remain" or "<move> is dead in the League" (027's `dead_moves(c, vals_s)`); else `extra_vals[c] = vals_s`,
      `item_sets.append((c, CHOICE_SPECS, "choice_item"))`, `extra_kind[c] = "choice_item"`; `src/platsim/optimizer/run.py`:
      `EXTRA_KINDS` gains `"choice_item"` (comment `# 034`)
- [X] T013 [US2] `tests/unit/test_choice_items.py`: Specs appended last for a special set (e.g. Rotom's B2 set), not for a physical
      set or a no-attack set; with default options Band and Scarf never appear over the 36 snapshot members; with
      `LegalityOptions(allow_post_game_items=True)` Band appears for a physical set and Scarf for every set with an attack, Band before
      Scarf after Specs's place; the `choice_item` extra set for Rotom (or its recorded drop reason) and none for a physical attacker;
      031's guard test passes with the new kind; the 36-member snapshot equals `main`'s except for a trailing `choice_specs` and new
      `choice_item` extras (`attribution.py`, 0 defects). Update the whole-list pins in `tests/unit/test_h4_items.py`,
      `test_shell_bell.py`, `test_resist_berries.py`, `test_kings_rock.py`, `test_lum_berry.py` to ignore a trailing `choice_specs`
      and `choice_item` extras (the `_without_*` helpers, as 033 did); run them with `test_optimizer_candidates.py` (exit kept)
- [X] T014 [US2] Hand check (`hand_check.py`, team build at most 10 s) and the fast suite (`uv run pytest -q -m "not battle_sim" >
      runs/034-evidence/fast.log 2>&1; echo exit=$?`); log; Commit 3 `feat(034): Choice Specs offered (appended, Specs extra set; Band
      and Scarf under the post-game option)`; push

## Phase 5: User Story 3 - Measured on both codes (Priority: P3)

**Goal**: the acceptance table on both codes. **Independent Test**: the acceptance output and the merge rule.

- [ ] T015 [US3] Branch side alone: `uv run python specs/034-h4-choice-items/scripts/acceptance.py --side branch --workers 16 --runs
      2000 > runs/034-evidence/acceptance.txt 2> runs/034-evidence/acceptance.err; echo exit=$?`; record the screened-team count and
      wall time against `main`'s (Specs on special sets plus the extra sets); copy evidence
- [ ] T016 [US3] Merge rule (FR-012): a supported equal-level loss, a level difference above 1.0, an attribution defect or a
      non-identical identity row: no merge, record and stop at the report; otherwise record which member took Specs (and whether the
      Specs extra set was chosen)
- [ ] T017 [US3] Docs: validation log; `README.md` (034 block: the copies, the offer rules including the post-game option, the Specs
      extra set, the lock the player models and its known gap (Struggle's recoil after the locked move runs out of PP), the player
      check result, the measurement change per Principle VII; the item list and the
      player description; test counts); `FUTURE-FEATURES.md` section 0 (Choice items done; H4 left: Metronome); `RUN-STATE.md` START HERE

## Phase 6: Polish & Gates

- [ ] T018 Gates, nothing else running: engine diff empty; `sim` diff = `expectimax2.mjs`, `gauntlet.mjs`, the new test; `src` diff =
      `candidates.py`, `run.py`; hashes and ledger version recorded; Node `(cd sim && npm test)` exit 0; full `uv run pytest -q
      --durations=25` exit 0 (the battle worker is affected); record in the validation log and `evidence/gates.txt`; README counts
- [ ] T019 Closing commit `docs(034): gates recorded; feature closed on its branch`; push; report to the owner with the merge command;
      merge only on the owner's go

## Dependencies & Execution Order

- T001 → T002 → T003 before any code change.
- T004, T005 before T006 (the engine's lock rule known first).
- US1 (T006 to T010) before US2 (T011 to T014): reference-first; a supported loss at T010 stops the feature.
- T011 before T012 (shared helper); T013 after both. US3 (T015 to T017) after US2. T018, T019 last.

## Parallel Opportunities

- T007 [gauntlet.mjs] alongside T006 [expectimax2.mjs], both before T008.
- Doc drafting for T017 in the scratchpad while T015 runs; no `sim/` or `src/` edit during any run.

## Implementation Strategy

MVP = US1 (the player knows the lock, checked not worse). Then the offer and the extra set (US2), then the acceptance (US3). If the
feature runs long, FR-015 (Band and Scarf under the post-game option: the second half of T011 and its T013 cases) moves to a
follow-up feature.

## Phase 7: Convergence

- [X] T020 In `sim/policy/expectimax2.mjs` `valuePly2`, when the player's active Pokemon is locked (`choiceSlot >= 0`), also evaluate a switch to each healthy bench member (`{ kind: 'switch', idx }`, through `resolveTurn` against the same predicted opponent actions) and take the best of moves and switches; an unlocked Pokemon and every non-holder keep moves only (so play without a Choice item is unchanged); keep the knob `choiceLock=0` covering it (no lock, so no switch); update the header comment per FR-001a (missing)
- [X] T021 In `sim/test/choice_items.test.mjs` part 2, add: a locked holder's second-ply options include each healthy bench member's switch (export what is needed in `_internal`), and in a constructed state where the locked move is useless (Thunderbolt locked against a Ground-type foe, e.g. Bertha's
  Hippowdon or Whiscash led) the best second-ply value comes from a switch, strictly above the locked move's value (so the test
  shows switches are evaluated); an unlocked holder and a non-holder get no second-ply switch (`valuePly2` equal to the moves-only maximum) per FR-001a, SC-001 (missing)
- [X] T022 Re-run `sim/test/choice_items.test.mjs`, `sim/test/replay.test.mjs` (byte-identical), `sim/test/expectimax2.test.mjs`, and the switch-off check (T003's gauntlet with `expectimax2-v4?choiceLock=0`: log identical to `main`'s apart from `|t:|`); record; commit `feat(034): a locked holder may switch on the look-ahead's second turn`; push per FR-007 (partial)
- [X] T023 Player check on new fresh seeds per FR-010, SC-003, alone: `paired_policies.py --battle-style shift --master-suffix 034-fresh3` (`--self` first, then `--a expectimax2-v4 --b 'expectimax2-v4?choiceLock=0' --teams file:runs/034-evidence/teams/b2-specs.json,ref --runs 2000`); `ref` must agree exactly; if the Specs team leans against at p < 0.2, a second set `034-fresh4` and the pooled result over the new sets only; a supported loss stops the feature at a report to the owner (no automatic fallback); record both arms' gauntlets per second
  (the slowdown when a holder is locked) in `specs/034-h4-choice-items/validation-log.md`, and only on a pass mark T010 done and go on to T011 (partial)

## Phase 8: Convergence

- [X] T024 In `src/platsim/optimizer/candidates.py` `member_candidates` (the 034 `choice_item` block), build the Specs set with the coverage rule per FR-014, research R7a: the member's special attacks of `legal` (plus 024's offered variable-power special moves) through `pool_by_marginal`, `rank_sets(pool, vals, scores, 4)` and `choose_sets(ranked, 1, special, vals, scores, exclude=offered sets, stats=st)`; drop with the reason from `st` / `why` as 025 does ("fewer than four special attacks", "only duplicates of offered sets remain", a filler reason kept as `extra_reason`); then re-run the B2 and B5 spot check and record which members gain a Specs set (contradicts)
