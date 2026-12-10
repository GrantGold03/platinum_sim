# Research: 047, the leaf horizon

## R1. Roll the existing end-of-turn rule forward, rather than add per-effect terms

**Decision**: the leaf with horizon H scores `endOfTurn` applied H times to a copy of the position.

**Rationale**:
- `endOfTurn` (`expectimax2.mjs:1233`) is the model's decomp-checked turn end. It covers:
  - Wish (041 L4/L6);
  - the weather step and countdown (040 W4), sand and hail (`battle_controller_player.c:1113-1211`);
  - the weather abilities (040 W17);
  - Ingrain and Aqua Ring (041), Leftovers and Black Sludge;
  - Leech Seed (041, with Big Root, Liquid Ooze and Magic Guard);
  - poison, burn and Toxic (`tox` counter, `max(1, floor(maxHP * tox / 16))`);
  - Yawn;
  - the screen countdowns.
- Rolling it forward gives each effect its game value in HP, the leaf's own unit, with no new numbers: method A as decided.

**Alternative**: per-effect closed-form terms. Rejected: they duplicate `endOfTurn` and drift from it as features land.

## R2. What the roll-forward holds fixed

- **No moves, switches, AI actions or item uses.** The actives stay in. That is the assumption the horizon trades against: H tuned
  small if the AI's switches make residuals over-counted.
- **`endOfTurn` draws no random numbers** (checked: no rng in its body; sleep and freeze counters change at move time in
  `doMove`). So the roll-forward is deterministic.
- **Residual knockouts.** A residual KO sets HP 0, and later steps skip a fainted active (the existing checks). No replacement is
  brought in.
- **Early stop.** If `terminal` becomes true, the loop stops; the leaf then applies its win/loss value.
- **The Full Restore rule** in the leaf applies to the rolled HP, as it would at that point in a real battle.
- **Bench Pokemon** are untouched by `endOfTurn`, as in the game.

## R3. The knob

- **Name**: `horizon`, an integer 0 to 8. Candidate key `horizon=N`, parsed as `^\d$` with 0 ≤ N ≤ 8.
- **Default**: absent in V1/V2/V4 (`X.opts.horizon ?? 0`).
- **Guard**: `if (h > 0 && !terminal(S))`. With H = 0 the code path is the old one.

## R4. Tests (`sim/test/leaf_horizon.test.mjs`)

**Fixtures**: `ai_fixtures.mjs` (`B`, `leagueBattle`), `makeContext`, `_internal.{leafValue, endOfTurn, cloneState}`.

**Cases**:
1. **H = 0 equals today's leaf**, on several positions.
2. **For each effect, H > 0 equals the leaf of the state after H explicit `endOfTurn` calls** (with the base opts, weather,
   drainHeal and hazards on):
   - a foe badly poisoned at counter 2;
   - a poisoned and a burned player;
   - a seeded foe;
   - a rooted and a ringed player;
   - Leftovers;
   - a pending Wish;
   - sandstorm on a non-Rock foe.
3. **Direction checks** (the positive control that the effect is seen):
   - the badly poisoned foe's leaf is better for the player with H = 4 than with H = 0;
   - a pending Wish on the player's side is better with H = 2 than with H = 0.
4. **A residual KO** inside H turns removes the alive weight.
5. **Screens count down**: a 2-turn Reflect is gone after H = 2, and the screen term with it.
6. **The Full Restore rule on rolled HP**: a foe Toxic-ed below a quarter within H, with a Full Restore available, is scored as
   restored, as the leaf's rule does.
7. **H is absent in V1_OPTS, V2_OPTS and V4_OPTS.**
8. **The input state is not modified** (its signature is the same before and after).
9. **Determinism**: two calls give the same value.

## R5. Measurement

`specs/047-leaf-horizon/scripts/acceptance.py` (like 046's), with caches in `runs/047-evidence/sides/`. Modes:
- **`identity`**: v4, 200 runs on b2 and stall, against `runs/v5-r0/sides`.
- **`grid`**: the base `expectimax2-v4?kPly2=2&hitClear=1`, and the base plus `&horizon=H` for H in 1, 2, 4, 8, on stall, heal and
  rain, 2,000 runs each.
- **`choose`**: applies FR-006 and prints the choice.
- **`panel --h N`**: the reference, the base, and the base with `horizon=N` on the eight teams.
- **`report`**:
  - the grid table and the panel table (against the base and against the reference);
  - the stall gap;
  - rain;
  - B2 voluntary switches;
  - failed moves;
  - speed;
  - the v5 verdict.

## R6. Docs

- **README**:
  - in the player paragraph, the horizon and what it sees;
  - remove "payoffs past two turns" from "does not model" where H covers it; keep Taunt, Substitute setups and other move-driven
    plans;
  - the v5 retune lines;
  - Known limitations if needed.
- **ARCHITECTURE**: the player row.
- **FUTURE-FEATURES**: R2 done, next v5 or R3.
- **Retune doc §7**: the R2 result.
