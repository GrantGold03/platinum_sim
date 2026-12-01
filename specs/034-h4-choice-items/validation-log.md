# Validation log: feature 034 H4, Choice items

Branch `034-h4-choice-items` from `main` df14184, main checkout. Times US Eastern, read from the clock.

## T001 Setup (10:35 AM EST, 2026-12-01)

`git diff --stat main -- src sim tests pyproject.toml`: 0 lines. Before-values:

```
sim_code_hash platsim_code_hash: sha256:1e88b8f59e89b391550015c4f3e42a53bc1f81037dd3d679ae40eb5bdb42f630 sha256:f9581685f7089270a70d2545044379410d0e90545556b5ad93671e227c61bf38
divergence_ledger_version: sha256:821f33356f6a61bb
```

Scripts under `scripts/` (from 033): `acceptance.py` (`runs/034-evidence`, seed `034-ident`, `NEW_ITEMS` = the three Choice
items), `attribution.py` (pre-feature extras unchanged; new extras only of kind `choice_item` held with `choice_specs`; an
appended-items list may only gain `choice_specs` at its end), `equal_levels.py` (master `034-equal|B2`), `hand_check.py`
(trailing Specs and the `choice_item` extra or its drop reason per B2 member), `paired_policies.py`, `one_gauntlet.py`. All load;
the hand check runs on `main`'s code.

## T002 Pre-feature side (10:35:16 to 10:49:08 AM EST, alone, exit 0; code identical to `main` df14184)

B2 quick (`--seed 014-b2`): Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at 52/50/51/50/50/53, clear 0.9280
[0.9019, 0.9475], n 500, 2 attempts, 659 s; no Choice holder; identical to 033's winner. Identity evaluations under
`runs/034-evidence/ident-main/`; snapshot of 36 member variants in `evidence/candidates-main.json`; candidate generation 1.9 s,
team build 6.8 s. Copies in `evidence/pre/`.

## T003 The Specs team and the switch-off reference (10:50 AM EST, `main`'s code)

`evidence/b2-specs.json`: the B2 winner with Rotom's Wise Glasses replaced by Choice Specs (passes validation). One full-log
gauntlet of it with plain `expectimax2-v4`, master `034-switchoff`: cleared, 5 battles, 784 lines, Rotom moves 4 times; saved as
`evidence/switchoff-main.json`.

## T004, T005 Engine against game (10:53 AM EST)

