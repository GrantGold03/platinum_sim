# Contract: Metronome in the player, the engine and the optimizer

- Player: a holder's damage on its k-th consecutive use of one move is the game's damage with count min(k-1, 10); a different move or a
  switch resets; a miss keeps the count; a live count carries into the search; no Metronome: unchanged. The knob off
  (`metronome=0`): decisions equal today's. Replay byte-identical.
- `expectimax2-v4?metronome=0` and `?metronome=1` are valid candidates; other values are `invalid_policy`.
- Engine: after the feature, the count in a battle follows the game's rule wherever a ledger entry says `corrected`; the other
  differences are listed `accepted`.
- `extra_item_candidates` ends with `metronome` for every set with an attack; existing entries keep their order.
