# Contract: the `drainHeal` knob (041)

- **Syntax**:
  - `expectimax2-v4?drainHeal=0` turns the model off: the reference arm, which plays exactly as before 041.
  - `expectimax2-v4?drainHeal=1` turns it on.
  - The candidate-key parser accepts `drainHeal` like `weather` (`sim/gauntlet.mjs` `CANDIDATE_KEYS`); other values are
    `invalid_policy`.
- **Defaults**:
  - Plain `expectimax2-v4` defaults to on once the player check passes. Until then the key is absent from V4_OPTS (absent = off), so
    the branch plays like `main` and the 018 options pin is untouched until the flip.
  - v1 and v2 have no model; the knob is not read for them.
- **Guarantees**:
  - With the knob off, decisions, draws and digests equal the pre-041 fixture.
  - With the knob on, the new signature content appears only when a seed, root, ring or wish is present.
  - The existing `bigRoot` knob, when off, also turns off Big Root's boost on the new heals.
