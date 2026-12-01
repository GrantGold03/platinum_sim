# Research: H4, Metronome

## R1 The game's count

- **Decision**: model the game's rule: after a move is used (`BattleSystem_UpdateMetronomeCount`, `battle_lib.c:6160`, called at
  `battle_controller_player.c:3221` once the move is used), a holder's count rises by 1 (at most 10) if the move equals the remembered
  one, else becomes 0 and the move is remembered; Thrash, Uproar, a multi-turn move's last turn and move-locked turns skip the update.
  `BattleSystem_VerifyMetronomeCount` (`:6181`, called at `:3957` after the move) takes back the rise when the move had no effect
  (`MOVE_STATUS_NO_EFFECTS`: a miss, an immunity), only when the move was the remembered one and the count was above 0. A switch clears
  the remembered move (`:2134`, `:2212`). Damage x (10 + count) / 10 (`battle_script.c:1350`, after the crit multiplier), ported in
  `sim/damage.mjs:536`.
- **Player mapping**: `execMove` runs for every used move (sleep, freeze, flinch and full paralysis return before it); a miss in the
  player's model is a separate branch, where the count is restored.

## R2 The engine's count (checked in the tests)

- **Decision**: check Showdown's Gen 4 `metronome` (`data/mods/gen4/items.ts:320`): `numConsecutive++` when the move equals `lastMove`
  and `pokemon.moveLastTurnResult` is true, else 0; no cap; damage `* (1 + n/10)` in `onModifyDamagePhase2`. Expected differences:
  (a) after a miss the game keeps the count (rise taken back), the engine resets it to 0 on the next use (`moveLastTurnResult` false);
  (b) no cap at 10; (c) the rounding step and position of the multiplier; (d) the engine counts from the second use of a move only if the
  first succeeded. Each is tested on constructed battles; (a) and (c) can occur in League play (a missed Stone Edge; every boosted hit);
  (b) needs 11 repeats of one move in one battle (rare, accepted).

## R3 Correcting the engine (owner's decision)

- **Decision**: a difference that can occur in League play is corrected by a load-time code patch of the `metronome` item condition,
  registered in `prepareDex` next to `applyAiDexPatches` (the vendored engine stays untouched), with a ledger entry
  `resolution: "corrected"` and no data `patch` (counted in `skipped_mechanics`, as other mechanics corrections are); the test shows the
  engine then follows the game's rule and that a non-holder's battle log is unchanged. A difference that cannot occur in League play
  is recorded `accepted` with its impact.
- **Alternatives considered**: a data patch (cannot replace functions); editing the vendored engine (forbidden: the engine diff must
  stay empty).

## R4 The player's count model

- **Decision**: fields `metMove` (null) and `metCount` (0) per Pokemon; root from `p.volatiles.metronome` (`lastMove`, `numConsecutive`,
  capped at 10) when the Pokemon holds a Metronome (cleared when the option is off,
  so its signatures stay today's); in `execMove`, for a holder with the model on: before the hit branches, `prev =
  metCount`; `metCount = (act.id === metMove) ? min(10, metCount + 1) : 0; metMove = act.id`; on a branch where the move missed or had no
  effect and `act.id` was the remembered move, `metCount = prev`; `doSwitch` clears both; the damage input `fix` sets `bt.metronomeTurns =
  m.metCount` for a holder when the model is on (else today's behaviour: the live count for a non-fresh active Pokemon, 0 when fresh).
  `damageTable`'s cache key gains the attacker's `metCount` when it is above 0; `signature` gains `,m${metMove}:${metCount}` only when
  `metMove` is set on a holder (034's lesson: signatures seed the AI samples).
- **Rationale**: FR-001 to FR-003; the knob keeps today's player exactly.

## R5 The knob

- **Decision**: `metronome=0|1` in `CANDIDATE_KEYS`; `X.opts.metronome === false` = today's behaviour (no state updates, the live count
  passed as now, nothing in the signature); default on.

## R6 The offer rule

- **Decision**: in `extra_item_candidates`, after the Choice items: `_item_for_effect("HOLD_EFFECT_BOOST_REPEATED", led)` for every set
  with an attack (or an offered variable-power move).

## R7 The player check

- **Decision**: the Metronome holder is the B2 member that repeats one move most often in battle: counted on `main`'s code from 200
  full-log gauntlets under Shift (consecutive `|move|p1a: <member>|<move>` lines with the same move, per member), ties to the earlier
  slot; that member's item replaced by Metronome (`runs/035-evidence/teams/b2-metronome.json`). 2,000 pairs under Shift on fresh seeds
  `035-fresh1`, `expectimax2-v4` vs `expectimax2-v4?metronome=0`, pairing and conditions controls; a second fresh set if the first leans
  against at p < 0.2; a supported loss (alpha 0.05, decision set or pooled) stops at a report to the owner. If an engine patch is
  added, the check runs after it (the battles then follow the game).
