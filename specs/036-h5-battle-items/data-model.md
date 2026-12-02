# Data Model: H5, battle items

## Player model (no new state fields)

- **Turn order**: `pFirst` for the active pair; with a Quick Claw on either side (knob on), the 0.2 / 0.8-weighted mix of the game's
  comparison over the claw outcomes; otherwise unchanged.
- **Hit chance**: `hitChance(..., targetMoved)`; Zoom Lens x120/100 (integer) when `targetMoved` and the knob is on.
- **End of turn**: Black Sludge heal (+maxHP/16, Poison, below full HP) or damage (-maxHP/8, others, not Magic Guard), knob on.
- Knobs: `quickClaw`, `zoomLens`, `blackSludge` (each `0|1`, default on after its check).

## Optimizer

- **Item list** for a moveset: today's list (ending with Metronome where offered), then `zoom_lens` (an attack that can miss),
  `quick_claw` (an attack), `black_sludge` (a Poison-type member), each only with a copy.

## Player checks

- Three teams (R6): B2 with Quick Claw on its most-outsped member; B2 with Zoom Lens on its member with the most missable moves used
  while moving second; B4 with Black Sludge on Roserade.
