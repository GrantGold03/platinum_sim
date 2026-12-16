# Research: 051, the Full Restore weight and the no-progress count

All runs local and read-only (no `sim/` change). Scripts and outputs: `evidence/diagnosis/`. They read the session scratchpad
paths they were run from (`prep.py` writes the `<team>_reqs.json` seed files there); rerun `prep.py` with a new output folder to
reproduce.

## R0. Which do-nothing moves the player picks (2026-12-16, 9:58 to 10:25 AM EST)

- **Method:** `trace_fail.mjs` replays `expectimax2-v5` on R0's first 1,000 seeds of stall and heal. At every chosen status
  move it records `scoreActions` for all options, then reads the game log for `-fail` or `-immune` right after the move.
- **Control:** clears equal 047's cached v5-candidate sides on 1,000 of 1,000 gauntlets per team.
- **Result** (`analyze.txt`): 315 of 7,775 executed status moves failed on stall, 199 of 8,365 on heal. The failing move
  always had the top or a tied-top score. The three kinds and their counts are in the spec's Overview.
- **Size:** stall gauntlets with a failed move cleared 0.726 (190), those without 0.785 (810). This is an upper bound, about 1.1
  points (0.3 of a level), not a measured effect.

## R1. Why the search prefers them: score breakdowns (2026-12-16, 10:40 to 11:45 AM EST)

`brk.mjs` prints v5's first-ply branches at a position: the trainer-AI prediction, every branch's probability, both actives'
HP after the turn, the leaf after one turn and the value after the second ply.

1. **Heal, Lucian, turn 7: Gardevoir 126/167 against Alakazam 76/144** (`brk_gardevoir.txt`).
   - Every attack leaves Alakazam under a quarter of its HP (Psychic to 30, Thunderbolt to 14 or 8, Magical Leaf to 35; the
     threshold is 36). The leaf then counts Alakazam at full HP when the trainer has a usable Full Restore (`leafScore`, the
     `frac = 1` line, TAI:4092 slot rule), and at the second ply the sampled trainer AI does use it.
   - So all three attacks have the same value (2.858): the damage is undone. Wish keeps Gardevoir's HP up and scores 2.942.
   - The first Wish works; the next turn's Wish fails (one is pending), and the pattern repeats (game log, `onelog.mjs`).
2. **Stall, Cynthia, turn 44: Blissey 123/384 against Togekiss 98/190, rocks up** (`brk_blissey.txt`).
   - Toxic is better after one turn (leaf 1.59 against 1.29) and worse after two (0.83 against 1.40): poisoned, Togekiss gets
     Cynthia's Full Restore, which heals it to full and cures the poison. The failing Stealth Rock changes nothing and wins.
3. **Stall, Bertha, turn 9: Roserade 153/163 against Hippowdon 189/189 (poisoned), Bertha's last Pokemon** (`brk_roserade.txt`).
   - Giga Drain takes Hippowdon to 23 or 9 HP, where Bertha Full Restores it, and the line loses its near-certain win (about 12
     against about 106). The failing third Toxic Spikes lets poison tick Hippowdon into one-hit range for next turn's Giga Drain.
   - This is playing around Full Restore range: good play (owner, 2026-12-16).

**Decision R1:** the loops come from the trainer's Full Restores. The model's prediction of the Full Restore is right (the game
and the trainer AI do it). What is low is the value of the Full Restore once spent: the leaf counts each usable Full Restore at
`wFR` = 0.1 (the 2026-10 logistic fit over greedy-v1 decisions, which had no such positions), so forcing one is worth 0.1, less
than the HP the stall keeps.

**Rationale:** a spent Full Restore cannot heal any later Pokemon, and the turn the trainer spends using it is a free turn. Both
are progress a player banks.

**Alternatives considered:**
- **Stall budget** (clarify Q1 A): discount a no-progress line by the PP or HP it costs. Helps only the Wish loop (Wish has 10
  PP); Blissey's Stealth Rock has 20 PP and its loop is not a PP loop. Dropped (clarify Q3).
- **Progress tie-break** (clarify Q1 B): would need a margin of about 0.43 (Blissey: 1.379 against 0.948), larger than most real
  differences between moves. Dropped.
