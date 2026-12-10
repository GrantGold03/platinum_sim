# Research: 046, the move-hit record cleared after every action

## R1. What the game does

**Decision**: the record of battler `b` is cleared at the end of every action `b` takes. The model clears it once per action, after
the action, whatever path the action took.

**Evidence**:
- **The clear.** `BattleControllerPlayer_MoveEnd` (`pokeplatinum/src/battle/battle_controller_player.c:3962`) calls `ClearFlags`
  (`:3986`), which sets `moveHit[attacker] = MOVE_NONE` (`:4389`). It is skipped only when MoveEnd hands off to a script
  (ability-cured status, exp payout, battle over, switch-in effects, semi-invulnerable toggles); MoveEnd then runs again and clears.
- **Every action reaches MoveEnd.** Moves, failed moves and the before-move failure paths all route to `BATTLE_CONTROL_MOVE_END`
  (`commandNext` at `:1973` to `:2087`; `:3959`, `:4008`). So do items (`:1973`), and switches and the command loop (`:332`).
- **The tracker agrees.** The live tracker clears on `|move|` by the subject and on `|cant|` (`sim/ai/opponent.mjs:148`, `:152`),
  and on the AI's Full Restore (`:173`).

**Alternatives**: clearing only on the lost turns (sleep, freeze, full paralysis, flinch) was rejected by the owner (clarify Q1).

## R2. Where the model clears today, and where to put the clear

**Today**:
- `applyHit` (`expectimax2.mjs:1108`, the mover, on a landed hit);
- `doSwitch` (`:915`);
- `flinchStop` (`:780`);
- the AI's Full Restore in `resolveTurn` (`:1342`).

**Missing**: sleep (`:995`), freeze (`:999`, the 80% branch), full paralysis (`:1008`), recharge (`:988`), the charge turn
(`:1040`), status moves (`statusMove`), Fake Out failing, no target, Protect, misses, and every other move failure.

**Decision**: one clear, in `resolveTurn`'s mover loop (`:1363`). For each branch `b` entering `doMove` for `side`, note whether
`activeOf(b.S, side)` is alive. If it is and `hitClear` is on, set `moveHit[side] = 0` on every branch `doMove` returns.

**Rationale**:
- One place covers every path, including any added later.
- It runs after the action, as MoveEnd does, so the record a landed hit sets on the target (index `1 - side`) is untouched.
- A mover that is not alive takes no action (`doMove`'s first line), as in the game.
- A U-turn style switch inside the move clears the slot, as `ClearFlags` clears `moveHit[attacker]`, a battler slot.

**Aliasing check**: `doMove` and `execMove` split with `cloneState` (thaw `:1001`, paralysis `:1007`, outcome buckets). A returned
list may contain the input `br`. Clearing the same object twice is idempotent.

**Alternative**: adding the clear to each early return in `doMove`, `execMove` and `statusMove` (about 15 sites). Rejected: easy to
miss one.

## R3. The knob

**Decision**: `hitClear`.
- Absent (falsy) in `V1_OPTS`, `V2_OPTS` and `V4_OPTS`.
- Candidate key `hitClear` with values `0` and `1`, parsed like the other boolean keys.
- The guard reads `X.opts.hitClear === true`.

**Rationale**: off = today's code path exactly (FR-003). v5 later sets it in its own opts (FR-005).

## R4. Tests

**Decision**: `sim/test/hit_clear.test.mjs`, built on `ai_fixtures.mjs` (`B`, `leagueBattle`, `sendIn`) and `_internal.resolveTurn`.
Each case seeds `S.moveHit[1]` with a move before the turn (the positive control: knob off keeps it), then checks every result
branch. The cases:
1. the foe sleeps (slp counter above 1);
2. the foe is frozen (the 80% stays frozen; the 20% thaws and moves);
3. full paralysis (25%);
4. the foe uses a status move;
5. the foe is protected against;
6. the foe recharges;
7. the foe misses;
8. the foe lands a hit: the player's record set, the foe's cleared, with the knob on or off;
9. the foe is not alive: no clear;
10. the foe's charge turn (a two-turn move's first turn);
11. the foe's move fails (Fake Out after its first turn out);
12. the foe's move has no target (the player's active fainted earlier in the turn);
13. **nothing else changes**: one turn resolved with the knob on and off gives the same branches, the same probabilities and the
    same state, apart from `moveHit` (FR-002, the double-clear edge case).

The flinch case stays in `flinch.test.mjs`.

## R5. Measurement

**Decision**: `specs/046-move-hit-clear/scripts/acceptance.py` imports `research/v5-retune/r0_baseline.py`, points `SIDES` at
`runs/046-evidence/sides/`, and runs:
- **(a)** on all eight panel teams, 2,000 gauntlets each: the reference `expectimax2-v4?kPly2=2` and the candidate
  `expectimax2-v4?kPly2=2&hitClear=1`;
- **(b)** v4 on b2 and stall, 200 gauntlets each, compared with the first 200 entries of `main`'s R0 sides
  (`runs/v5-r0/sides/`, same seeds `v5-r0|<team>`), on `cleared` and `first_seeds` and also on turns and move counts (SC-002).

It writes a report with the clear rates, the discordant pairs, p, the stall gap (stall against check) for each arm, speed, and
the failed-move counts.

**Rationale**: the panel and seeds are R0's. A changed `sim/` changes the code hash, so the reference is replayed (spec
assumptions).

## R6. Docs

- README: the player section names `hitClear` (measured, off in v4, part of v5) and gives the result. Known limitations records any
  supported loss (FR-009).
- ARCHITECTURE: a 046 row.
- FUTURE-FEATURES: R1 done.
- RUN-STATE: kept up to date as the work lands.
