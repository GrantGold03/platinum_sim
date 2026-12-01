# Implementation Plan: H4, Choice items

**Branch**: `034-h4-choice-items` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/034-h4-choice-items/spec.md`

## Summary

The player (`sim/policy/expectimax2.mjs`) gains a per-Pokemon `choiceSlot` (the slot it is locked to, or -1). `execMove` sets it
when the user holds a Choice item (hold effect `HOLD_EFFECT_CHOICE_ATK|SPATK|SPEED`), the model is on, and the move is not Struggle;
that is exactly the game's rule, which locks once the move is announced (research R1), so a miss or a failure locks and a sleep,
full-paralysis or flinch turn does not (those return before `execMove`). `doSwitch` clears it. `playerMoveActs` (the second-ply
action list) offers only the locked slot, or Struggle when it has no PP, and `valuePly2` also lets a locked holder switch to each
healthy bench member (research R4b, after the first player check). The root state reads Showdown's live `choicelock` volatile.
`signature` includes the lock. A `choiceLock=0|1` knob on the v4 candidate syntax gives the reference arm. The optimizer
(`candidates.py`) appends Choice Specs last for sets whose strongest attack is special (014's measure), Band (physical) and Scarf (any
attack) after it only when the ledger has a copy (post-game items option), and builds one `choice_item` extra set per special
attacker: its best four special attacks by the coverage rule (research R7a) held with Specs, dropped with a recorded reason when a move is dead or the set duplicates one
offered (031's pattern). `run.EXTRA_KINDS` gains `choice_item`. Acceptance follows 033's protocol and scripts.

## Technical Context

**Language/Version**: Node (player, `sim/`), Python 3.12 (`uv`, optimizer and scripts)

**Primary Dependencies**: `sim/policy/expectimax2.mjs` (`execMove`, `doSwitch`, `playerMoveActs`, `rootState`, `signature`,
`holdEffect`), `sim/gauntlet.mjs` (`CANDIDATE_KEYS`), the turn-order port `sim/ai/cmds/battler.mjs:116` (Scarf, already there),
`sim/damage.mjs:365` (Band and Specs, already there), the decomp (`battle_controller_player.c:3917`
`BattleControllerPlayer_UpdateMoveBuffers`, `battle_lib.c:2307` the invalid-move check, `:6724` the stat boosts, `:1248` Scarf's Speed),
the vendored engine (`data/items.ts` `choiceband`/`choicespecs`/`choicescarf`, `data/conditions.ts` `choicelock`),
`candidates.extra_item_candidates`, `candidates.member_candidates` (the 031 extra block), `run.EXTRA_KINDS`, 033's scripts

**Storage**: `runs/034-evidence/` (local) with copies under `specs/034-h4-choice-items/evidence/`

**Testing**: Node (`sim/test/choice_items.test.mjs` new; replay green), pytest (`tests/unit/test_choice_items.py` new; the whole-list
item pins of 025/028/029/031/033 strip a trailing Specs; 031's guard test covers the new extra kind)

**Target Platform**: this machine, 16 workers, measurements alone

**Project Type**: CLI/library (worker + optimizer)

**Performance Goals**: player speed unchanged within noise for teams without a Choice item; a locked holder's second ply plays one
move plus up to five switches (measured in T023 from the paired script's gauntlets per second);
the screen gains one item deviation per special set plus the Specs extra sets

**Constraints**: replay byte-identical; engine untouched; `sim_code_hash` and `platsim_code_hash` change; ledger version changes
only with an entry; default runs unaffected by FR-015; full pytest at the merge gate (the battle worker is affected)

**Scale/Scope**: three stories, two layers plus the screen's kind list; about 25 tasks (at the size limit; FR-015 is the split point
if it runs long)

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | lock start and end, the boosts and Struggle cited from the decomp; copies from the ledger |
| II. Showdown is the engine | Pass | untouched; each point checked, differences ledgered |
| III. Legality | Pass | Specs 1 copy; Band and Scarf only where the ledger gives copies (post-game option); `realize` unchanged |
| IV. Reproducible | Pass | deterministic rule and extra-set build; fresh seeds for the decision |
| V. Positive controls | Pass | constructed cases, the knob (off = today), engine checks, the conditions control, the pairing control, the kind guard |
| VI. Reference-first | Pass | the player check (model on vs off) before the optimizer change |
| VII. Competent player | Pass | a competent player knows a Choice holder is locked; the README states the measurement change |

## Project Structure

```text
specs/034-h4-choice-items/  plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md
sim/policy/expectimax2.mjs            choiceSlot: set in execMove, cleared in doSwitch, read in playerMoveActs, from the live battle at the root, in signature
sim/gauntlet.mjs                      CANDIDATE_KEYS: choiceLock=0|1
sim/test/choice_items.test.mjs        NEW: engine checks (Specs, Band, Scarf, the lock); the model cases; the knob
src/platsim/optimizer/candidates.py   CHOICE_* constants; Specs/Band/Scarf appended in extra_item_candidates; choice_item extra set
src/platsim/optimizer/run.py          EXTRA_KINDS gains choice_item
tests/unit/test_choice_items.py       NEW: offer rules (default and post-game), the extra set, lists otherwise unchanged
```

**Structure Decision**: as above; no new modules.

## Phase 0: Research — [research.md](research.md) R1 to R8. Phase 1: [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md).

## Post-design Constitution Check

Unchanged after research and design: all pass.

## Complexity Tracking

None. (Size note: at the feature-size limit; the post-game Band/Scarf offer, FR-015, can move to a follow-up feature if needed.)
