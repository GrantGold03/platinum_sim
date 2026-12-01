# Data Model: H4, Metronome

## Player model state (per Pokemon)

- New fields `metMove` (the last move used, or null) and `metCount` (0 to 10).
- Root: from the live battle's `metronome` volatile (`lastMove`, `numConsecutive` capped at 10) for a Metronome holder; else null / 0.
- Updated when a holder uses a move (model on): same move as `metMove`: `metCount + 1`, at most 10; otherwise 0 and `metMove` = the move.
  A miss or no-effect result on the remembered move restores the count from before that use.
- Cleared (null / 0) when the Pokemon switches out.
- Used: the damage input's Metronome count for a holder; the damage-cache key and the state signature only when set (a holder with a
  remembered move), so states without Metronome keep today's keys and signatures.

## Optimizer

- **Item list** for a moveset: today's list (ending with the Choice items where offered), then `metronome` when the set has an attack
  (unlimited copies).

## Player check

- Team: the B2 winner with Metronome on the member that repeats a move most (R7); arms `expectimax2-v4` and
  `expectimax2-v4?metronome=0`; 2,000 pairs, Shift, fresh seeds; pairing and conditions controls.
