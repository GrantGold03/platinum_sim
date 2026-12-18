# 053 diagnosis: why H = 4 loses on heal (2026-12-18, read-only)

Players: v5 = `expectimax2-v5`; H = 4 = `expectimax2-v4?kPly2=2&hitClear=1&horizon=4`. Heal's 2,000 R0 gauntlets
(`v5-r0|heal`), replayed by `scripts/diag053.mjs` with every decision logged. Raw counts: `diag.json`; Cynthia matchups:
`cynthia-matchups.txt`; breakdowns: `breakdown-h4.txt`, `breakdown-cap-prototype.txt`.

## 1. Identity (positive control)

- v5: 2000/2000 clears equal `runs/051-evidence/sides/heal__...horizon_1__2000.json`; 0 seed mismatches.
- H = 4: 2000/2000 clears equal `runs/052-evidence/sides/heal__...horizon_4__2000.json`; 0 seed mismatches.
- Pairing test (`tests/unit/test_diag053_pairing.py`): 3 passed (no divergence on equal lists; a planted change found at its index).

## 2. Discordant gauntlets

| class | count | where the loser lost |
|---|---|---|
| v5 clears, H = 4 loses | 428 | H = 4: Cynthia 409, Lucian 19 |
| H = 4 clears, v5 loses | 263 | v5: Cynthia 256, Lucian 6, Aaron 1 |
| both clear / neither | 1,211 / 98 | |

Net 165 gauntlets, almost all at Cynthia.

## 3. First divergences: not the cause

The first differing decision falls early (Lucian 296, Flint 98, Aaron 34 of the 428), and the 263 reverse cases have the same
spread (Lucian 191, Flint 48, Aaron 24) and the same kind pairs (attack → switch, attack → attack, attack → Toxic). The two
players part ways in most gauntlets before Cynthia and the later battles then differ by chance. The first divergence shows that
the players differ, not why H = 4 loses; the cause is read from how each plays Cynthia (section 4).

## 4. How H = 4 plays Cynthia (all 2,000 gauntlets, decisions in Cynthia's battle)

- Battle length: v5 18.8 turns on average, H = 4 29.0.
- Decisions (v5 → H = 4): Leech Seed 176 → 3,980; Sing 381 → 1,781; Recover 4,758 → 10,380; Toxic 2,493 → 4,629;
  voluntary switches 3,432 → 8,747; attacks 26,020 → 27,239.
- By matchup (our active vs Cynthia's):
  - Roserade vs Spiritomb (her lead): v5 attacks every time (3,843); H = 4 attacks 3,470, Leech Seed 2,230, switches 1,088.
  - Milotic vs Togekiss: v5 attacks 4,092, Recover 2,598; H = 4 attacks 1,653, Recover 6,697.
  - Milotic vs Garchomp: v5 attacks 2,130; H = 4 attacks 545, Toxic 1,766.
  - New matchups under H = 4 only (Spiritomb survives the lead): Blissey vs Spiritomb 2,950 (Sing 1,192), Milotic vs Spiritomb
    2,531 (Recover 1,406), Gliscor vs Spiritomb 610.
- Lost Cynthia battles end with Garchomp out in 379 of 502 (H = 4) and 299 of 349 (v5); Lucario 85 vs 46.
- In the battles H = 4 lost (v5-only gauntlets), H = 4's Sing missed 216 times, Toxic 164, Leech Seed 102; Dream Eater failed 135.

**Reading:** H = 4 trades direct damage for slow residual lines (Leech Seed, Toxic, Recover, Sing) and drags Cynthia's battle out
by 10 turns; her Garchomp then wins the long game.

## 5. Score breakdowns (gauntlet 0, H = 4's own play, Cynthia)

| position | v5 (H = 1) best | H = 4 best | the line H = 4 over-values |
|---|---|---|---|
| T1 Roserade 161/161 vs Spiritomb 143/143 | Grass Knot 0.698 (Leech Seed −0.097) | **Leech Seed 0.893** (Grass Knot 0.698) | Leech Seed's leaf rises −0.279 → 0.494 over 4 steps |
| T8 Milotic 84/202 vs Togekiss 179/190 (tox) | Recover 1.183 ≈ Ice Beam 1.174 | **Recover 1.564** (Ice Beam 1.188) | Recover's leaf gains 4 turns of Toxic on Togekiss plus HP |
| T28 Milotic 140/205 vs Garchomp 224/224 | Ice Beam 2.891 (Toxic 2.556) | **Toxic 2.981** (Ice Beam 2.891) | Toxic's leaf gains 1/16 + 2/16 + 3/16 + 4/16 of Garchomp's HP |

In every case a branch where the foe was hit directly gets **no** horizon credit (its leaf is the same at H = 0, 1 and 4), while a
branch with a residual (seed, poison, healing) gets four turns of it. Nobody attacks during the horizon, so the four turns are
free: Spiritomb's Psychic and Garchomp's Dragon Rush, which would KO the user within about two turns, never land. This is 047's
one-sided-horizon finding, now located: the over-credit is largest exactly when the damage race is short.

## 6. Proposed fix (for the owner's approval, FR-012)

**Race-capped horizon (`hzCap`, off by default, on top of H = 4):** the horizon runs H end-of-turn steps, but no more than the
expected number of turns until either active is knocked out by the other's best attack (expected damage × accuracy, as 049's
`race` reads it), and at least 1 step (so it never does less than v5). In a fast race (Roserade vs Spiritomb, Milotic vs Garchomp)
the horizon shrinks toward v5's H = 1; in a slow race (walls trading residuals, stall's games) it stays at 4, where 052 measured
stall's +2.75 levels.

- It is not 048's two-sided horizon: no attack damage is applied inside the horizon; attacks only set how many steps are counted.
- It is not a `wFR` or `matchW` weight.
- Strength grid (FR-005), if wanted: the cap rule as is (floor of the turns to KO), or with one extra step (floor + 1), or
  rounded up; or no grid.

**Prototype on a scratch copy** (not the repo; the same three positions, `breakdown-cap-prototype.txt`):
- T1: Leech Seed falls back to −0.097; Grass Knot 0.698 is chosen (as v5).
- T8: Recover falls to 1.183; Ice Beam 1.188 is chosen (by a hair).
- T28: Toxic falls only to 2.964 (Ice Beam 2.891): the gain there comes from the second ply (Toxic branches score 3.16 to 3.56 at
  ply 2 against 2.6 to 3.1 at the leaf), where Milotic is often KO'd and a slower matchup follows. So the cap fixes the first-ply
  over-credit but not all of it; the panel decides whether that is enough.

**Alternatives considered:** a per-step discount (simple, but also shrinks the stall lines that gave +2.75); a cap on residual
credit per step (does not address Recover); 048's two-sided horizon (ruled out by the spec).
