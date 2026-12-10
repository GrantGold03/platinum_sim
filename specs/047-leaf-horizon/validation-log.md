# Validation log: 047, the leaf horizon (v5 retune R2)

## Setup (T001, 2026-12-10)

- Branch `047-leaf-horizon` from `main` cd4ed26 (046 merged). `main`'s sim_code_hash is sha256:9bddfca579445e0e... (046's
  panel).
- `endOfTurn` (`sim/policy/expectimax2.mjs:1233`), read 2026-12-10. It draws no random numbers (no rng in its body; sleep and
  freeze counters change in `doMove`). Its steps:
  - Wish (`battle_controller_player.c:1085-1101`);
  - the weather countdown and the sand and hail damage (`:1113-1211`);
  - the weather abilities;
  - Ingrain and Aqua Ring, Leftovers and Black Sludge;
  - Leech Seed;
  - poison, burn and Toxic (`max(1, floor(maxHP * tox / 16))`);
  - Yawn;
  - the screen countdowns;
  - `S.turn++`.

## The change and the tests (T003 to T006, 2026-12-10)

- T004 red, before the change: 12 of 15 new tests failed. The H = 0 case, the no-mutation case and the opts case passed, as they
  should with the knob ignored.
- T005: the roll-forward at the top of `leafValue`, plus the `horizon` candidate key. `leaf_horizon.test.mjs`: 15 pass, 0 fail.
- T006: Node suite inside `sim/`, 1:27 to 1:30 PM EST: **565 tests, 565 pass, 0 fail, exit 0** (550 + 15 new). The replay and
  determinism digests are unchanged.

## v4 identity (T007, SC-002, 2026-12-10 1:30 PM EST)

v4 on this branch (sha256:2ebf2b9b4c8d225a...) against `main`'s R0 sides, the first 200 gauntlets on the same seeds:
- b2: first_seeds equal; 0 discordant (183 and 183);
- stall: first_seeds equal; 0 discordant (144 and 144).

## The grid (T008, SC-003, 2026-12-10, 1:31 to 2:22 PM EST)

The base is `expectimax2-v4?kPly2=2&hitClear=1`. 2,000 paired gauntlets per team and value. Evidence: `evidence/grid-report.md`.

| H | stall | heal | rain | failed moves on stall (base 454) | speed on stall (base 10.95/s) |
|---|---|---|---|---|---|
| 1 | **0.7715 vs 0.7385, p 0.015** | 0.8195 vs 0.8040, p 0.18 | 0.8560 vs 0.8470, p 0.16 | 635 | 10.77 |
| 2 | 0.6700, p 2e-6 (loss) | 0.7135, p 9e-12 (loss) | 0.8420, p 0.50 | 1,268 | 10.11 |
| 4 | **0.8815, p 1e-30** | 0.7370, p 4e-7 (loss) | 0.8520, p 0.53 | 5,853 | 8.64 |
| 8 | 0.8285, p 4e-12 | 0.5065, p 3e-84 (loss) | 0.8555, p 0.27 | 18,753 | 7.02 |

**Chosen H = 1** by FR-006: the only value with no supported loss on stall, heal or rain.

**Findings:**
- **H = 4 lifts the stall team to 0.88** (+14 points), which would close most of the stall gap (the check team is about 0.935). It loses 6.7 points on heal, so the rule excludes it. The leaf is clearly the lever the research said it was.
- **The effect does not change steadily with H** (H = 2 loses on both stall and heal, H = 4 wins big on stall). Parity is one candidate cause (Wish lands at the second step; Toxic's damage grows). Unverified.
- **Failed moves grow with H:**
  - stall: 454 → 635 → 1,268 → 5,853 → 18,753;
  - heal: 107 → 345 → 275 → 823 → 2,758;
  - Wishes while one is pending (stall): 122 → 152 → 640 → 1,184 → 2,582.
  **Corrected 2026-12-10 (see "Correction" below):** these counts are mostly forced or harmless (the stall Blissey has no attack,
  so once Toxic and Stealth Rock are up every move fails), not the cause. The original line read: with a longer horizon the player
  chooses moves that fail, the likely reason heal collapses at
  H ≥ 2 (heal is the team with Wish).
- **Rain** is not hurt at any H (p 0.16 to 0.53). At H = 1 it gains 0.9 points against the base, not supported.

**What this means for R3** (recorded for the retune):
- a move the model knows will fail should not be chosen over an attack when its value is only the leaf's residual;
- with that fixed, H = 4 may become acceptable on heal.

## The panel with H = 1 (T009, T010; SC-004 to SC-006; 2026-12-10, 2:23 to 3:13 PM EST)

The reference `expectimax2-v4?kPly2=2`, the base (`&hitClear=1`) and the candidate (`&hitClear=1&horizon=1`) on R0's eight teams,
2,000 paired gauntlets each. Evidence: `evidence/panel-report.md`.

**Positive control.** The reference and the base reproduce 046's panel numbers exactly on all eight teams (for example, rain 0.8710
and 0.8470).

