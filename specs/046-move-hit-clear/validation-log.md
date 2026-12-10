# Validation log: 046, the move-hit record cleared after every action (v5 retune R1)

## Setup (T001, 2026-12-10 9:55 AM EST)

- Branch `046-move-hit-clear` from `main` a7c6df1. `main`'s sim_code_hash, as R0 recorded it: sha256:7466511727d37822b11726f3857e5d0bffb52d3d80f2af7b62356ea1b2a372a9
  (`runs/v5-r0/sides/*.json`).
- **The decomp, read 2026-12-10** (`pokeplatinum/src/battle/battle_controller_player.c`):
  - `BattleControllerPlayer_MoveEnd` (:3962) calls `BattleControllerPlayer_ClearFlags` (:3986). `ClearFlags` (:4379) sets
    `battleCtx->moveHit[battleCtx->attacker] = MOVE_NONE` (:4389).
  - Every action routes to `BATTLE_CONTROL_MOVE_END`: `commandNext` at :1973, :1999, :2016, :2028, :2043, :2064 and :2087; the
    command at :3959 and :4008.
  - The live tracker clears on `|move|` by the subject and on `|cant|` (`sim/ai/opponent.mjs:148`, `:152`).
- **The model, before the change** (`sim/policy/expectimax2.mjs`): it clears in `applyHit` (:1108), `doSwitch` (:915),
  `flinchStop` (:780), and for the AI's Full Restore (:1342). No other path clears.

## The change and the tests (T003 to T006, 2026-12-10)

- T004 red, before the change: 11 of 15 new tests failed, each on its knob-on assertion; the knob-off controls held.
- Three test-design fixes before green:
  - The knob-off control is read only where the foe's move did not land. A landed hit already clears the mover today, and
    "the player at full HP" is not a safe test because Rest heals a hit back to full; "no hit recorded on the player" is.
  - The no-target case excludes branches where Brave Bird knocked the foe out. Those are the not-alive case, and correctly keep
    the hit's record.
  - The "nothing else changes" test compares probability mass per end state with the record zeroed, because branches that
    differ only in the record merge when the knob is on.
- T005: one guarded clear in `resolveTurn`'s mover loop, plus the `hitClear` candidate key in `sim/gauntlet.mjs`.
  `hit_clear.test.mjs` and `flinch.test.mjs`: 27 pass, 0 fail.
- T006: Node suite inside `sim/`, 9:58 to 10:00 AM EST: **550 tests, 550 pass, 0 fail, exit 0** (535 + 15 new). The replay and
  determinism tests pass, so the digests are unchanged.
