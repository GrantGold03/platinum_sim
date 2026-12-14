# Data Model: 050

- **Step** (per team): base rate (cached reference), lowered rate, points per level (base − lowered), paired interval, `direction`
  (`down`, or `up` when the fallback was used), legality note.
- **Change in levels**: (candidate − reference or base rate) / step, with an interval; positive is a gain.
- **Verdict**: per team pass/fail (loss > 0.5 level fails), the stall gap of both players, the overall pass/fail.
- **expectimax2-v5**: the name, `V5_OPTS` (V4_OPTS + kPly2 2 + hitClear + horizon 1 + seedName `expectimax2-v4`).
