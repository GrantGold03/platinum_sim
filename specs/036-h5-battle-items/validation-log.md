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
