# Validation log: feature 037 H5, the last battle items (Light Ball, Big Root)

Branch `037-h5-light-ball-big-root` from `main` e652791, main checkout. Times US Eastern, read from the clock.

## Spec Kit stages (2026-12-02)

- specify, then clarify, with three questions:
  - no Light Ball knob and no Light Ball player check;
  - Big Root offered for every move the game boosts;
  - Dream Eater moved to the status-move work.
- plan: the engine is expected to equal the game for both items; no Liquid Ooze or Heal Block in the League.
- tasks, then analyze, with 3 findings applied:
  - critical hits and KO-capped hits handled in the Light Ball engine check;
  - the knob's default on stated;
  - the expected unchanged B2 result recorded.

## T001 Setup (11:06 AM EST)

Diffs against `main` (`src sim tests data pyproject.toml`): 0 lines. Before-values:

```
sim_code_hash platsim_code_hash: sha256:996a6b3a9d4e2f7f3d6d738633635e80e2b9806c43c8b49c0046bcad8e3945df sha256:93c0b606145fe321abe90b8297923452745865de98f431aa4fa752a3ef472539
divergence_ledger_version: sha256:4e4ef950762e7d6d
```

Scripts, copied from 036:
- `acceptance.py`: `runs/037-evidence`, seed `037-ident`, `NEW_ITEMS = {light_ball, big_root}`;
- `attribution.py`: allows only a trailing run of `light_ball`, `big_root`, in that order, and no new extras;
- `equal_levels.py`: master `037-equal|B2`;
- `hand_check.py`: the two items;
- `paired_policies.py` and `one_gauntlet.py`.

`order_counts.py` was dropped.

## T002 Pre-feature side (11:06:55 to 11:22:15 AM EST, alone, exit 0; code identical to `main` e652791)

- B2 quick: the same winner as 035's and 036's (garchomp, infernape, staraptor, rotom, floatzel, weavile at 52/50/51/50/50/53), clear
  0.9280 [0.9019, 0.9475], n 500, 741 s. No member holds either item.
- Candidate generation took 2.0 s and the full team build 7.3 s.
- Copies are in `evidence/pre/`.

## T003 The check team and the switch-off reference (`main`'s code, 11:24 AM EST)

The check team is `runs/037-evidence/teams/b4-bigroot.json`: 036's `b4-sludge.json` (B4's team) with one change. Roserade takes its
best-ranked Giga Drain set from B4's prune stage (set 1: Grass Knot, Giga Drain, Magical Leaf, Sludge Bomb) and holds `big_root` in
place of Black Sludge. The team was rebuilt through `realize` and validates. Members and levels: Roserade 60, Blissey 58, Gliscor 58,
Milotic 59, Bronzong 56, Lucario 59.

The reference is one full-log gauntlet with plain `expectimax2-v4`, master `037-switchoff-br`: cleared, 5 battles, 825 lines, hash
sha256:996a6b3a…45df. Roserade used Grass Knot 6 times and Giga Drain 0 times in it, so the model-on run is not expected to differ on
this seed. Copies are in `evidence/`.
