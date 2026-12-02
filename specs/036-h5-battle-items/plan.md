# Implementation Plan: H5, battle items (Quick Claw, Zoom Lens, Black Sludge)

**Branch**: `036-h5-battle-items` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/036-h5-battle-items/spec.md`

## Summary

Three player models in `sim/policy/expectimax2.mjs`, each behind its own knob, plus three appends in the optimizer:

- **Quick Claw**: `speedInfo` today calls the game's speed comparison (`sim/ai/cmds/battler.mjs`) with every random draw 0, so a claw
  always triggers. With the knob on, when either active Pokemon holds a Quick Claw, the comparison runs once per claw outcome (each
  holder's `speedRand` set to a triggering or a non-triggering value) and `pFirst` is the probability-weighted result (0.2 per claw);
  without a claw, the call is unchanged. Priority is compared before speed in `resolveTurn`, as in the game.
- **Zoom Lens**: `hitChance` gains a `targetMoved` argument; `execMove` passes true when the target's move already ran this turn (the
  second mover against a target that used a move); then the hit rate is x120/100 (integer, as the game). Knob off: no change.
- **Black Sludge**: in `endOfTurn`, beside Leftovers: Poison type below full HP +maxHP/16 (at least 1); other types -maxHP/8 (at least 1)
  unless Magic Guard. Knob off: no change.

Engine checks in `sim/test/battle_items.test.mjs` compare Showdown's gen4 versions with the game; a League-relevant difference is
corrected in `sim/item_patches.mjs` (035's file) with a ledger entry in `src/platsim/divergence/mechanics.py`. The optimizer appends after
Metronome: Zoom Lens (a set with an attack that can miss), Quick Claw (a set with an attack), Black Sludge (every set of a Poison-type
member). Acceptance is 035's protocol and scripts, with three player checks.

## Technical Context

**Language/Version**: Node (player, `sim/`), Python 3.12 (`uv`)

**Primary Dependencies**: `sim/policy/expectimax2.mjs` (`speedInfo`, `hitChance`, `execMove`, `resolveTurn`, `endOfTurn`, `holdEffect`,
`itemParam`), `sim/ai/cmds/battler.mjs` (`compareBattlerSpeed`, `battlerSpeed`: the claw at :131), the AI adapter's `speedRand`, the decomp
(`battle_lib.c:1278`, `:1402`, `:4939`; `battle_controller_player.c:2963`), the vendored engine (`data/mods/gen4/items.ts` `quickclaw`,
`zoomlens`, `blacksludge`), `sim/item_patches.mjs`, `src/platsim/divergence/mechanics.py`, `candidates.extra_item_candidates`, 035's scripts

**Storage**: `runs/036-evidence/` (local) with copies under `specs/036-h5-battle-items/evidence/`

**Testing**: Node (`sim/test/battle_items.test.mjs` new; replay green); pytest (`tests/unit/test_battle_items.py` new; the whole-list pins of
025 to 035 ignore the new trailing items)

**Target Platform**: this machine, 16 workers, measurements alone

**Project Type**: CLI/library

**Performance Goals**: player speed unchanged within noise (the extra speed comparisons only when a claw is held)

**Constraints**: replay byte-identical; vendored engine untouched; signature and cache keys unchanged for states without these items;
full pytest at the merge gate; above the usual size limit by the owner's decision (one feature, three items)

**Scale/Scope**: three stories, three items, 20 tasks

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | each rule cited from the decomp; copies from the ledger |
| II. Showdown is the engine | Pass | untouched; differences ledgered, League-relevant ones corrected at load |
| III. Legality | Pass | unlimited copies; `realize` unchanged |
| IV. Reproducible | Pass | deterministic rules; fresh seeds per check |
| V. Positive controls | Pass | constructed cases, each knob (off = today), engine checks, conditions and pairing controls |
| VI. Reference-first | Pass | three player checks before the optimizer change |
| VII. Competent player | Pass | a competent player knows these items; the README states the Quick Claw correction |

## Project Structure

```text
specs/036-h5-battle-items/  plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md
sim/policy/expectimax2.mjs         speedInfo (Quick Claw), hitChance + execMove (Zoom Lens), endOfTurn (Black Sludge); knobs
sim/gauntlet.mjs                   CANDIDATE_KEYS: quickClaw, zoomLens, blackSludge
sim/item_patches.mjs               only if an engine difference occurs in League play
sim/test/battle_items.test.mjs     NEW: engine checks; the model cases; the knobs
src/platsim/optimizer/candidates.py   the three appends after Metronome
src/platsim/divergence/mechanics.py   ledger entries for differences found
tests/unit/test_battle_items.py    NEW: offer rules, lists otherwise unchanged
```

## Phase 0: Research — [research.md](research.md) R1 to R6. Phase 1: [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md).

## Post-design Constitution Check

Unchanged: all pass.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Above the feature-size guideline (three items, three player models and checks) | the owner's decision (2026-12-01): one feature for the batch | three features were offered and declined |
