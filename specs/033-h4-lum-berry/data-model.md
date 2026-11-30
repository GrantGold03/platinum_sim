# Data Model: H4, Lum Berry

## Player model state (per Pokemon, existing fields)

- `status` (`''`, `slp`, `par`, `psn`, `tox`, `brn`, `frz`), `slp` (sleep turns), `tox` (toxic counter), `yawn`, `item`.
- **Lum cure** (new rule, no new field): when the model sets `status` on a Pokemon whose `item` has hold effect
  `HOLD_EFFECT_STATUS_RESTORE` and `opts.lum !== false`: `status = ''`, `slp = 0`, `tox = 0`, `item = ''`. Applied at: a landed status
  move, Rest (after the HP is restored), Yawn turning into sleep.
- A status that does not land (immunity, existing status, a miss) leaves `item` unchanged.
- A consumed berry stays consumed (the item field is part of the state and its key).

## Optimizer

- **Modelled League status moves**: League party moves whose effect is one of `STATUS_SLEEP`, `STATUS_PARALYZE`, `STATUS_POISON`,
  `STATUS_BADLY_POISON`, `STATUS_BURN`, `STATUS_SLEEP_NEXT_TURN` (today Yawn, Will-O-Wisp, Toxic).
- **Lum offered** for a member: at least one such move can affect it (type and ability immunities, R4).
- **Item list** for a moveset: today's list, then Lum Berry last when offered.

## Player check

- Team: B2 winner with Lum on the member most often statused (R6); arms `expectimax2-v4` and `expectimax2-v4?lum=0`; 2,000 pairs,
  Shift, fresh seeds; plus the conditions control.
