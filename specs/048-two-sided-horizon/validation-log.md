# Validation log: 048, the two-sided horizon (v5 retune R2b)

## Setup (T001, 2026-12-10)

- Branch `048-two-sided-horizon` from `main` 192069f (047 merged).
- The design is research R1 (the attack step from `damageOutcomes`, `hitChance` and `speedInfo`; charge and recharge moves at half;
  `HALVE_DEFENSE` at 0) and R2 (the speed order once per leaf; a reading of `speedInfo`, untested).

## The change and the tests (T003 to T006, 2026-12-10)

- **Order note:** the code (T005) was written before the test (T004). To keep the red step honest, the test was run against `main`'s
  `expectimax2.mjs` (the change stashed): **4 of 7 failed**, exactly the knob-on cases. The other three passed with the knob
  ignored, as they should: knob off equals 047, H = 0, and no mutation/determinism.
- **With the change:** `two_sided_horizon.test.mjs` passes 7 of 7. The test's reference implementation of research R1 is written
  independently, not by calling `horizonDamage`.
- **Node suite** inside `sim/`, 5:21 to 5:23 PM EST: **572 tests, 572 pass, 0 fail, exit 0** (565 + 7).

## v4 identity (T007, SC-002, 2026-12-10 5:24 PM EST)

v4 on this branch (sha256:a336605452160c2a...) against `main`'s R0 sides, first 200 gauntlets:
- b2: first_seeds equal; 0 discordant (183 and 183);
- stall: first_seeds equal; 0 discordant (144 and 144).

## The grid (T008, SC-003, SC-004; 2026-12-10, 5:25 to 8:15 PM EST)

The base is `expectimax2-v4?kPly2=2&hitClear=1`; candidates add `&horizon=H&horizonAttack=1`. 2,000 paired gauntlets per team and
value. Evidence: `evidence/grid-report.md`. The base sides reproduce 047's exactly (stall 0.7385, heal 0.8040, rain 0.8470, b2thr
0.7950).

| H | stall | heal | rain | b2thr | speed on stall (base 12.76/s) |
|---|---|---|---|---|---|
| 1 | **0.8200, p 7e-10 (gain)** | 0.7065, p 2e-13 (loss) | 0.7190, p 1e-24 (loss) | 0.6245, p 2e-34 (loss) | 3.56 |
| 2 | 0.7585, p 0.16 | 0.6665 (loss) | 0.6905 (loss) | 0.6275 (loss) | 2.98 |
| 4 | 0.8135 (gain) | 0.6430 (loss) | 0.6725 (loss) | 0.6420 (loss) | 2.87 |
| 8 | 0.8145 (gain) | 0.6575 (loss) | 0.6740 (loss) | 0.6355 (loss) | 2.70 |

**Result by FR-008: every value has a supported loss. H = 0 is kept, so the knob stays off, and method C is raised.** The panel
(T009, T010) is not run: the chosen setting is the base, which 047's panel already measured, and the knob-off code is unchanged
(identity).

- **SC-004 (move mix on heal):** the status share rises (0.159 → 0.189 at H = 1, 0.236 at H = 8), and failed Wishes rise from 4 to
  938 to 1,296. The over-valuation of stall play is not gone; it is worse.
- **Speed:** a quarter to a third of the base, the cost of a view (shadow battle) per scored position for the speed order.

## Diagnosis (2026-12-10, after the grid; scratch traces, `evidence/trace/diag2.mjs`)

- **The speed call has no side effects.** With the horizon damage forced to 0 (a temporary local edit, since reverted; `sim/` was
  clean afterwards), 10 heal gauntlets at H = 1 gave the same 604 decisions, 1 failing pick and 9 clears as 047's one-sided H = 1.
- **Both halves of the step hurt.** On 20 b2thr gauntlets at H = 1:

  | horizon damage | clears |
  |---|---|
  | none | 17 |
  | the player's attacks only | 13 |
  | the foe's attacks only | 15 |
  | both | 14 |

  These are small samples; the direction matches the grid.
- **Mechanism (from the traces):** the step flattens the choice between moves. When the leaf grants each side a free best-damage
  hit, a low foe is counted as knocked out in the horizon whichever move the player chose. For example, Gardevoir against Alakazam at
  40/144: Psychic, Thunderbolt and Magical Leaf score exactly the same, and a Wish while one is pending (a do-nothing move) scores
  0.001 to 0.08 above them. What separates moves (a knockout now, damage now) is washed out, and the tie goes to whatever the leaf's
  other terms favour. A deterministic expected-damage exchange is a crude extra ply that disagrees with the search's own plies.
- **Conclusion:** method A's two-sided horizon fails. Method A as a whole now gives one value with no loss: 047's one-sided H = 1,
  which fails v5's rule on b2thr. Per the owner's decision (2026-12-09), method C is the open fallback.

## Gates (T013, 2026-12-10)

- Node inside `sim/`, 8:20 to 8:22 PM EST: **572 pass, 0 fail, exit 0**.
- Full pytest, 8:22 to 10:11 PM EST: **811 passed, 4 xfailed, 1 warning in 6,504.29 s, exit 0**.
