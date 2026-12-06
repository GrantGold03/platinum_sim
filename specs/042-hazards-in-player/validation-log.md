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

## T004 and T005 Engine against game (12:04 PM EST)

`sim/test/hazards.test.mjs`, engine part (5 tests); every result agrees with research R1:
- **H1a/H1b**: a second Stealth Rock fails; entries lose floor(maxHP / d), minimum 1, with d = 2 (Yanmega, Vespiquen), 4 (Houndoom,
  Rapidash, Togekiss), 8 (Milotic), 16 (Garchomp), 32 (Lucario).
- **H1d/H1f**: a faint replacement takes the rocks; a replacement at 1 HP faints to them and the trainer replaces it before the next
  turn (the next one, Scizor, loses 1/8). The gauntlet's Shift offer (`sim/gauntlet.mjs` `shiftWanted`, `shiftOffer`) is made whenever
  the trainer has a switch request and the player's active stands, so it is offered again for that replacement, as the game's
  `ReplaceFainted` gate does (code reading).
- **H2a-H2e**: one layer poisons Milotic; a third layer fails; two layers badly poison Garchomp; Togekiss (Flying), Lucario (Steel)
  and Bronzong (Levitate) are untouched; a poisoned Pokemon keeps its status; Roserade and Drapion are not poisoned and remove the
  layers.
- **H3a/H3b**: rocks laid before the layers: Hippowdon loses 1/16 to the rocks and is badly poisoned (the game's result); the rocks'
  damage line comes before Sand Stream's weather line. **H4**: the toxic counter resets when Hippowdon switches back in.
- First runs failed on the test, not the engine: the turn's end adds the first toxic tick (the expected loss now includes it), and
  Showdown reorders the party after each switch, so a stored party slot sent in Whiscash (the slot is now looked up each time).

Ledger: four entries, accepted (`mech-toxic-spikes-synchronize-after-drag` with the 043/044 condition,
`mech-toxic-spikes-magic-guard-poison-type`, `mech-toxic-spikes-mold-breaker`, `mech-hazard-order`). 85 entries, version
sha256:cbcf87eed795b7fc → **sha256:5fb6fea51f6ce310**. `tests/integration/test_divergences.py`: 5 passed, exit 0.

## T006 to T012 The model (knob `hazards`, absent from V4_OPTS = off)

- Code: `sim/policy/expectimax2.mjs` (the side's `rocks` and `tspikes`, each Pokemon's `entered`; `rootState`, `signature`,
  `statusMove`, `entryHazards` and `rockDamage` called from `doSwitch`, `pendingHazards` in `leafValue`, `shadowBattle`, header notes)
  and `sim/gauntlet.mjs` (`CANDIDATE_KEYS.hazards`). Rock effectiveness comes from the game's type table already parsed by
  `sim/damage.mjs` (`TYPE_CHART`; Rock: super-effective 20 against Fire, Ice, Flying, Bug; not very effective 5 against Fighting,
  Ground, Steel; read 12:00 PM). `entered` is Showdown's `previouslySwitchedIn > 0`, which is set only in the Pokemon's constructor
  and counts every switch-in, leads included (`pokemon-showdown/sim/pokemon.ts:476`, `sim/battle-actions.ts:151`).
- `sim/test/hazards.test.mjs`: 12 tests (5 engine, 7 player), exit 0. The player tests call `doSwitch` directly for the entries;
  the Shift prompt (`scoreShift`) and a voluntary AI switch (`resolveTurn`) reach the hazards through the same `doSwitch` (code
  reading, EX `scoreShift` and `resolveTurn`), and the control-mode run below exercises them in real battles.

## T013 Checks (12:06 to 12:15 PM EST, alone, all exit 0)

- **Suites**: replay, expectimax2, hazards, drainheal, weather, policy_speedups: 69 pass, 0 fail. The replay matches (knob absent).
- **Switch-off and identity** against `main`'s T003 hashes (200 gauntlets per team, master `042-switchoff`, every battle's log hash):

  | Team | `hazards=0` = main | `hazards=1` = main | Clear on / off | Discordant (on / off) |
  |---|---|---|---|---|
  | benchmark | yes | yes | 0.9450 / 0.9450 | 0 / 0 |
  | reference | yes | yes | 0.9850 / 0.9850 | 0 / 0 |
  | today's B2 winner | yes | yes | 0.9400 / 0.9400 | 0 / 0 |
  | check team | yes | no | 0.8950 / 0.8800 | 21 / 18 (p 0.75) |

  Check team move uses (on / off): Stealth Rock 226 / 22, of which failed 43 / 10; Toxic Spikes 311 / 12, failed 0 / 0.
