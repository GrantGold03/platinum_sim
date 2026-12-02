# Research: H5, battle items

## R1 Quick Claw

- **Game**: in `BattleSystem_CompareBattlerSpeed` (`battle_lib.c:1278`), a holder triggers when `speedRand % (100 / 20) == 0` (a 20%
  draw); a triggering claw moves first regardless of speed; both triggering: speed decides (`:1402`); priority is compared before this
  (`resolveTurn` does the same).
- **Player today** (checked at implementation): `speedInfo` calls the port with the view's `speedRand`, which is `X.speedRand`, the
  trainer-AI state's per-turn draws (`sim/ai/opponent.mjs:292`, `expectimax2.mjs:463`); the real battle does not use them for the claw
  (Showdown rolls its own), so the player treats a claw as certain or impossible by an unrelated draw: the latent error.
- **Decision**: with the knob on and a claw on either active Pokemon, evaluate the comparison for each claw outcome (holder's `speedRand`
  forced to a triggering value, 0, or a non-triggering one, 1) and weight by 0.2 / 0.8 per holder; `pFirst` = the weighted share where
  the player moves first (speed ties keep today's 0.5). No claw: the call is unchanged (byte-identical). Knob off: today's call.
- **Engine**: Showdown's gen4 `quickclaw` rolls 1 in 5 in `onBeforeTurn` and moves the holder's action up within its priority bracket.
  Check: a slower holder moves first in about 20% of seeded turns; both-claw cases (none in the League) recorded.

## R2 Zoom Lens

- **Game**: `battle_controller_player.c:2963`: `hitRate = hitRate * 120 / 100` when `Battler_MovedThisTurn(defender)`, after the
  accuracy-stage and Wide Lens steps.
- **Decision**: `hitChance(X, S, u, t, rec, targetMoved)`; in `execMove`, `targetMoved` = the foe's action this turn was a move and it ran
  before this one (second mover). The step is applied at the game's position (after Wide Lens). Knob off: argument ignored.
- **Engine**: Showdown's gen4 `zoomlens`: x1.2 in `onSourceModifyAccuracy` when `!this.queue.willMove(target)`. Check on seeded
  battles: a slower holder's Stone Edge (80) hits about 96% vs about 80% moving first; a target that switched in (did not move) is the
  edge case to record.

## R3 Black Sludge

- **Game**: `battle_lib.c:4939`: Poison type below full HP: heal maxHP/16; other types: lose maxHP/8 unless Magic Guard; at the end of the
  turn with the other held-item effects.
- **Decision**: in `endOfTurn`, next to Leftovers; amounts floored, at least 1. Knob off: no change.
- **Engine**: Showdown's `blacksludge` residual (1/16 heal for Poison, 1/8 damage otherwise). Check amounts and the full-HP case.

## R4 Corrections

- **Decision**: 035's rule: a difference that can occur in League play is corrected in `sim/item_patches.mjs` (ledger entry corrected in
  `mechanics.py`, ledger regenerated with `platsim divergences`); otherwise accepted with its impact.

## R5 The offer rules

- **Decision**: after Metronome in `extra_item_candidates`: Zoom Lens when an attack in the set can miss (`0 < accuracy < 100`, 025's
  test); Quick Claw when the set has an attack; Black Sludge when the member has the Poison type (whatever the set). Each via
  `_item_for_effect` (copies unlimited).

## R6 The player checks

- **Decision**: one 2,000-pair check per item under Shift on its own fresh seeds (`036-qc1`, `036-zl1`, `036-bs1`), the item's knob off
  as the reference arm, pairing and conditions (`ref`) controls, a second set if it leans against at p < 0.2:
  - Quick Claw on the B2 member that most often moves after its foe (counted on `main`'s code from 200 full-log gauntlets: per member,
    turns where both sides used a move and the foe's came first);
  - Zoom Lens on the B2 member with the most uses of moves that can miss while moving second (same logs);
  - Black Sludge on Roserade in the B4 benchmark team (`runs/bench-010/B4/result.json`, the only standing team with a Poison type),
    replacing its item.
  The holders are recorded with their counts; if a chosen member already holds an item the optimizer picked, it is replaced.
