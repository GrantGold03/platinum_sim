# Implementation Plan: H4, Metronome

**Branch**: `035-h4-metronome` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/035-h4-metronome/spec.md`

## Summary

The player (`sim/policy/expectimax2.mjs`) gains per-Pokemon `metMove` (last move used, or null) and `metCount` (0 to 10), read at the
root from the live battle (Showdown's `metronome` volatile: `lastMove`, `numConsecutive`), updated in `execMove` as the game does
(same move +1 up to 10, else 0 and remember the move; a no-effect result takes back this turn's rise), cleared in `doSwitch`, and fed
to the damage input (`bt.metronomeTurns`) instead of the live count; part of the damage-cache key and of the state signature only when
non-zero (signatures seed the AI samples: 034's lesson). A `metronome=0|1` knob gives the reference arm (off = today's live count,
fixed). Engine checks (`sim/test/metronome.test.mjs`) compare Showdown's Gen 4 Metronome with the game; a difference that can occur in
League play is corrected by a code patch registered at load next to `sim/ai/patches.mjs` (a ledger entry `corrected`, no data patch),
the rest recorded as accepted (owner's decision). The optimizer appends Metronome last (after the Choice items) for every set with an
attack. Acceptance is 034's protocol and scripts.

## Technical Context

**Language/Version**: Node (player, engine patch, `sim/`), Python 3.12 (`uv`, optimizer and scripts)

**Primary Dependencies**: `sim/policy/expectimax2.mjs` (`monFromReal`, `execMove`, `doSwitch`, `damageTable` input `fix`, `signature`),
`sim/damage.mjs:536` (the formula, unchanged) and `:889` (the live count), `sim/gauntlet.mjs` (`CANDIDATE_KEYS`), `sim/gamedata.mjs`
`prepareDex` and `sim/ai/patches.mjs` (the load-time patch pattern), the decomp (`battle_lib.c:6160` update, `:6181` verify, `:2134`/
`:2212` switch, `battle_script.c:1350` damage), the vendored engine (`data/mods/gen4/items.ts` `metronome`), `data/divergences.json`,
`candidates.extra_item_candidates`, 034's scripts

**Storage**: `runs/035-evidence/` (local) with copies under `specs/035-h4-metronome/evidence/`

**Testing**: Node (`sim/test/metronome.test.mjs` new; replay green), pytest (`tests/unit/test_metronome.py` new; the whole-list item pins of
025/028/029/031/033/034 strip a trailing `metronome`)

**Target Platform**: this machine, 16 workers, measurements alone

**Project Type**: CLI/library (worker + optimizer)

**Performance Goals**: player speed unchanged within noise (two fields per Pokemon; the damage cache key gains the count only for holders);
the screen gains one item deviation per attacking set

**Constraints**: replay byte-identical; vendored engine untouched (corrections are load-time patches); `sim_code_hash` and
`platsim_code_hash` change; the ledger version changes with each entry; full pytest at the merge gate

**Scale/Scope**: three stories, two layers plus a possible engine patch; about 22 tasks

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | the count rule and formula cited from the decomp; copies from the ledger |
| II. Showdown is the engine | Pass | the vendored engine untouched; differences ledgered, corrected by a load-time patch where they occur in League play |
| III. Legality | Pass | unlimited copies; `realize` unchanged |
| IV. Reproducible | Pass | deterministic rule; fresh seeds for the decision |
| V. Positive controls | Pass | constructed cases, the knob (off = today), engine checks before and after a patch, the conditions and pairing controls |
| VI. Reference-first | Pass | the player check (model on vs off) before the optimizer change |
| VII. Competent player | Pass | a competent player tracks a Metronome streak; the README states the measurement change |

## Project Structure

```text
specs/035-h4-metronome/  plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md
sim/policy/expectimax2.mjs        metMove/metCount: root, execMove, doSwitch, damage input, cache key, signature
sim/gauntlet.mjs                  CANDIDATE_KEYS: metronome=0|1
sim/ai/patches.mjs (or a new sim/item_patches.mjs)   a Metronome count patch only if the engine checks find a League-relevant difference
data/divergences.json             entries for each difference (corrected or accepted)
sim/test/metronome.test.mjs       NEW: engine checks; the model cases; the knob
src/platsim/optimizer/candidates.py   Metronome appended last in extra_item_candidates
tests/unit/test_metronome.py      NEW: offer rule, lists otherwise unchanged
```

**Structure Decision**: as above; no new module unless an engine patch is needed.

## Phase 0: Research — [research.md](research.md) R1 to R7. Phase 1: [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md).

## Post-design Constitution Check

Unchanged after research and design: all pass.

## Complexity Tracking

None.
