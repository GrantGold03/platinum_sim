# Data Model: 047

## Knob `horizon` (new)

- **Values**: integer 0..8. 0 (absent) in v1, v2 and v4. Candidate key `horizon=N`.
- **Effect**: the leaf of a non-terminal position is `leaf(roll(S, H))`, where `roll` clones S and applies `endOfTurn` H times,
  stopping at a terminal state.

## Grid row / panel row (measurement)

- **Fields**: team, arm (reference, base or `h=N`), n, clear rate, Wilson CI, only-A / only-B against the base and against the
  reference, p, verdict, gauntlets/s, failed moves (Soft-Boiled, Wish, others), voluntary switches, turns.