- **No Full Restore in the leaf** (patched scratch copy, `pos.mjs`, `noFRLeaf`): Wish scores even higher (3.402), because the
  second ply's sampled trainer AI still uses the item. Not the lever.

## R2. The weight's effect on the three positions (2026-12-16, 11:45 AM EST; `wfr.mjs`, `wfr_flip.txt`)

| Position | 0.1 | 0.25 | 0.5 | 0.75 | 1.0 |
|---|---|---|---|---|---|
| Gardevoir / Alakazam | Wish | attack | attack | attack | attack |
| Blissey / Togekiss | Stealth Rock | Stealth Rock | Stealth Rock | Toxic | Toxic |
| Roserade / Hippowdon | Toxic Spikes | Toxic Spikes | Toxic Spikes | Toxic Spikes | Toxic Spikes |

**Decision R2:** the grid is `wFR` ∈ {0.25, 0.5, 0.75, 1.0} on v5's options (FR-008). It spans the two flips, and the third case
(good play) is unchanged across it, as the owner asked.

## R3. The candidate key

- `wFR` is already a model option (`X.opts.wFR ?? PARAMS.W_FR`, set to 0.1 in `V2_OPTS` and inherited by v4 and v5) but not a
  candidate key (`CANDIDATE_KEYS` in `sim/gauntlet.mjs` has no `wFR`; checked, with `matchW` and `horizon` present as positive
  controls).
- **Decision R3:** add `wFR` to `CANDIDATE_KEYS` with `matchW`'s parser shape: a decimal from 0 to 2 in steps of 0.05 (FR-007).
  Candidates are v4-based names, so the v5 candidate with the key is `expectimax2-v4?kPly2=2&hitClear=1&horizon=1&wFR=<w>`, seeded
  as v4 like v5 (050). No other code changes; without the key the options are unchanged, so every version is byte-identical
  (FR-005), and the change to `sim/gauntlet.mjs` changes only the code hash.

## R4. The no-progress count (FR-001 to FR-003)

- **Source:** the game logs the panel run already asks for (`log: "full"` in R0's `run_side`), reduced in Python like R0's counts.
- **A turn makes progress** when, between one `|turn|` line and the next, the trainer's side shows any of: `-damage` on `p2a`
  (any HP loss, including poison, hazards and recoil), `-status` on `p2a`, `-unboost` on `p2a`, `-sidestart` on `p2`, `faint` on
  `p2a`, `-enditem` on `p2a`, or a `-heal` on `p2a` `[from] item:` (a trainer item spent, such as a Full Restore). A `switch` on
  `p2a` ends a stretch (the trainer's active changed).
- **A stretch** is a run of at least 3 consecutive turns without progress, with the trainer's active the same Pokemon. It records
  the trainer, both actives at its start, its length and the player's moves and switches in it.
- **Output per side:** stretches, turns in them, both per gauntlet, and the top 10 (trainer, player's active, trainer's active)
  matchups by turns. Stored in the side's `counts` as `noprog`.
- **Decision R4:** the minimum length stays 3 (the spec default). The diagnosis loops are 4 or more turns; 2-turn pauses (a Wish
  then an attack) are normal play.
- **Duplicate lines:** Showdown's `|split|` sections repeat lines; the reduction works on per-turn sets of events, so repeats do
  not count twice.

## R5. The runs and the judging

- **Code hash:** the change to `sim/gauntlet.mjs` changes the code hash, so R0's cache misses and every side reruns. That is wanted:
  the no-progress count needs logs. The reruns double as the identity check: v5's and the reference's sides under the new code
  must equal 047's cached sides gauntlet for gauntlet (SC-003, stronger than 200 seeds).
- **Bases:** v5 = `expectimax2-v4?kPly2=2&hitClear=1&horizon=1` (equal to `expectimax2-v5`, 050) and the reference
  `expectimax2-v4?kPly2=2`.
- **Conversion:** 050's `steps.json` and its `change()` and `setting_verdict()` logic (imported from 050's `levels.py`), once per
  base.
- **Cost** (measured rates 9 to 18 gauntlets/s per side): grid 3 teams × (2 bases + 4 weights) = 18 sides; panel 5 more teams ×
  3 = 15 sides; about 33 sides × 2 to 4 min ≈ 1.5 h. Gates about 2 h. All local.
