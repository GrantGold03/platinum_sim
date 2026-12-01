# Data Model: H4, Choice items

## Player model state (per Pokemon)

- New field `choiceSlot`: the move slot the Pokemon is locked to, or -1. Part of the state signature.
- Set in move execution when the model is on (`choiceLock !== false`), the user holds an item with hold effect
  `HOLD_EFFECT_CHOICE_ATK`, `HOLD_EFFECT_CHOICE_SPATK` or `HOLD_EFFECT_CHOICE_SPEED`, and the move is not Struggle.
- Cleared when the Pokemon switches out (and so on fainting, which is followed by a switch).
- Root: from the live battle's `choicelock` volatile (its move id mapped to the slot), else -1.
- Second-ply actions of a locked Pokemon: only `choiceSlot` if it has PP, else Struggle.

## Optimizer

- **Item list** for a moveset: today's list (ending with Lum), then `choice_specs` when the set's strongest attack is special and a
  copy exists, `choice_band` when physical and a copy exists, `choice_scarf` when the set has an attack and a copy exists (copies:
  Specs 1; Band and Scarf 0 by default, unlimited under the post-game items option).
- **Specs extra set** (kind `choice_item`): the member's best four special attacks by the coverage rule (the optimizer's pool and
  ranking over its special attacks, with the 026/027 set choice), held with `choice_specs`; at most one per member;
  dropped with a reason (fewer than four special attacks; a duplicate; a dead move).

## Player check

- Team: B2 winner with Rotom's Wise Glasses replaced by Choice Specs; arms `expectimax2-v4` and `expectimax2-v4?choiceLock=0`; 2,000
  pairs, Shift, fresh seeds; plus the pairing and conditions controls.
