# Data Model: H5, the last battle items

## Player model (no new state fields)

- **Drain heal**: `max(1, floor(dmg/2))`, then `floor(heal × 130/100)` when the attacker holds Big Root and the knob is on. The result is
  capped at maximum HP.
- **Damage**: Light Ball is unchanged (power ×2 for Pikachu in `calcDamage`, existing).
- Knob: `bigRoot` (`0|1`, default on after its check).

## Optimizer

- **Item list** for a moveset is today's list, ending with Black Sludge where offered, followed by:
  - `light_ball`, for every set of `SPECIES_PIKACHU`;
  - `big_root`, for a set with a move Big Root boosts (R4).

  Each comes only with a copy. Big Root's single copy is enforced team-wide by the resource rule.

## Player check

- B4's team with Roserade on its best-ranked Giga Drain set, holding Big Root (R5).
