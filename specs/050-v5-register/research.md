# Research: 050

## R1. The level unit and the calibration
- **Decision**: one level lower on every member (as R0's calibration and the optimizer's team level search do). The reference plays
  2,000 gauntlets on the team's own R0 seeds, so the lowered side is paired with the cached base side.
- **Fallback**: a team not legal one level lower is calibrated one level higher (FR-002).
- **Why the same seeds**: the step is a paired difference, so the shared seeds narrow its interval.

## R2. The interval of a step
- **Decision**: the paired difference of the two sides' clear rates, with a normal interval on the paired differences
  (n = 2,000). The rule uses the point estimate, and the interval is reported. A change's interval in levels is the change's own
  paired interval divided by the step (the step's own error is reported, not compounded).

## R3. What is judged
- **v5** (FR-004): 047's panel, the candidate against the reference, per team; the stall gap of each.
- **History** (US4):
  - 046's panel against the reference;
  - 047's grid and panel against their base and the reference;
  - 048's grid against its base;
  - 049's grid against its base.
  All are read from the `runs/04x-evidence/sides/` caches. A missing cache is reported, never rerun.

## R4. Registration
- **Decision**: `V5_OPTS = { ...V4_OPTS, kPly2: 2, hitClear: true, horizon: 1, seedName: 'expectimax2-v4' }`, registered as
  `expectimax2-v5`.
- **Why `seedName`**: the trainer-AI sample streams are seeded from `seedName ?? name`. The measured candidate
  `expectimax2-v4?...` seeds from `expectimax2-v4`, so this is what makes the registered name play exactly as the candidate. Without
  it, the name would play statistically equal but different games.

## R5. Tests
`sim/test/v5_registration.test.mjs`:
- `expectimax2-v5` is registered, and its options equal the candidate's parsed knobs over `V4_OPTS`;
- on a fixed league position, its choice and scores equal the candidate's;
- v4's options are unchanged;
- `DEFAULT_PLAYER_POLICY` is untouched (Python; checked in the gate by the existing tests).