`sim/test/choice_items.test.mjs` part 1: **9/9 pass**. The six lock checks ran first, against `main`'s player code, all pass: the
first announced move locks and disables the other three; a status move (Thunder Wave) locks; a miss locks (Zap Cannon, a missing
seed found by looping); a full-paralysis turn does not lock; switching out ends it; a locked move without PP leaves only
Struggle. Boosts: the engine's damage is one of the game's 16 non-crit rolls (`damageTable`, the port of the game's formula) for
Specs (Shadow Ball) and Band (Earthquake), and at least one hit falls outside the no-item rolls (positive control: the check sees
the boost). Scarf: over Lv 30 to 70 the engine's turn order and the player's `speedInfo` agree with and without Scarf, and Scarf
flips the order at some levels (positive control). No difference: no ledger entry.

Test errors on the way, fixed before any measurement: the first boost check compared against `damageOutcomes`, which buckets the
rolls into averages (so an exact engine number could not match; Band passing then was a coincidence); it now uses the raw rolls,
which needed `damageTable` (and `speedInfo`, `playerMoveActs`) exported in `_internal`, so the boost and Scarf cases ran after
T006 was applied (they touch only the game ports, not the lock code). The Band case then hit knockouts (HP lost capped at the
foe's HP); knockouts are now skipped and Garchomp is Lv 30.

## T006 to T009 The player models the lock (10:53 AM EST)

- T006: `choiceSlot` per Pokemon (from the live `choicelock` at the root; set in `execMove` for an announced move of a Choice
  holder, not for Struggle; cleared in `doSwitch`); `playerMoveActs` offers only the locked slot, or Struggle without PP;
  `signature` gains the lock **only when set**: signatures seed the trainer AI's samples, so adding a field to every state would
  have changed every seed and the replay. T007: `CANDIDATE_KEYS.choiceLock`.
- T008: part 2, **15/15 pass** for the whole file (the second ply offers only the used move; a switch frees it; a non-holder never
  locks; the knob off never locks and leaves the four moves (the control); a live lock reaches the root; no PP: Struggle, which a
  turn can carry out (damage dealt; the lock stays); a sleep turn does not lock; the knob parses).
- T009: `replay.test.mjs` + `expectimax2.test.mjs` 10/10 (replay byte-identical). Switch-off: `choiceLock=0` on the branch,
  master `034-switchoff`: log identical to `main`'s apart from `|t:|`. **Weak on this seed**, as in 033: the model-on player also
  gives an identical log there. Greedy: unchanged (it scores the request's list and skips disabled moves,
  `sim/policy/greedy.mjs:6`). `sim_code_hash` now sha256:4ceea73c…3c02.

## T010 Player check (10:53:28 to 11:10:33 AM EST, alone; Shift; fresh seeds) — **stopped: supported loss pooled**

`paired_policies.py`, `expectimax2-v4` (A, lock modelled) vs `expectimax2-v4?choiceLock=0` (B), 2,000 pairs,
`evidence/b2-specs.json` (Specs on Rotom):

| Run | Team | A | B | only A / only B | exact McNemar p |
|---|---|---|---|---|---|
| pairing control (`--self`, `034-fresh1`) | b2-specs | 0.9550 | 0.9550 | 0 / 0 | 1 |
| check (`034-fresh1`) | b2-specs | 0.9550 | 0.9590 | 8 / 16 | 0.152 |
| conditions control (`034-fresh1`) | ref (no Choice item) | 0.9715 | 0.9715 | 0 / 0 | 1 |
| second set (`034-fresh2`, run because the first leaned against at p < 0.2) | b2-specs | 0.9485 | 0.9520 | 9 / 16 | 0.23 |
| **pooled** | b2-specs | | | **17 / 32** | **0.044** |

Pooled, the model loses at alpha 0.05 (FR-010; T010's rule counts the pooled result). The feature stops at a report to the owner;
US2 is not started. The controls are clean (pairing and conditions 0 / 0), so the difference is the lock model's.

## Owner's decision and convergence (2026-12-01, after T010)

The owner chose "diagnose, then decide" (spec Clarifications; FR-001a; FR-010 and SC-003 amended: new fresh seeds, a loss stops
at a report). `/speckit-clarify` (1 question: stop and report, not fall back), `/speckit-converge` (T020 to T023 appended),
`/speckit-analyze` (3 findings, applied: research R4b, the plan's performance line, a test where the switch must win).

## T020 to T022 The locked holder's second-ply switch (1:03 PM EST)

- T020: `ply2Acts` in `valuePly2`: a locked player Pokemon also gets a switch to each healthy bench member; everyone else
  keeps moves only.
- T021: tests: Rotom locked to Thunderbolt against Bertha's Hippowdon at 30% HP: the second ply offers Thunderbolt and the
  switch; the switch's value is strictly above the useless locked move's and `valuePly2` equals the larger (so switches are
  evaluated); an unlocked holder and a non-holder get moves only.
- T022: **a defect found by the switch-off check and fixed**: with `choiceLock=0` the log no longer matched `main`'s, because the
  root state read the live `choicelock` whatever the knob (so a holder locked in the live battle was restricted on the second
  ply, and its lock entered the signature that seeds the AI samples). The knob now clears the live lock at the root too; a test
  pins it (it fails with the line removed, checked, then restored). **This leak was present in T010's reference arm**: the
  `choiceLock=0` player there was not exactly today's player (a live lock still restricted its second ply), so the 17 / 32 loss
  compared the model against a partly modelled reference. The new check (T023) uses the fixed knob.
  After the fix: `choice_items.test.mjs` + `expectimax2.test.mjs` 25/25, `replay.test.mjs` byte-identical; switch-off:
  `choiceLock=0` identical to `main`'s apart from `|t:|`; **and the model-on log now differs from `main`'s on this seed**
  (757 lines vs 784), so the check discriminates here (it did not before).

## T023 Player check on new fresh seeds (1:03:43 to 1:16:47 PM EST, alone; Shift; `034-fresh3`; the fixed knob) — **pass**

| Run | Team | A (lock + second-ply switch) | B (`choiceLock=0`) | only A / only B | exact McNemar p | gauntlets/s A / B |
|---|---|---|---|---|---|---|
| pairing control (`--self`) | b2-specs | 0.9640 | 0.9640 | 0 / 0 | 1 | 14.49 / 15.25 |
| check | b2-specs | 0.9640 | 0.9620 | 21 / 17 | 0.627 | 14.49 / 13.89 |
| conditions control | ref (no Choice item) | 0.9695 | 0.9695 | 0 / 0 | 1 | 13.91 / 14.18 |

No supported loss (FR-010, SC-003); the set leans toward the model, so no second set (the p < 0.2 trigger is for a lean
against). No measurable slowdown when a holder is locked (14.49 vs 13.89 gauntlets/s, within run-to-run noise). The lock model
with the second-ply switch stays on by default. T010 is closed by this check; US2 starts.

## T011 to T014, T024 The optimizer offers Choice Specs (1:17 to 1:40 PM EST)

- T011: `_strongest_attack` (014's measure, now shared with `held_item_candidates`); `extra_item_candidates(..., level)` appends,
  after Lum, Specs (strongest attack special) or Band (physical), then Scarf, each only with a copy; the caller passes the level.
  Rotom's B2 set ends `..., lum_berry, choice_specs`; Garchomp's physical set gets no Choice item.
- T012 / T024: the `choice_item` extra set. The first build (top four special attacks by score) was dropped for every eligible member
  on B2 and B5 (Fire Blast + Flamethrower and the like: the weaker is dead). **Owner's decision: the coverage rule** (spec
  Clarifications; research R7a), applied after `/speckit-converge` (T024) and `/speckit-analyze` (3 fixes applied): the special
  attacks (with 024's variable-power moves; Grass Knot had been left out at first, an inconsistency fixed) through the pool, ranking
  and 026/027 set choice. Now offered for Infernape (Fire Blast / Focus Blast / Grass Knot / Solar Beam, no dead move), Rotom
  (Thunderbolt / Shadow Ball / Thunder / Charge Beam; Thunder and Charge Beam dead with the filler reason "its two strongest moves
  cover every League opponent"), Magnezone, Clefable, Lumineon, Spiritomb. `run.EXTRA_KINDS` gains `choice_item`.
- T013: `tests/unit/test_choice_items.py` (4 tests: Specs last for a special set only; Band and Scarf only under the post-game option,
  with the option's copy count as a positive control; the Rotom Specs set and none for Garchomp; no Band or Scarf by default and the
  36-member snapshot gains only a trailing Specs and `choice_item` extras, 0 defects). Pins updated to ignore 034's additions:
  `test_kings_rock.py`, `test_lum_berry.py`, `test_shell_bell.py`, `test_resist_berries.py`, `test_h4_items.py`; the moveset cap in
  `test_optimizer_candidates.py` grows by the two single extra sets (031's, 034's). 55 passed.
- T014: hand check: Specs last in every special set (Infernape 6/6, Rotom 3/3, Floatzel 1/6); dead moves in B2 extras 18 (16 + Rotom's
  two filler moves); member candidates 1.9 s; team build 7.1 s. Fast suite (1:28:21 to 1:40:32 PM EST): exit 0, **659 passed, 32
  deselected, 4 xfailed** (655 + 4).

## T015, T016 Acceptance on the branch (1:40:55 to 2:00:46 PM EST, alone, exit 0)

- B2 quick: the **identical winner** to `main`'s (52/50/51/50/50/53, clear 0.9280); **Choice holders: none** (Specs offered, not
  chosen). Screen: `main` 333 teams, branch 345 (12 more: item deviations 216, 2 `choice_item` extras); overlap 333 of 333; wall
  688 s vs 659 s on `main`.
- Identity evaluations (ref, b2main): identical apart from the volatile provenance fields.
- Attribution over the 36 snapshot members: every difference is `appended` (Specs last) or `appended_extra` (a `choice_item` set);
  **0 defects**; extras 272 -> 287; dead moves in extras 56 -> 67, every one with a filler reason (0 without).
- Equal levels at [52, 50, 51, 50, 50, 53], 2,000 pairs: branch 0.9430, `main` 0.9430, 0 / 0, p 1; expected average final level
  51.69 on both (diff +0.00). Candidate generation 1.7 s; team build 7.4 s.

**T016 merge rule (FR-012): pass.** No member took Specs; the Specs extra set was not chosen either.

## T017 Docs (2:01 PM EST)

README: the player description (the lock), the item list (Specs; Band and Scarf under the post-game option), the "since done" line,
the 034 block (rule, engine checks, the lock and the second-ply switch, both player checks, the known Struggle-recoil gap, the offer
rules and the Specs extra set, acceptance). FUTURE-FEATURES: H4 Choice items done; Metronome remains. RUN-STATE START HERE: the 034
block. Test counts after T018.

## T018 Gates (2:01:43 PM to 3:47:41 PM EST, alone; `evidence/gates.txt`)

Vendored engine diff against `main`: empty. `sim` diff: `gauntlet.mjs` (1 line), `expectimax2.mjs` (39), the new
`test/choice_items.test.mjs`. `src` diff: `candidates.py`, `run.py`. Hashes: `sim_code_hash` sha256:67dacb44…42f5, `platsim_code_hash`
sha256:b4fafaf0…1f4b (both changed, as expected); ledger version unchanged at sha256:821f33356f6a61bb (no entry). Node `npm test`:
exit 0, **449 pass, 0 fail** (431 + 18). Full pytest (`--durations=25`): exit 0, **691 passed, 4 xfailed** in 6,198 s (1 h 43 min;
687 + 4). README test counts updated.