- **The failed Stealth Rocks**: replayed two of them in-process (seeds `042-switchoff` 11 and 18) and scored the decision with the
  knob on and off. In both, the knob-off player ranks the actions the same way: the do-nothing move first (turn 4 against a burned
  Spiritomb at 66/143 HP: 1.246 on, 0.662 off, against 0.548 / -0.036 for Ice Beam). The model knows the second Stealth Rock fails;
  it picks it as a pass, because today's leaf prefers keeping a weakened foe in to bringing in the next one. A pre-existing trait of
  the player, not of 042; noted for the retune.
- **Control modes** `PLATSIM_X2_CHECK=1 PLATSIM_AI_CHECK=1`, `expectimax2-v4?hazards=1`: the benchmark set (40 gauntlets): AI checks
  20,832,782, merge checks 193,500, key checks 427,639, 0 mismatches. The check team through the pool (100 gauntlets, `--self`,
  Stealth Rock 117 uses, Toxic Spikes 151): exit 0, 0 discordant pairs, 2.5 to 2.9 gauntlets/s (the modes were active).
- **Greedy**: `sim/policy/greedy.mjs` unchanged (diff against `main` empty).

## T014 The pre-evolution note (12:20 to 12:31 PM EST)

- **Renderers**: the move sources are rendered only by `src/platsim/report/csv_report.py` `move_source`, used by the CSV and by the
  spreadsheet (`xlsx.py` imports `team_rows`); `team.txt` (the Showdown export) and `explain.py` print no move source.
- **Rule** (research R3): a `pre_evo_level_up` move gets "; keep it as <Pre> until Lv N, then evolve" when the stage evolves towards
  the member by anything other than reaching a level (a stone, friendship, a held item, a trade, ...). For a level evolution the
  legality code already keeps the move below the evolution level (`stage_max`), so no note. Rendering only: `result.json` is
  unchanged.
- **Checks**: `tests/unit/test_reports.py`: 20 passed (the new test: Roselia → Roserade noted; Monferno → Infernape and Kirlia →
  Gardevoir not; Kirlia → Gallade, a Dawn Stone, noted). Hand checks: Budew (friendship) and Sneasel (Razor Claw at night) noted.
- **The check team evaluated** (`platsim evaluate`, 50 runs, seed `042-report`): Roserade's three moves read "Pre-evolution level-up
  (Roselia Lv 16 / 28 / 25); keep it as Roselia until Lv ..., then evolve" in the CSV and in the spreadsheet (3 cells); `result.json`
  has no note (0 matches).
- **Standing teams' report text**: the reference team (10 pre-evolution moves), the benchmark team and today's B2 winner (2): no
  change. **014's B2 team: Weavile's Ice Shard** ("Pre-evolution level-up (Sneasel Lv 49)") now says to keep it as Sneasel until Lv
  49. That is a correction: Sneasel evolves by levelling with a Razor Claw at night, so a player who evolved it earlier would never
  learn Ice Shard, and the report did not say so.

## T015 Player check (12:19:54 to 12:28:06 PM EST, alone, exit 0)

The paired script under Shift, `expectimax2-v4?hazards=1` against `expectimax2-v4?hazards=0`, same seeds per pair, master suffix
`042-hz1` (fresh seeds), with the move-use counts:

| Control or check | n | Model | Reference | only model / only reference | p | verdict | lost at (model / reference) |
|---|---|---|---|---|---|---|---|
| pairing control (`--self`) | 2,000 | 0.8755 | 0.8755 | 0 / 0 | 1 | OK | identical |
| **check team** | 2,000 | **0.8755** | **0.8430** | **269 / 204** | **0.0032** | **model better** | Cynthia 244 / 304, Lucian 4 / 8, Flint 1 / 2 |

