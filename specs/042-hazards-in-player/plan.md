# Implementation Plan: Entry hazards in the battle player (Stealth Rock and Toxic Spikes)

**Branch**: `042-hazards-in-player` | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/042-hazards-in-player/spec.md`

## Summary

The work is in `sim/policy/expectimax2.mjs`, behind a new v4 knob `hazards` (absent from V4_OPTS until the check passes, then on;
never read by v1 and v2), plus one rendering change in the report:

1. **State**: per side `rocks` and `tspikes` (layers); per Pokemon `entered`. Read from the live side conditions and
   `previouslySwitchedIn` in `rootState` / `monFromReal`; in `signature` only on a side that holds a hazard (data-model).
2. **Moves**: in `statusMove`, Stealth Rock (fails if set) and Toxic Spikes (fails at 2 layers) on the opponent's side; no target,
   Protect or accuracy gate (R1 H1a, H2a).
3. **Entry**: in `doSwitch`, for the incoming Pokemon: Magic Guard; Toxic Spikes (grounded check, Poison removal, immunities, poison or
   bad poison, Lum); Stealth Rock (Rock divisor, floor, minimum 1); `afterHpLoss`; `entered`; then the existing entry abilities (R1
   H1-H3, data-model). This covers voluntary switches, replacements and the Shift prompt (R2).
4. **Leaf**: the entries still to come, once per unentered League Pokemon (R4; clarify): the rock damage and the poison penalty. No
   weight; the retune may add one.
5. **The AI's view**: `shadowBattle` writes the predicted `stealthrock` / `toxicspikes` side conditions (consistency only: the AI never
   reads hazards on its own side, R2).
6. **Report**: the move source of a pre-evolution move gains "keep it as <Pre> until Lv N, then evolve" when the evolution would
   otherwise come earlier (R3; FR-010). Rendering only.

**Engine**: nothing reachable today differs (R1). H2i (Synchronize after Roar), H2d (Magic Guard Poison type), H2g (Mold Breaker) and
H3a (hazard order) are ledgered as accepted; H2i carries the condition that 043/044 must not offer Roar or Whirlwind without revisiting
it. H3b and H1f are tested; a difference found is ledgered.

**Measurement** (R6): 041's pattern. The check team (041's with Stealth Rock on Blissey and Toxic Spikes on Roserade), 2,000 pairs
under Shift on fresh seeds; the standing teams' identity in both orders with speed; acceptance on both codes, everything identical.

## Technical Context

**Language/Version**: Node (the player, `sim/`), Python 3.12 (`uv`; the report note, the scripts and the ledger)

**Primary Dependencies**:
- `sim/policy/expectimax2.mjs` (`monFromReal`, `rootState`, `signature`, `statusMove`, `doSwitch`, `leafValue`, `shadowBattle`, header
  notes, KNOWN GAPS);
- `sim/gauntlet.mjs` (`CANDIDATE_KEYS.hazards`);
- `src/platsim/report/csv_report.py` `move_source` (and whatever else renders move sources: checked in T013);
- `src/platsim/divergence/mechanics.py` (ledger entries);
- 041's scripts, copied, with the move-use counts switched to the hazard moves.

**Storage**: `runs/042-evidence/` (local), with small copies under `specs/042-hazards-in-player/evidence/`

**Testing**:
- Node: `sim/test/hazards.test.mjs` (new), modelled on `drainheal.test.mjs`: engine battles for each R1 rule; constructed player
  states for each spec scenario; the knob; the leaf term; the shadow view.
- pytest: the ledger test; a report test for the pre-evolution note (one case that needs it, one that does not).

**Target Platform**: this machine, 16 workers, measurements alone

**Project Type**: CLI/library (worker)

**Performance Goals**: recorded, no gate; without hazards the cost is one flag read per entry and leaf.

**Constraints**:
- the engine and the optimizer untouched; the snapshot and stored results identical;
- `sim_code_hash` and `platsim_code_hash` change;
- knob off = today, byte for byte; knob on = today for any team without the two moves.

**Scale/Scope**: four stories, two layers (the player; the report's text), about 22 tasks. Machine time: one 2,000-pair check (about
5 min), identity runs, acceptance (about 35 min for both sides), gates (about 1 h 45 min).

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | every rule cited from the decomp (R1) |
| II. Showdown is the engine | Pass | untouched; four differences ledgered, none reachable today |
| III. Legality | Pass | the check team validates; TM76's one copy respected; the pre-evolution note makes the delayed evolution explicit |
| IV. Reproducible | Pass | deterministic model; fresh seeds |
| V. Positive controls | Pass | constructed cases per rule; knob off = today (replay); the pairing control; the control modes; identity on the standing teams |
| VI. Reference-first | Pass | the knob-off player is the reference; measured before the default flips |
| VII. Competent player | Pass | a competent player knows what hazards do and that every League Pokemon will enter; the README states what changed; the unweighted leaf value is a known approximation, listed for the retune |

Post-design re-check: unchanged (Pass on all seven).

## Project Structure

```text
specs/042-hazards-in-player/        plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md validation-log.md
sim/policy/expectimax2.mjs          the model; header notes and KNOWN GAPS
sim/gauntlet.mjs                    CANDIDATE_KEYS.hazards
sim/test/hazards.test.mjs           NEW: engine comparisons, constructed player cases, the knob, the leaf term
sim/test/expectimax2.test.mjs       the V4_OPTS pin gains hazards at the flip
src/platsim/report/csv_report.py    the pre-evolution note (and any other renderer of move sources)
tests/                              the report note's test
src/platsim/divergence/mechanics.py ledger entries H2i, H2d, H2g, H3a (accepted); data/divergences.json regenerated
README.md, FUTURE-FEATURES.md, RUN-STATE.md
```

## Phase 0: Research — [research.md](research.md) R1 to R6. Phase 1: [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md).

## Risks

- **The leaf term is unweighted** (owner's choice): it may make the player set hazards too eagerly, e.g. against Bertha, whose team
  resists rocks. The check's move counts and per-trainer tally show it; a loss stops the feature; tuning is the retune's.
- **The standing teams must be identical**: checked from the team files before the run (041's lesson): none carries either move
  (2026-12-05, positive control).
- **Foe replacements are rare inside the search** (`koStop`): the hazard acts mostly through the leaf; constructed tests cover
  `doSwitch` directly and through `scoreShift`.
- **The report note touches existing reports**: rendering only; acceptance compares stored results, which do not change. If any
  standing report's text changes, it is listed in the validation log as a correction.
- **A supported loss** stops the feature at a report to the owner.
