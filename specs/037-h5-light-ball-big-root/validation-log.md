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

## T004, T005 Engine against game (11:25 AM EST)

`sim/test/light_ball_big_root.test.mjs` part 1: **2/2 pass**, no difference. There is no ledger entry and no patch, and T003's reference
stays valid.

- **Light Ball**: a Lv 50 Pikachu against Lucian's Bronzong (healed each turn; Bronzong replies with Calm Mind). Every engine hit
  falls inside the player's exact 16 rolls, with critical hits checked against the 16 critical rolls:
  - Thunderbolt (special): 120 hits, 8 of them critical, in 60 to 72; without the item 31 to 37;
  - Thunder Punch (physical): 120 hits, 8 critical, in 46 to 55; without the item 24 to 28.

  A Raichu holder's engine hits fall inside the undoubled rolls, which equal the player's rolls for Raichu without the item.
- **Big Root**: a Giga Drain from a Roserade at 20 HP gave 60 drains with the root and 60 without, each heal exactly
  `floor(max(1, floor(d/2)) × 130/100)` or `max(1, floor(d/2))`.
- **Not occurring in League play** (research R2): Leech Seed, Ingrain, Aqua Ring, Liquid Ooze, Heal Block.

A test-setup error was fixed along the way: build move keys use the data's form (`thunder_punch`), not Showdown's id.

## T006 to T009 The player models Big Root (11:25 to 11:31 AM EST)

- **Code**:
  - `expectimax2.mjs`: the drain heal is ×(100 + param)/100, rounded down after the halving, when the attacker's item has
    `HOLD_EFFECT_LEECH_BOOST` and `bigRoot` is not off; the header comment is updated.
  - `gauntlet.mjs`: `CANDIDATE_KEYS.bigRoot`.
  - No signature or cache-key change: the item is static data.
- **Tests**: the new test passes 5/5 (two engine checks, the Light Ball pin, the Big Root heal with the root, without it and with
  `bigRoot: false`, and the knob parsing). `replay.test.mjs`, `expectimax2.test.mjs` and `battle_items.test.mjs` pass 18/18, so the
  replay is byte-identical.
- **Switch-off check** (master `037-switchoff-br`): `bigRoot=0` on the branch gives a log identical to `main`'s reference apart from
  `|t:|` (825 lines). The model-on log is identical as well, because Roserade uses no Giga Drain on that seed.
- **Discriminating runs** (masters `037-switchoff-br2` to `-br8`, one gauntlet per arm): the model on differs from the knob off on 3 of
  7 seeds (br3, br6, br8), the three where Giga Drain was used (3, 4 and 2 uses). It is identical on the 4 seeds without one. br6 is
  saved in `evidence/`.
- **Greedy**: `sim/policy/greedy.mjs` has no held-item heal at all. A search for Sitrus, Leftovers, Life Orb and `HP_DRAIN_ON_ATK` found
  0 lines, and the file mentions items only in its state description. Nothing to change.

## T010 The Big Root player check (11:37:29 to 11:50:21 AM EST, alone, both exit 0)

2,000 pairs under Shift on fresh seeds (`--master-suffix 037-br1`). A is `expectimax2-v4`; B is `expectimax2-v4?bigRoot=0`.

| Team | A (model) | B (knob off) | only A / only B | exact McNemar p |
|---|---|---|---|---|
| `b4-bigroot.json` (Big Root on Roserade, Giga Drain set) | 0.8385 [0.8217, 0.8540] | 0.8345 [0.8176, 0.8501] | 23 / 15 | 0.256 |
| `ref` (conditions control, holds no Big Root) | 0.9755 | 0.9755 | 0 / 0 | 1 |

- The pairing control (`--self`, A twice) gave 0 discordant pairs at 1677/2000 both passes.
- Speed was 13.70 against 13.76 gauntlets per second.
- There is no supported loss, and the result leans toward the model, so no second set was needed. The model stays on by default.

Copies are in `evidence/check-br1*.txt`.

## T011 to T013 The optimizer offers both items (11:51 AM to 12:06 PM EST)

- **Code**: `candidates.py` gains `LIGHT_BALL_EFFECT`, `BIG_ROOT_EFFECT` and `BIG_ROOT_MOVES` (9 moves). After Black Sludge it appends
  `light_ball` for `SPECIES_PIKACHU` and `big_root` for a set with a `BIG_ROOT_MOVES` move. The docstring is updated.
- **Tests**:
  - `tests/unit/test_light_ball_big_root.py` is new, with 12 tests:
    - Light Ball for Pikachu on any set, and never for Pichu or Raichu;
    - Big Root for each of the 9 moves, and not for a set without one;
    - Light Ball then Big Root, in that order;
    - the 36-member snapshot gains only the trailing items, on B4 Roserade (3 sets) and B5 Torterra (1 set), with 0 defects.
  - The whole-list pins of 025 to 036 now ignore the two items, and 036's snapshot test strips them.
  - With `test_optimizer_candidates.py`: **72 passed**, exit 0.
- **Hand check**: the B2 species with Pikachu in Floatzel's place, at Lv 47. All 6 of Pikachu's sets end with `light_ball` (after
  Metronome and Quick Claw). Candidate generation for the six members took 1.9 s.
- **Fast suite** (`-m "not battle_sim"`, alone, 11:54 AM to 12:05 PM): **676 passed**, 32 deselected, 4 xfailed, exit 0, 711 s. That
  is 664 before plus the 12 new tests.
