# Validation log: feature 036 H5, battle items (Quick Claw, Zoom Lens, Black Sludge)

Branch `036-h5-battle-items` from `main` 7a214c3, main checkout. Times US Eastern, read from the clock.

## Spec Kit stages (2026-12-01)

The owner chose one feature for the three items (above the size guideline; recorded in the plan's Complexity Tracking). specify;
clarify (no question: scope, offer rules, knobs and the stop rule already settled); plan; tasks; analyze (2 findings applied: a priority
test for Quick Claw; the task count).

## T001 Setup (7:28 PM EST)

Diffs against `main` (`src sim tests data pyproject.toml`): 0 lines. Before-values:

```
sim_code_hash platsim_code_hash: sha256:119de5d21b95c00a58890601867a99d2d249c21755c09173411269971b966b97 sha256:066fa8925b7cc3bf97a78688477b53b3b00ab4c4112ee92c6d71750e79a45e28
divergence_ledger_version: sha256:4e4ef950762e7d6d
```

Scripts (from 035): `acceptance.py` (`runs/036-evidence`, seed `036-ident`, the three items), `attribution.py` (only a trailing
run of zoom_lens, quick_claw, black_sludge in that order; no new extras), `equal_levels.py` (master `036-equal|B2`),
`hand_check.py`, `paired_policies.py`, `one_gauntlet.py`, and `order_counts.py` (per member: turns moving after the foe, and
missable moves then; self-test on a hand-made log passed).

## T002 Pre-feature side (7:28:28 to 7:42:34 PM EST, alone, exit 0; code identical to `main` 7a214c3)

B2 quick: the same winner as 035's (52/50/51/50/50/53, clear 0.9280, 671 s); no holder of the three items. Copies in `evidence/pre/`.

## T003 The check teams and the switch-off references (`main`'s code)

`order_counts.py`, 200 gauntlets of the B2 winner under Shift, master `036-order` (998 battles, 192 cleared): moved after its foe /
used a missable move then: **Garchomp 633** / 18, Rotom 271 / 2, Staraptor 179 / 0, **Infernape 42 / 22**, Weavile 17 / 0,
Floatzel 9 / 1. Quick Claw on Garchomp (in place of its Sitrus Berry); Zoom Lens on Infernape (in place of its Expert Belt; Fire Blast
85%); Black Sludge on Roserade in the B4 benchmark team (`runs/bench-010/B4`, in place of its Meadow Plate). All three validate. One
full-log gauntlet each with plain `expectimax2-v4` (masters `036-switchoff-qc`, `-zl`, `-bs`), all cleared; saved in `evidence/`.

A correction made at implementation (spec and research updated): today's player does not "always trigger" a Quick Claw; it reads the
claw from the trainer-AI state's per-turn draw (`X.speedRand`), which the real battle does not use, and treats it as certain.

## T004, T005 Engine against game (7:52 PM EST)

`sim/test/battle_items.test.mjs` part 1, **3/3 pass**, no difference (no ledger entry, no patch, the references stay valid):
- Quick Claw: a slower Lv 40 Bronzong moved first on 39 of 200 seeded turns (20% expected), 0 of 200 without the claw (the control).
- Zoom Lens: moving second, Hypnosis (60) hit 196 of 277 uses with the lens (game 72%) and 155 of 277 without (60%); counted per use
  (a frozen Bronzong uses none).
- Black Sludge: Roserade below full HP +maxHP/16; at full HP no change; Bronzong -maxHP/8.
Test errors on the way, fixed: Milotic's Mirror Coat (priority -5) as the foe's reply made the holder always move first; counting Zoom
Lens hits per turn instead of per use (Ice Beam's freezes) lowered both rates.

## T006 to T011 The player models the three items (7:52 PM EST)

- T006 Quick Claw: `speedInfo` weights the claw outcomes 0.2 / 0.8 per holder (speed ties 0.5 only when speed decides). A defect found
  by the tests and fixed: forcing `speedRand` changed nothing, because `compareBattlerSpeed` keeps 017's per-decision speed-pair
  memo (with the first claw reading); the claw branch now calls `compareBattlerSpeedDirect`. Without a claw, the cached call is
  unchanged. T007 Zoom Lens: `hitChance(..., targetMoved)` x120/100 after Wide Lens; `execMove` and `statusMove` pass it. T008 Black
  Sludge beside Leftovers. T009 knobs `quickClaw`, `zoomLens`, `blackSludge`.
- T010 part 2: 5 tests (pFirst 0.2 for a slower holder, 1 for a faster one, 0 without a claw, and the knob off keeps today's reading
  from the AI state's draw, pinned; a foe's Quick Attack hits the claw holder in every branch; Zoom Lens 0.6 vs 0.72 by
  `targetMoved`, 0.72 in a turn moving second, knob off 0.6; Black Sludge's three cases and the knob off; the knobs parse).
- T011: `battle_items` + `replay` + `expectimax2` + `metronome` + `choice_items`: **46/46** (replay byte-identical). Switch-off per
  item: each knob off gives a log identical to `main`'s; the model-on log differs for Quick Claw and Black Sludge (discriminating),
  not for Zoom Lens on its seed (weak there). Greedy: no code change.

## T012 Player checks (7:52:39 to 8:29:57 PM EST, alone; Shift; fresh seeds per item) — **all pass**

| Item, team, seeds | A (model) | B (knob off) | only A / only B | exact McNemar p |
|---|---|---|---|---|
| Quick Claw on Garchomp, B2, `036-qc1` | 0.9450 | 0.9420 | 63 / 57 | 0.648 |
| Zoom Lens on Infernape, B2, `036-zl1` | 0.9050 | 0.9090 | 17 / 25 | 0.28 |
| Black Sludge on Roserade, B4, `036-bs1` | 0.8260 | 0.8275 | 48 / 51 | 0.841 |

Pairing controls (`--self`) and conditions controls (`ref`, holding none of the items) all 0 / 0. No supported loss; none leans
against its model below the p < 0.2 trigger, so no second sets. The three models stay on by default.

## T013 to T015 The optimizer offers the three items (8:31 to 8:46 PM EST)

- T013: after Metronome, Zoom Lens (a set with a missable attack), Quick Claw (a set with an attack), Black Sludge (a Poison-type member,
  any set).
- T014: `tests/unit/test_battle_items.py` (3 tests: the Zoom Lens / Quick Claw rules on fixed sets; Black Sludge only for Roserade,
  also on a no-attack set; the 36-member snapshot gains only the trailing items, 0 defects). Pins updated to ignore them in
  `test_metronome.py` (`_no_036`), `test_choice_items.py`, `test_lum_berry.py`, `test_kings_rock.py`, `test_shell_bell.py`,
  `test_resist_berries.py`, `test_h4_items.py`. 60 passed.
- T015: hand check: Zoom Lens exactly on the sets that also get Wide Lens (a missable attack), Quick Claw on every attacking set, no Black
  Sludge on B2 (no Poison type); dead moves 18 (unchanged); team build 7.0 s. Fast suite (8:35:01 to 8:46:52 PM EST): exit 0, **664
  passed, 32 deselected, 4 xfailed** (661 + 3).

## T016, T017 Acceptance on the branch (8:47:10 to 9:06:52 PM EST, alone, exit 0)

B2 quick: the **identical winner** (52/50/51/50/50/53, clear 0.9280); **holders of the three items: none** (offered, not chosen).
Screen: `main` 377 teams, branch 423 (46 more; item deviations 294); overlap 377 of 377; wall 703 s vs 671 s. Identity evaluations:
identical. Attribution over the 36 members: every difference `appended`; **0 defects**; extras 287 -> 287; dead moves 67 -> 67. Equal
levels at [52, 50, 51, 50, 50, 53]: both 0.9420, 0 / 0, p 1; level difference +0.00. Team build 7.2 s.

**T017 merge rule: pass.** No member took any of the three items.

## T018 Docs (9:07 PM EST)

README (player description, item list, the 036 block), FUTURE-FEATURES (H5 first batch done; the rest of H5 remains), RUN-STATE.

## T019 Gates (9:07:27 PM to 10:57:10 PM EST, alone; `evidence/gates.txt`)

Vendored engine diff against `main`: empty. `sim` diff: `gauntlet.mjs`, `expectimax2.mjs`, the new test. `src` diff: `candidates.py`.
`data` diff: none (no ledger entry). Hashes: `sim_code_hash` sha256:996a6b3a…45df, `platsim_code_hash` sha256:93c0b606…2539. Node
`npm test`: exit 0, **467 pass, 0 fail** (459 + 8). Full pytest: exit 0, **696 passed, 4 xfailed** in 6,430 s (1 h 47 min; 693 + 3).
README test counts updated.
