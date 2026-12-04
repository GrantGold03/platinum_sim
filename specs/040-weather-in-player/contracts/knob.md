# Contract: the `weather` knob (040)

- **Syntax**:
  - `expectimax2-v4?weather=0` turns the model off: the reference arm, which plays exactly as before 040.
  - `expectimax2-v4?weather=1` turns it on.
  - The candidate-key parser accepts `weather` like `bigRoot` (`sim/gauntlet.mjs` `CANDIDATE_KEYS`).
- **Defaults**:
  - The default for plain `expectimax2-v4` is on, once FR-007 passes. Until then it is off, so the branch's default play equals
    `main`'s.
  - v1 and v2 have no weather model; the knob is not read for them.
- **Guarantees**:
  - With the knob off, decisions, draws and digests equal the pre-040 fixture.
  - With the knob on, the new signature and damage-key content appear.