- Move uses (model / reference): **Stealth Rock 2,352 / 202**, of which failed 362 / 93; **Toxic Spikes 3,203 / 116**, failed 0 / 0.
- **Rule**: no supported loss; the check leans towards the model, so no second set (p < 0.2 only against the model triggers one).
- The failed Stealth Rocks (15% of the model's uses, 46% of the reference's) are the turn-passing trait recorded at T013: the player
  sometimes prefers a move that does nothing, and a second Stealth Rock is one. For the retune.
- Speed in the pool (the model side first): 14.23 against 15.02 gauntlets/s.

## T016 Standing teams' identity and speed (12:28:13 to 12:35:38 PM EST, alone, exit 0)

500 gauntlets per team, master `042-speed`, in both orders:

| Team | Logs identical (both orders) | On, gauntlets/s (first / second) | Off (first / second) | Mean on / off |
|---|---|---|---|---|
| benchmark | yes, 0 / 0 discordant | 13.27 / 16.58 | 14.15 / 15.61 | 1.00 |
| reference | yes | 15.95 / 17.91 | 16.13 / 17.91 | 0.99 |
| today's B2 winner | yes | 18.30 / 18.37 | 18.36 / 18.68 | 0.99 |

With T013's 200 per team, 700 gauntlets per standing team have every battle log identical with the model on. The side run second is
faster (warm workers); averaged over both orders the cost is within noise (SC-007).

## T017 Default on (12:35 PM EST)

V4_OPTS gains `hazards: true`; the 018 options pin gains it. **The replay matches without re-recording** (no replay team carries
either move). Tests: replay, expectimax2, hazards, drainheal, weather: 63 pass, 0 fail, exit 0.

## T018 and T019 Branch side and the merge rule (12:36:23 to 12:54:20 PM EST, alone, exit 0)

- **B2 quick on the branch**: the same winner as `main`'s (Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at
  52/51/50/50/50/53), clear 0.9280 [0.9019, 0.9475], n 500, 2 attempts, 638 s. Identical on species, moves, items, levels, clear rate
  and expected average final level.
- **Screen**: 423 teams on both codes, all overlapping. **Snapshot**: all 36 member variants identical (0 defects); generation 2.2 s,
  team build 7.6 s (main 1.9 and 7.0).
- **Equal levels**: 0.9415 on both, 0 / 0 discordant. Expected average final level 51.69 on both.
- **Identity evaluations** (200 runs each): the reference team and 014's B2 team both identical apart from the code-version fields.
  The report's new note is rendering only, so `result.json` is unaffected even for 014's B2 Weavile.
- **Merge rule (FR-011): holds.** Copies in `evidence/post/`.
- The run ended at 12:54 PM; my wait on it (`until ! pgrep -f ...`) matched its own command line and never returned, so the work
  sat idle until the owner asked at 6:49 PM. Recorded in RUN-STATE's traps.

## T020 Docs (6:55 PM EST)

README (the player description; a 042 block), FUTURE-FEATURES (042 done; the Roar / Whirlwind condition for 043 and 044; the
turn-passing trait for the retune), RUN-STATE START HERE (older entries kept: 8 lines in, 5 out).

## T021 Gates (6:50:04 to 8:29:41 PM EST, alone)

- Vendored engine diff against `main` empty; the `sim`, `src`, `data` and `tests` diffs as planned (expectimax2, gauntlet, the new
  test, the options pin, the ledger source and the regenerated ledger, the report and its test).
- Hashes: sim sha256:74665117..., platsim sha256:ea869bd6...; ledger sha256:5fb6fea51f6ce310.
- **Node** `npm test`: **535 pass, 0 fail, exit 0** (6:50:04 to 6:52:16 PM).
- **Full pytest** `uv run pytest -q --durations=25`: **709 passed, 4 xfailed, 1 warning in 5,842 s (1 h 37 min), exit 0**. The
  warning is the third-party Starlette / `httpx` deprecation, as at 040 and 041.
- Record: `evidence/gates.txt`.

**Merge rule holds** (T019, plus both gates pass): fast-forward `main` by the owner's rule.
