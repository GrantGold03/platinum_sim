# Validation log: Drains and over-time heals in the battle player (041)

Times are US Eastern, read from `date`.

## T001 Before-values and scripts (1:20 PM EST)

- `main` 4c394d3 (040 merged). Branch `041-drains-heals-in-player`; the `sim`, `src`, `data` and vendored-engine diffs against `main`
  are empty.
- Hashes: sim sha256:a3dafcd2e407207ae0273945f95f33467bd5bf50fbeb96a1d3a056c35e508b84, platsim
  sha256:a42ec1100c53a946e3135378723a987a67000f0b8ccc9cc9fab7bc9a4f8831ea; ledger sha256:5db963727e2e46e6.
- Scripts copied from 040 into `scripts/`:
  - `acceptance.py` (`runs/041-evidence`, seed `041-ident`, `NEW_ITEMS` empty). Its pass rule now also requires the identity
    evaluations and the B2 winner (species, moves, items, levels, clear rate, average level) to be identical (FR-011).
  - `attribution.py` (no appended items, no new extras), `equal_levels.py` (master `041-equal|B2`), `one_gauntlet.py`.
  - `paired_policies.py`, extended:
    - each gauntlet's per-battle log hashes (the engine's timestamp-free hash), with `identical_logs` in the row;
    - `--count-moves`: full logs, the player's uses of Leech Seed, Ingrain, Aqua Ring, Wish and Dream Eater, and Dream Eater's
      failures.
  - `build_check_team.py` (T002).

## T002 The check team (1:20 PM EST)

`runs/041-evidence/teams/check.json`, built from 037's `b4-bigroot.json` by `scripts/build_check_team.py`, through `realize` and the
independent validator (no violations):

| Member | Item | Moves (source) |
|---|---|---|
| Roserade 60 | Big Root | Leech Seed (Roselia Lv 16), Ingrain (Roselia Lv 34), Giga Drain (Roselia Lv 25), Sludge Bomb (TM36) |
| Blissey 58 | Sitrus Berry | Ice Beam, Fire Blast, Thunderbolt, Water Pulse (B4) |
| Gliscor 58 | Earth Plate | Earthquake, Ice Fang, Rock Slide, Fire Fang (B4) |
| Milotic 59 | Sitrus Berry | Aqua Ring (Lv 49), Hydro Pump, Ice Beam, Aqua Tail |
| Gardevoir 60 (Synchronize) | Sitrus Berry | Wish (move relearner, Gardevoir Lv 17), Hypnosis (Lv 60), Dream Eater (TM85, Valor Lakefront), Psychic (Lv 33) |
| Lucario 59 | Fist Plate | Close Combat, Ice Punch, Iron Tail, Stone Edge (B4) |

Today's B2 winner (040's branch winner, now `main`'s: Garchomp 52, Infernape 51, Staraptor 50, Rotom 50, Floatzel 50, Weavile 53) is
saved as `runs/041-evidence/teams/b2-today.json`.

## T003 Pre-feature runs on `main`'s code (1:21:05 to 1:36:05 PM EST, alone, both exit 0)

- **Acceptance, main side**: B2 quick gives Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at 52/51/50/50/50/53, clear
  0.9280 [0.9019, 0.9475], n 500, 2 attempts, 639 s; generation 1.9 s, team build 7.0 s. It is 040's branch winner, as expected.
  Copies in `evidence/pre/`.
- **Switch-off references** (deviation from T003's text, an extension): instead of one full-log gauntlet per team, 200 gauntlets per
  team with plain `expectimax2-v4`, master `041-switchoff`, recording every battle's timestamp-free log hash (paired script). The
  branch is compared against these hashes battle by battle (T012, T014). The check team is included, as the knob-off reference for it.

  | Team | Clear | Lost at | gauntlets/s |
  |---|---|---|---|
  | benchmark | 0.9550 | Bertha 1, Cynthia 8 | 12.35 |
  | reference | 0.9650 | Cynthia 7 | 15.21 |
  | today's B2 winner | 0.9350 | Aaron 1, Lucian 5, Cynthia 7 | 18.55 |
  | check team | 0.6950 | Lucian 6, Cynthia 55 | 15.20 |

  (The second side of each row is a cache hit on the same file: the same policy on the same seeds.)
