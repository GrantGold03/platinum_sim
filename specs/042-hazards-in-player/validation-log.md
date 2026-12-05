# Validation log: 042 entry hazards in the battle player

## T001 Start (11:49 AM EST, 2026-12-05)

- Branch `042-hazards-in-player` = `main` 0f2f672 plus docs; `git diff --stat main -- sim src data pokemon-showdown` empty.
- Hashes: sim sha256:ecb8e501..., platsim sha256:508f4ed4...; ledger sha256:cbcf87eed795b7fc (81 entries).
- Scripts copied from 041 into `scripts/`: `acceptance.py` (`runs/042-evidence`, seed `042-ident`, both identity evaluations
  must be identical), `attribution.py`, `equal_levels.py` (master `042-equal|B2`), `one_gauntlet.py`, `paired_policies.py`
  (`--count-moves` now counts Stealth Rock and Toxic Spikes and their `-fail`).

## T002 Standing teams and the check team

- **Standing teams re-checked from their files** (`grep -c -i` for stealth_rock, toxic_spikes and the display names): benchmark
  team 0, reference team 0, today's B2 winner 0, 014's B2 team 0, the replay fixture 0. Positive controls: the check team's file
  gives 1 for stealth_rock; 014's B2 team gives 1 for earthquake.
- **Check team** (`scripts/build_check_team.py`, from 041's): realize and the independent validator pass; `load_and_validate` reads
  it back. Roserade 60 Big Root: Leech Seed, **Toxic Spikes (Pre-evolution level-up (Roselia Lv 28))**, Giga Drain, Sludge Bomb;
  Blissey 58 Sitrus: Ice Beam, Fire Blast, Thunderbolt, **Stealth Rock (TM76, Oreburgh City Gym gift, 1 copy)**; Gliscor 58,
  Milotic 59, Gardevoir 60, Lucario 59 as 041's. Resource use includes TM76: 1 and the Shiny Stone: 1.
- `runs/042-evidence/teams/b2-today.json` copied from 041's (Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile).

## T003 Pre-feature evidence on `main`'s code (11:49:52 AM to 12:05 PM EST, alone, all exit 0)

- **Acceptance, main side** (`acceptance.py --side main --workers 16`): B2 quick winner Garchomp, Infernape, Staraptor, Rotom,
  Floatzel, Weavile at 52/51/50/50/50/53, clear 0.9280 [0.9019, 0.9475], n 500, 2 attempts, 636 s. Candidate generation 1.9 s; team
  build 7.0 s. The same winner and levels as 041's acceptance. Copies in `evidence/pre/`.
- **Switch-off references** (`expectimax2-v4`, 200 gauntlets per team, master `042-switchoff`, every battle's log hash):

  | Team | Clear | gauntlets/s |
  |---|---|---|
  | benchmark | 0.9450 | 11.90 |
  | reference | 0.9850 | 12.02 |
  | today's B2 winner | 0.9400 | 17.37 |
  | check team | 0.8800 | 15.89 |

  The first attempt used `--self`, which plays only the first team (the script's rule), so the other three were run again without
  it; the benchmark team came from the cache. The `--self` run gave 0 discordant pairs (identical logs).
- **Today's player on the check team**: Stealth Rock 22 uses (10 failed, a second use with the rocks already up), Toxic Spikes 12
  (0 failed), over 200 gauntlets. Today's player treats both as doing nothing, so these are leftovers in its ranking.
