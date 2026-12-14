# Research: 049 replacement-aware KO

## R1. Where the replacement is predicted

- **Decision**: reuse `replaceFainted(X, S)` on a clone of the leaf state.
- **Rationale**: it is the search's existing post-KO step (the second ply calls it). It runs the trainer AI's PostKOSwitchIn
  through `predictOpponent(X, S, 'repl', 1)`, then picks the player's replacement by the best `matchupScore`, in that order. That
  is exactly FR-002 and FR-013 (clarify Q2), with the same budget and the same memo, so a ply-2 state and its leaf share
  predictions. Entry effects (hazards from 042, Intimidate, weather abilities from 040) come with `doSwitch`.
- **Alternatives**: a separate prediction with a larger K (rejected: FR-002 fixes the budget, and it would cost more views);
  scoring every remaining opponent Pokemon by the worst case (rejected: not the game's AI).

## R2. The matchup score

- **Decision**: factor `race(X, T, mm, foe)` out of `matchupScore`: the best expected damage fraction each way, divided by the
  target's remaining HP fraction (floored at 0.05), dealt minus taken. The leaf term is `w × clamp(race, -1, 1)`.
- **Rationale**: FR-003 asks for the existing damage-race score. `matchupScore` resets boosts and marks the Pokemon fresh because it
  scores a Pokemon that is coming in. A leaf's active Pokemon is on the field, so its boosts count. The factored `race` lets
  `matchupScore` keep its exact behaviour while the leaf reads the actives as they are.
- **Bound** (corrected 2026-12-14 during T005): the first draft said the raw race is unbounded. It is not for ordinary moves.
  The model caps every damage outcome at the target's HP (a KO outcome is exactly the remaining HP), so damage dealt over the
  target's HP fraction is at most 1, and the same holds for damage taken. The race is therefore in [-1, 1], **except for
  fixed-damage moves** (Seismic Toss, Night Shade, Dragon Rage, Sonic Boom: `damageOutcomes` returns the fixed amount uncapped).
  The clamp to [-1, 1] stays, for those. The test exercises it with Seismic Toss against a Houndoom at 10 HP. The spec's edge case was
  reworded to match.

## R3. The order inside the leaf

- **Decision**: clone, replace, horizon (047, if H > 0), score, add the term on the final actives.
- **Rationale**: the spec's edge case (the horizon runs after the replacement). The term then describes the matchup the score's
  HP reflects. Terminal positions (a side with nothing left) get neither replacement nor term: a win or loss needs neither.
- **No clone or replacement when w = 0**: the guard keeps today's leaf byte-identical (FR-005).

## R4. The knob

- **Decision**: `matchW`, parsed as a decimal from 0 to 2 in steps of 0.05 (`/^\d(\.\d{1,2})?$/`, value ≤ 2, a multiple of
  0.05). Absent in V1/V2/V4_OPTS.
- **Rationale**: the grid values {0.1, 0.25, 0.5, 1} need decimals, unlike H. A bounded grid of values rejects typos.

## R5. Tests

`sim/test/ko_replacement.test.mjs`, on `leagueBattle` positions as in 047 and 048's tests:
- w = 0 equals today's leaf on a set of positions (alive, foe fainted, own fainted, both fainted, terminal);
- foe fainted: the leaf with w equals today's leaf on a clone after the hand-applied `replaceFainted`, plus `w × clamp(race)`;
- the replacement is the AI's: compare with `predictOpponent(...,'repl',1)` directly;
- both alive: today's leaf plus `w × clamp(race)` on the actives, with boosts counted;
- terminal: unchanged;
- the search state is unchanged after the call, and the battle's PRNG and the AI's RNG are not advanced;
- a positive control on direction: a player's active that the replacement counters scores lower than one it does not.

## R6. Measurement

- **Grid** (FR-008): w ∈ {0.1, 0.25, 0.5, 1} plus the base `expectimax2-v4?kPly2=2&hitClear=1`, on b2thr, stall, heal and rain,
  2,000 paired gauntlets, seeds `v5-r0|<team>`, Shift, decomp-ai, McNemar exact. Reuses `research/v5-retune/r0_baseline.py`'s
  `run_side` with `R0.SIDES` redirected, as 046 to 048 did.
- **Rule** (FR-009): no supported loss on any grid team; highest b2thr; ties within 0.5 points to the smaller w; if all lose, off.
- **Panel** (FR-010): the reference, the base, `&matchW=w`, `&horizon=1`, `&matchW=w&horizon=1`, on the eight teams.
- **Lucian check** (SC-004, US1-2): the losses at Lucian from `lost_at`. An evidence trace re-scores the diagnosis position with
  w on.
