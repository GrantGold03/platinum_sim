# Research: H4, Choice items

## R1 When the game starts and ends the lock

- **Decision**: lock when the move is announced; not on a turn the user cannot act; not with Struggle; cleared on switching out.
- **Rationale**: `BattleControllerPlayer_UpdateMoveBuffers` (`battle_controller_player.c:3917`) sets `choiceLockedMove = moveTemp`
  for a Choice holder only when `SYSCTL_FIRST_OF_MULTI_TURN` or `SYSCTL_ATTACK_MESSAGE_SHOWN` is set, i.e. after "X used Y!": a move
  that then misses or fails locks; sleep, freeze, full paralysis and flinch stop the turn before the message, so they do not.
  Struggle never locks (U-turn and Baton Pass have special cases; neither is in the League's or our standing sets' scope beyond
  U-turn on Aaron's Yanmega, which holds no Choice item). The invalid-move check (`battle_lib.c:2307`) then marks every other slot
  invalid while the locked move is still known; the lock lives in `moveEffectsData`, which a switch-in resets; `:4495` clears a
  defender's lock only for a non-Choice holder (item lost).
- **Player mapping**: `doMove` returns before `execMove` on sleep, freeze, flinch and full paralysis; `execMove` runs for every
  announced move, so setting the lock there matches the game.

## R2 The engine's lock (checked in the tests)

- **Decision**: check in `sim/test/choice_items.test.mjs` that Showdown's `choicelock` starts on the first move used (including a
  miss, a failed move and a status move), not on a full-paralysis turn, ends on switching out, and that a holder whose locked move
  has no PP uses Struggle. Each difference is ledgered with its League impact.

## R3 The boosts

- **Decision**: check Specs (Special Attack) and Band (Attack): the game multiplies the stat by 150/100 with integer truncation
  (`battle_lib.c:6724-6729`, ported in `sim/damage.mjs:365`); Showdown applies `chainModify(1.5)` in `onModifySpA` / `onModifyAtk`,
  whose rounding may differ by 1 on some stats. Compare damage ranges on fixed seeds; a difference is ledgered. Scarf: the game's
  turn-order speed x15/10 (`battle_lib.c:1248`, ported in `sim/ai/cmds/battler.mjs:116`); check turn order and the player's
  `speedInfo` on a speed pair that the boost flips.

## R4 The player's lock model

- **Decision**: `choiceSlot` per Pokemon in the model state (copied by `cloneState`, part of `signature`); set in `execMove` when
  `X.opts.choiceLock !== false`, the user holds a Choice item and the move is not Struggle (`act.slot >= 0`); cleared in `doSwitch`
  (the Pokemon leaving). `playerMoveActs`: a locked holder offers only that slot when it has PP, else a Struggle action
  (`moveInfo(gd, 'struggle')`, slot -1). The root reads `p.volatiles.choicelock?.move` into the slot index. The root's own action list
  comes from the battle's request (already locked), so only the second ply changes.
- **Foe side**: the trainer AI port already applies its own lock (`sim/ai/choose.mjs:145`); no League Pokemon holds a Choice item, so
  the foe side is not exercised; `choiceSlot` is set for both sides for consistency.
- **Alternatives considered**: restricting via the shadow battle's request (heavier; the model state is the search's source of truth).

## R4b The locked holder's second-ply switches (owner's decision 2026-12-01, after the player check)

- **Decision**: in `valuePly2`, a locked player Pokemon (`choiceSlot >= 0`) also evaluates a switch to each healthy bench member,
  against the same predicted opponent actions; the value is the best of the locked move and the switches. Unlocked Pokemon and
  non-holders keep moves only, so play without a Choice item, and the replay, are unchanged.
- **Rationale**: the first player check lost pooled (17 / 32, p 0.044). The hypothesis: with moves only on the second ply, a locked
  holder looks stuck (one move, no way out), while a competent player would switch; the model then undervalues using a Choice
  holder at all. The fix gives the locked holder the option a human has. Cost: up to five more actions per locked second ply.
- **Alternatives considered**: second-ply switches for every Pokemon (a much larger change to the search and the replay; out of
  scope); shipping the lock model off (the owner's fallback only after a report).

## R5 The knob

- **Decision**: `choiceLock=0|1` in `CANDIDATE_KEYS`; `X.opts.choiceLock === false` disables setting the lock; default on; the V4_OPTS
  pin and the replay fixture unchanged (no replay team holds a Choice item).

## R6 The offer rule

- **Decision**: in `extra_item_candidates`, after Lum: Specs when the set's strongest attack (014's measure: the attack with the
  largest `sum(move_value(const, m, level))`) is special; then Band when it is physical; then Scarf for any set with an attack. Each via
  `_item_for_effect` (copy > 0 under the ledger's options), so with the default options only Specs can appear. The function gains a
  `level` argument (default 100) passed by its callers so the measure matches 014's exactly.
- **Rationale**: FR-009, FR-015 (owner's decisions 2026-12-01).

## R7 The Specs extra set

- **Decision**: in `member_candidates`, after 031's block, when Specs has a copy and the member's strongest legal attack is special:
  the four best special attacks of the member's legal list by score (`sum(move_value)`; ties by key); dropped with a reason in
  `dropped_extras["choice_item"]` when fewer than four exist, when the set is already offered, or when `dead_moves(c, vals)` is not
  empty (027's rule; Specs scales every special attack alike, so today's values rank them); else `item_sets.append((c, "choice_specs",
  "choice_item"))`. `run.EXTRA_KINDS` gains `choice_item` (031's guard test enforces it).
- **Alternatives considered**: re-valuing under Specs (025's pattern): Specs multiplies every special attack by the same factor, so
  the ranking among special attacks is unchanged; not needed.

## R7a The coverage rule for the Specs set (owner's decision 2026-12-01, at T012)

- **Decision**: the special attacks of the legal list (with 024's offered variable-power moves) go through `pool_by_marginal`,
  `rank_sets(pool, vals, scores, 4)` and `choose_sets(ranked, 1, special, vals, scores, exclude=offered sets)` (the 026/027 rule:
  dead moves repaired by a live special replacement where one exists; a set kept with a dead move only with a filler reason).
- **Rationale**: the first build (top four by score) always paired same-type moves (Fire Blast + Flamethrower) and lost every set to
  the dead-move rule on B2 and B5.

## R7b The dead-move filter on an all-special set

- **Decision**: keep 027's rule as is; a special attack that is never the set's best against any League Pokemon makes the extra set
  drop with a reason (as 031's Bullet Seed case did), which is the owner's rule for every extra set.

## R8 The player check and the acceptance

- **Decision**: team `runs/034-evidence/teams/b2-specs.json`: the B2 winner (identical on `main` since 031) with Rotom's Wise
  Glasses replaced by Choice Specs; 2,000 pairs under Shift on fresh seeds `034-fresh1`, `expectimax2-v4` vs
  `expectimax2-v4?choiceLock=0`; pairing control (`--self`); conditions control on `ref` (no Choice item: both arms identical). A
  supported loss blocks; a second fresh set if the first leans against the model (033's practice). Acceptance: 033's scripts copied,
  `NEW_ITEMS = {choice_specs, choice_band, choice_scarf}`, attribution allowing a trailing `choice_specs` and new extras of kind
  `choice_item` only. A report-only screen run with the post-game items option on is not required (no default run uses it); the
  unit tests cover FR-015.
