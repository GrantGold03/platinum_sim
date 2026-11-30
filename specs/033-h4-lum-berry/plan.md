# Implementation Plan: H4, Lum Berry

**Branch**: `033-h4-lum-berry` | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/033-h4-lum-berry/spec.md`

## Summary

The player (`sim/policy/expectimax2.mjs`) gains one helper, `lumCure(X, m)`, called at the three places its model sets a major
status: `statusMove` (a landed status move), the Yawn step in `endOfTurn`, and Rest. If the Pokemon holds an item whose hold effect is
`HOLD_EFFECT_STATUS_RESTORE` and the model is on, the status (and the sleep / toxic counters) is cleared and the item removed. This
matches the game's timing (research R1): the cure runs right after the move that set the status, and Yawn's sleep is cured in the
same end-of-turn pass. A `lum=0|1` knob on the v4 candidate syntax (028/029 pattern) gives the reference arm. Engine checks follow
029's test pattern; differences go to the ledger. The optimizer appends Lum last in `extra_item_candidates` (after King's Rock), for
members that at least one League status move modelled by the player can affect; the screen's item-deviation kind screens it
unchanged. Acceptance is 029/031's protocol and scripts, copied to this feature, with the paired player check under Shift on fresh
seeds and a conditions control.

## Technical Context

**Language/Version**: Node (player, `sim/`), Python 3.12 (`uv`, optimizer and scripts)

**Primary Dependencies**: `sim/policy/expectimax2.mjs` (`statusMove`, `endOfTurn`, `holdEffect`, `statusImmune`), `sim/gauntlet.mjs`
(`CANDIDATE_KEYS`), the decomp (`battle_lib.c:4967` `BattleSystem_TriggerHeldItemOnStatus`; call sites
`battle_controller_player.c:3745` after a move's effects and `:1701` in the end-of-turn checks after the Yawn step at `:1683`), the
vendored engine (`data/items.ts` `lumberry`), `data/generated/trainers.json` (League parties), `candidates.extra_item_candidates`,
`candidates._item_for_effect`, 031's scripts (`acceptance.py`, `attribution.py`, `equal_levels.py`, `paired_policies.py`,
`hand_check.py`)

**Storage**: `runs/033-evidence/` (local) with copies under `specs/033-h4-lum-berry/evidence/`

**Testing**: Node (`sim/test/lum_berry.test.mjs` new; replay green; the V4_OPTS pin unchanged since the default is on), pytest
(`tests/unit/test_lum_berry.py` new; item-list pins in `test_h4_items.py`, `test_shell_bell.py`, `test_resist_berries.py`,
`test_kings_rock.py` updated where they pin whole lists)

**Target Platform**: this machine, 16 workers, measurements alone

**Project Type**: CLI/library (worker + optimizer)

**Performance Goals**: player speed unchanged within noise (one hold-effect lookup where a status lands); the screen gains one item
deviation per set for almost every member (more teams screened than 029/031; counted and timed at T014)

**Constraints**: replay byte-identical; engine untouched; `sim_code_hash` and `platsim_code_hash` change; the ledger version changes
only with an entry; the merge gate includes the full pytest (the battle worker is affected)

**Scale/Scope**: three stories, two layers (player, optimizer), about 20 tasks

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | the trigger, its timing and the cure set cited from `battle_lib.c` and `battle_controller_player.c`; copies from the ledger |
| II. Showdown is the engine | Pass | untouched; each timing point checked, differences ledgered |
| III. Legality | Pass | unlimited copies; `realize` and the validator unchanged |
| IV. Reproducible | Pass | deterministic rule and offer; seeds unchanged; fresh seeds for the decision |
| V. Positive controls | Pass | constructed cases, the knob (off = today), engine checks, the conditions control, the pairing control |
| VI. Reference-first | Pass | the player check (model on vs off) before the optimizer change |
| VII. Competent player | Pass | the player foresees the cure a competent player foresees for the statuses it models; the README states the unforeseen uses (side-effect statuses, confusion) and the measurement change |

## Project Structure

```text
specs/033-h4-lum-berry/  plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md
sim/policy/expectimax2.mjs           lumCure at the three status-setting points; X.opts.lum
sim/gauntlet.mjs                     CANDIDATE_KEYS: lum=0|1
sim/test/lum_berry.test.mjs          NEW: engine checks; the model cases; the knob
src/platsim/optimizer/candidates.py  lum_offered(const); extra_item_candidates appends Lum last
tests/unit/test_lum_berry.py         NEW: offer rule, append order, lists otherwise unchanged, single-status berries absent
```

**Structure Decision**: as above; no new modules.

## Phase 0: Research — [research.md](research.md) R1 to R6. Phase 1: [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md).

## Post-design Constitution Check

Unchanged after research and design: all pass.

## Complexity Tracking

None.