| team | reference | base | + H = 1 | vs base | vs reference |
|---|---|---|---|---|---|
| b2thr | 0.8005 | 0.7950 | 0.7775 | 78 / 113, **p 0.014 (loss)** | 186 / 232, **p 0.028 (loss)** |
| b2 | 0.9485 | 0.9500 | 0.9500 | p 1.0 | p 0.85 |
| check | 0.9350 | 0.9350 | 0.9420 | p 0.11 | p 0.22 |
| stall | 0.7335 | 0.7385 | 0.7715 | **p 0.015 (gain)** | 392 / 316, **p 0.0048 (gain)** |
| heal | 0.8090 | 0.8040 | 0.8195 | p 0.18 | p 0.37 |
| rain | 0.8710 | 0.8470 | 0.8560 | p 0.16 | 157 / 187, p 0.12 |
| ref | 0.9825 | 0.9780 | 0.9900 | **p 0.0009 (gain)** | **p 0.028 (gain)** |
| bench | 0.9570 | 0.9565 | 0.9545 | p 0.56 | p 0.58 |

- **SC-004:** the stall team gains 3.3 points against the base (p 0.015) and 3.8 against the reference (p 0.005).
- **The stall gap** (check minus stall): reference 0.2015, base 0.1965, with H = 1 0.1705.
- **SC-005, the v5 verdict.** v5 so far (the reference + 046 + H = 1) **fails** the decided rule: a supported loss against the
  reference on b2thr (-2.3 points, p 0.028). H = 1 itself costs b2thr 1.75 points against the base (p 0.014).
  - The rain loss from 046 is no longer supported (-1.5, p 0.12).
  - Caveat: eight teams are each tested at 0.05, so one p near 0.03 can come from chance. The rule as decided counts it, and it is
    reported as a loss.
- **SC-006, speed:** base 12.29, with H = 1 11.54 gauntlets/s over the panel (-6.1%).
- **Voluntary switches:** with H = 1, fewer on the B2 teams (b2 -7%, rain -7%, b2thr -2%), more on stall (+15%) and heal (+11%).

**For R3:**
- the threshold team (b2thr) is the one v5 must not lose;
- the do-nothing moves were thought the clearest lever; the correction below shows the one-sided horizon is (R2b first);
- v5 is not registered until a panel run meets the rule (clarify Q1).

## Correction: why longer horizons lose on heal (2026-12-10, after the panel)

The grid's explanation (the player picks moves that fail) was wrong. A trace (`evidence/trace/diag_wish.mjs`, 20 heal gauntlets
on R0 seeds, the base with H = 0 and H = 4) counted picks of a Wish while one is pending, and of Recover or Soft-Boiled at full
HP: 2 of 1,181 move decisions at H = 0, 9 of 1,480 at H = 4. That is too few to cost 6.7 points. What changes is the move mix:

| move | H = 0 | H = 4 |
|---|---|---|
| Toxic | 23 | 81 |
| Leech Seed | 2 | 52 |
| Giga Drain | 8 | 51 |
| Recover | 89 | 132 |
| Hydro Pump | 60 | 29 |

Clears: 17 of 20 at H = 0, 14 of 20 at H = 4.

**Cause:** the roll-forward is one-sided. It plays H turns of residual effects with no attacks, so residual damage on the foe and
healing count, but the foe's attacks in those turns do not. Status and stall lines are over-valued, more so as H grows. That also
fits stall gaining (its plan is residuals).

**Next:** R2b (048), a two-sided horizon (each active also takes the other's expected attack damage per horizon turn), before the
search-shape work (R3, paused by the owner).

## Gates (T013, 2026-12-10)

- Node inside `sim/`, 3:13 to 3:16 PM EST: **565 pass, 0 fail, exit 0**.
- Full pytest, 3:16 to 5:12 PM EST: **811 passed, 4 xfailed, 1 warning in 6,948.83 s, exit 0**.
