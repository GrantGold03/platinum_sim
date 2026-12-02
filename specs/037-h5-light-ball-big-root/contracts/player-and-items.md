# Contract: Light Ball and Big Root in the player and the optimizer

- **Player**:
  - A Pikachu holding a Light Ball does double power in `calcDamage`, for both classes. Another species holding it gets no change.
  - A Big Root holder's draining attack heals `floor(max(1, floor(d/2)) × 130/100)`, capped at maximum HP.
  - Without Big Root, or with the knob off, the player's decisions are today's.
  - The replay is byte-identical.
- **Knob**: `expectimax2-v4?bigRoot=0` and `?bigRoot=1` are valid candidates. Other values are `invalid_policy`. There is no
  `lightBall` knob.
- **Optimizer**: `extra_item_candidates` ends, after Black Sludge, with:
  - `light_ball`, for every set of `SPECIES_PIKACHU`;
  - `big_root`, for a set with Absorb, Mega Drain, Giga Drain, Leech Life, Drain Punch, Dream Eater, Leech Seed, Ingrain or Aqua Ring.

  Existing entries keep their order.
