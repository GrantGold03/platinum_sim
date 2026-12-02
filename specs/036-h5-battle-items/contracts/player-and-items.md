# Contract: Quick Claw, Zoom Lens, Black Sludge in the player and the optimizer

- Player: a slower claw holder moves first with probability 0.2; no claw: today's order; Zoom Lens x1.2 only when moving after a target
  that used a move; Black Sludge +1/16 (Poison, below full), 0 (Poison, full), -1/8 (others, not Magic Guard). Each knob off: today's
  decisions. Replay byte-identical.
- `expectimax2-v4?quickClaw=0`, `?zoomLens=0`, `?blackSludge=0` (and `=1`) are valid candidates; other values are `invalid_policy`.
- `extra_item_candidates` ends, after Metronome, with `zoom_lens` (a set with a missable attack), `quick_claw` (a set with an attack),
  `black_sludge` (a Poison-type member); existing entries keep their order.
