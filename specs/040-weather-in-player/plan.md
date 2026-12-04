# Implementation Plan: Weather in the battle player

**Branch**: `040-weather-in-player` | **Date**: 2026-12-04 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/040-weather-in-player/spec.md`

## Summary

The work is in `sim/policy/expectimax2.mjs`, behind a new v4 knob `weather` (default on in v4 once the check passes; absent in v1 and v2,
which keeps them unchanged):

1. **State**: the predicted state gets `weatherTurns` next to `weather`, read from the live battle's `weatherState.duration` (0 means
   permanent) in `rootState` and copied in `cloneState`.
2. **Setting weather**:
   - in `statusMove`, the four weather moves follow the game's rules (R1 W1 to W3, including Hail's quirk against permanent hail);
   - in `doSwitch`, the weather abilities on entry (W6), beside Intimidate.
3. **End of turn**: the countdown and expiry (W4). On the ending turn there is no sand or hail chip and no weather-ability residual.
   On other turns the residuals run in the game's order (W5): Ice Body, Dry Skin and Solar Power, before Leftovers, Black Sludge and
   burn.
4. **Effects through the predicted weather**:
   - the damage table passes `S.weather` into `calcDamage`'s field (the shared damage code already has every damage rule);
   - `shadowBattle` overrides `field.weather` and `field.weatherState`, so the trainer AI's prediction and the speed code
     (Swift Swim, Chlorophyll) read the predicted weather;
   - Thunder and Blizzard accuracy in `hitChance` (W12);
   - Cloud Nine on Solar Beam's sun skip;
   - the weather heals (W14);
   - Leaf Guard in `statusImmune` (W17).
5. **Light Clay**: screens set by a holder last `5 + param` (8) turns.
6. **Keys**: with the knob on, the weather and its turns enter `signature`, `dmgKey` and the 038 reference key. With the knob off,
   nothing changes (R6).

**Engine**: nothing League-relevant differs (R1). W2 and W9 are ledgered as accepted (Leaf Guard against Rest is equal: research R1 W17) in
`src/platsim/divergence/mechanics.py`; `sim/item_patches.mjs` is untouched.

**Measurement**: 030's protocol. Three teams × 2,000 pairs under Shift on fresh seeds, with a per-trainer tally. Then acceptance on
both codes (036/037 scripts) and the v4 replay entry re-recorded.

## Technical Context

**Language/Version**: Node (the player, `sim/`), Python 3.12 (`uv`; the scripts and the ledger)

**Primary Dependencies**:
- the player:
  - `sim/policy/expectimax2.mjs` (`rootState`, `cloneState`, `signature`, `dmgKey*`, `damageTable`, `shadowBattle`, `hitChance`,
    `doSwitch`, `statusMove`, `execMove`'s charge check, `endOfTurn`, `statusImmune`);
  - `sim/gauntlet.mjs` (`CANDIDATE_KEYS`);
- the shared damage code: `sim/damage.mjs` (unchanged);
- the decomp and the engine references in research R1;
- the scripts copied from 037.

**Storage**: `runs/040-evidence/` (local), with small copies under `specs/040-weather-in-player/evidence/`

**Testing**:
- Node: `sim/test/weather.test.mjs` (new), with constructed states for every rule W1 to W18 the player models, the knob, and the
  engine comparisons. The replay test: v1, v2 and v4 with `weather=0` against the old fixture; v4 re-recorded at the end.
- pytest: the ledger entries' tests.

**Target Platform**: this machine, 16 workers, measurements alone

**Project Type**: CLI/library (worker)

**Performance Goals**: the cost is recorded (knob on against off, the benchmark tool, interleaved pairs as in 038); no gate. The
expected cost is small: no new branching.

**Constraints**:
- the engine is untouched;
- the optimizer is untouched (the 36-member snapshot is identical);
- `sim_code_hash` changes;
- knob off = today's play, byte for byte.

**Scale/Scope**: four stories, one layer (the player), 18 tasks. The long part is the three 2,000-pair checks plus acceptance,
about 2 to 3 hours of machine time.

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | every rule cited from the decomp (R1); species abilities from the decomp's data |
| II. Showdown is the engine | Pass | untouched; two differences ledgered, none League-relevant |
| III. Legality | Pass | nothing offered changes |
| IV. Reproducible | Pass | a deterministic model; fresh seeds for the check; the replay re-recorded with its reason |
| V. Positive controls | Pass | constructed cases per rule; knob off = today (the replay); the pairing and conditions controls; the 038 key control mode covers the new key content |
| VI. Reference-first | Pass | the knob-off player is the reference; measured on three teams before the default flips and before acceptance |
| VII. Competent player | Pass | a competent player knows the weather; the README states the per-team change and the speed cost |

Post-design re-check: unchanged (Pass on all seven).

## Project Structure

```text
specs/040-weather-in-player/   plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md validation-log.md
sim/policy/expectimax2.mjs        the model (state, moves, entry, end of turn, effects, keys); header notes and KNOWN GAPS
sim/gauntlet.mjs                  CANDIDATE_KEYS.weather
sim/test/weather.test.mjs         NEW: constructed cases, the knob, the engine comparisons
sim/test/replay_prof_a.json       v4 entry re-recorded at the end (FR-008)
src/platsim/divergence/mechanics.py   ledger entries W2 and W9 (accepted)
README.md, FUTURE-FEATURES.md     FR-010
```

## Phase 0: Research — [research.md](research.md) R1 to R6. Phase 1: [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md).

## Risks

- **Cache keys**: a state that differs only in weather must never share a view or a damage entry. Two guards: the 038 control mode
  (`PLATSIM_X2_CHECK=1`) with weather in the reference key, and a test with two states equal but for the weather.
- **Shadow field override**: the adapter caches field-derived values per decision (039's memo, `buildField`'s cache). A test runs the
  AI on two shadow states with different weather and checks that each reads its own. `PLATSIM_AI_CHECK=1` runs once on the full set.
- **A supported loss** on a team stops the feature at a report to the owner (FR-007).
