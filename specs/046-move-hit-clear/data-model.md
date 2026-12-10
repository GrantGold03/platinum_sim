# Data Model: 046

## Move-hit record (existing, `S.moveHit[2]`, `S.moveHitBattler[2]`)

- **Index**: 0 for the player's active slot, 1 for the foe's.
- **Value**: a move id (`rec.id`), or 0 for none. `moveHitBattler` is the side that hit.
- **Set**: by a landed hit on the target (`applyHit`).
- **Cleared** (with `hitClear` on): at the end of every action of that index's battler (research R1); at a switch-in; at the AI's
  Full Restore.
- **Read by**: the trainer-AI port's switch logic (`sim/ai/switch.mjs`) at the second ply. It is also part of the state hash used for
  merging branches (`expectimax2.mjs:386`).

## Knob `hitClear` (new)

- **Type**: boolean. Absent or false in v1, v2 and v4; candidate key values `0` and `1`; true in v5 later (not this feature).

## Panel result row (measurement)

- **Fields**: team, arm (reference or candidate), n, clear rate, Wilson CI, only-A / only-B, p, verdict, gauntlets/s, failed-move
  counts, turns per gauntlet.
