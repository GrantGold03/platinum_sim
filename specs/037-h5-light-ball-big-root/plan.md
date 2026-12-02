# Implementation Plan: H5, the last battle items (Light Ball, Big Root)

**Branch**: `037-h5-light-ball-big-root` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/037-h5-light-ball-big-root/spec.md`

## Summary

- **Light Ball**: no player change. The shared damage code already doubles a Pikachu holder's power (`sim/damage.mjs:376`, the game's
  `battle_lib.c:6748`). A Node test pins it against the game's numbers, and the engine check compares Showdown's gen4 `lightball`
  (`onBasePower` x2 for Pikachu) with the game.
- **Big Root**: in `sim/policy/expectimax2.mjs` at the drain heal (`:920`), the heal `max(1, floor(dmg/2))` becomes
  `floor(heal × 130 / 100)` when the attacker holds a `HOLD_EFFECT_LEECH_BOOST` item and `X.opts.bigRoot !== false`. The item is static,
  so no signature or cache-key change is needed. The knob is `CANDIDATE_KEYS.bigRoot` in `sim/gauntlet.mjs`.
- **Engine checks** go in `sim/test/light_ball_big_root.test.mjs`. A difference that can occur in League play is corrected in
  `sim/item_patches.mjs`, with its ledger entry in `src/platsim/divergence/mechanics.py`. Research expects none (R1, R2).
- **The optimizer** appends after Black Sludge:
  - `light_ball` for every set of `SPECIES_PIKACHU`;
  - `big_root` for a set containing Absorb, Mega Drain, Giga Drain, Leech Life, Drain Punch, Dream Eater, Leech Seed, Ingrain or Aqua
    Ring (clarified).

  The single Big Root copy is enforced by the existing resource rule.
- **Acceptance**: 036's protocol and scripts, with one player check (Big Root on B4's Roserade with a Giga Drain set).

## Technical Context

**Language/Version**: Node (player, `sim/`), Python 3.12 (`uv`)

**Primary Dependencies**:
- the player: `sim/policy/expectimax2.mjs` (`execMove`'s after-hit block, `holdEffect`) and `sim/damage.mjs` (`calcDamage`, Light Ball at
  :376);
- the decomp: `battle_lib.c:6748`, `subscript_drain_half_damage_dealt.s`, `subscript_dream_eater.s`, `subscript_leech_seed_effect.s`,
  `subscript_ingrain_heal.s`, `subscript_aqua_ring_heal.s`, and `res/items/data/big_root.json` (param 30);
- the vendored engine: `data/mods/gen4/items.ts` `lightball` and `bigroot`, `sim/battle.ts:2168` (the gen ≤ 4 drain);
- `sim/item_patches.mjs`, `src/platsim/divergence/mechanics.py`, `candidates.extra_item_candidates`, and 036's scripts.

**Storage**: `runs/037-evidence/` (local), with copies under `specs/037-h5-light-ball-big-root/evidence/`

**Testing**:
- Node: `sim/test/light_ball_big_root.test.mjs` (new); the replay test stays green.
- pytest: `tests/unit/test_light_ball_big_root.py` (new). The whole-list pins of 025 to 036 ignore the new trailing items.

**Target Platform**: this machine, 16 workers, measurements alone

**Project Type**: CLI/library

**Performance Goals**: player speed unchanged; one held-item lookup per draining hit

**Constraints**: replay byte-identical; vendored engine untouched; signature and cache keys unchanged; full pytest at the merge gate

**Scale/Scope**: three stories, two items, one player model, about 19 tasks

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | both rules cited from the decomp; copies from the ledger (Light Ball unlimited, Big Root 1) |
| II. Showdown is the engine | Pass | untouched; differences ledgered, League-relevant ones corrected at load |
| III. Legality | Pass | Big Root's single copy goes through the existing resource rule; `realize` unchanged |
| IV. Reproducible | Pass | deterministic rules; fresh seeds for the check |
| V. Positive controls | Pass | constructed cases; knob off = today; engine checks; conditions and pairing controls |
| VI. Reference-first | Pass | the Big Root check runs before the optimizer change; Light Ball has no new model (clarified) |
| VII. Competent player | Pass | a competent player knows both items; the README states that Big Root is valued only on draining attacks until the status-move work |

## Project Structure

```text
specs/037-h5-light-ball-big-root/  plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md
sim/policy/expectimax2.mjs           Big Root at the drain heal; header comment; knob
sim/gauntlet.mjs                     CANDIDATE_KEYS.bigRoot
sim/item_patches.mjs                 only if an engine difference occurs in League play
sim/test/light_ball_big_root.test.mjs   NEW: engine checks; Light Ball pin; Big Root cases; the knob
src/platsim/optimizer/candidates.py  the two appends after Black Sludge
src/platsim/divergence/mechanics.py  ledger entries for differences found
tests/unit/test_light_ball_big_root.py  NEW: offer rules; lists otherwise unchanged
```

## Phase 0: Research — [research.md](research.md) R1 to R5. Phase 1: [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md).

## Post-design Constitution Check

Unchanged: all pass.

## Complexity Tracking

None: within the size guideline (three stories, two items, one player model).
