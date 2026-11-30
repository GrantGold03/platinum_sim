# Contract: Lum Berry in the player and the optimizer

- Player: a modelled status landing on a Lum holder (status move, Rest, Yawn's sleep): no status, no berry, sleep and toxic counters
  zero; Rest keeps the restored HP. A status that does not land: berry kept. A second status after consumption: sticks. The knob off
  (`lum=0`): decisions equal today's. Replay byte-identical.
- `expectimax2-v4?lum=0` and `?lum=1` are valid candidates; other values are `invalid_policy`.
- `extra_item_candidates` ends with `lum_berry` for every moveset of a member that a modelled League status move can affect; existing
  entries keep their order; no single-status berry (Cheri, Chesto, Pecha, Rawst, Aspear, Persim) appears.
