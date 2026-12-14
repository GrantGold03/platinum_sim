# Data Model: 049

- **Knob `matchW`**: a number from 0 to 2 in steps of 0.05; absent (0, off) in v1/v2/v4; candidate key `matchW=<w>`.
- **Leaf term**: `matchW × clamp(race(player's active, opponent's active), -1, 1)` on the leaf position after the post-KO
  replacements (the opponent's by the trainer AI's PostKOSwitchIn prediction, then the player's best counter); 0 when terminal or
  when either side has no active Pokemon alive after the replacements.
- **Grid and panel rows**: as in 047 and 048, plus `lost_at` per trainer and the voluntary-switch count per side.
