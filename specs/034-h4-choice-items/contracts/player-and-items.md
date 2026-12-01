# Contract: Choice items in the player and the optimizer

- Player: a Choice holder that used a move (announced: a miss or a failure counts) offers only that move on the second ply; after a
  switch it is free; a lock from the live battle carries into the search; no PP on the locked move: Struggle; a sleep, freeze,
  flinch or full-paralysis turn does not lock; Struggle does not lock; no Choice item: no lock. The knob off (`choiceLock=0`):
  decisions equal today's. Replay byte-identical.
- `expectimax2-v4?choiceLock=0` and `?choiceLock=1` are valid candidates; other values are `invalid_policy`.
- `extra_item_candidates(const, moveset, led, level=100)` ends, after Lum, with `choice_specs` (strongest attack special, a copy
  exists), `choice_band` (strongest attack physical, a copy exists), `choice_scarf` (an attack, a copy exists); existing entries keep
  their order. Default options: only `choice_specs` can appear.
- `member_candidates` may add one extra set of kind `choice_item` (four special attacks, held with `choice_specs`), or record why
  not in `dropped_extras["choice_item"]`. `run.EXTRA_KINDS` includes `choice_item`.
