# Implementation Plan: The horizon counts both sides' attacks (048, v5 retune R2b)

**Branch**: `048-two-sided-horizon` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

1. **`horizonAttack(X, S)`** (research R1, R2): called in `leafValue`'s 047 roll-forward before each `endOfTurn` when
   `X.opts.horizonAttack === true`. It works out each active's best expected damage against the other:
   - the damage is `hitChance` × the mean of `damageOutcomes`, floored;
   - FR-005's adjustments apply: charge and recharge moves at half, the user-KO effect `HALVE_DEFENSE` not counted, the Choice lock
     respected.
   It then applies the two attacks in `speedInfo` order (the player first if `pFirst >= 0.5`), with the slower attacker skipped if
   knocked out.
   - The order is computed once per leaf, on the state the roll-forward starts from. The roll-forward changes no speed-relevant
     state except HP.
   - The best move is chosen per step, because the target's HP changes the capped mean.
2. **The knob** (R3): `horizonAttack` (`0`/`1`), a candidate key. Absent in v1/v2/v4. It has an effect only with `horizon > 0`.
3. **Tests** (R4): `sim/test/two_sided_horizon.test.mjs`.
4. **Measurement** (R5): `specs/048-two-sided-horizon/scripts/acceptance.py`, adapted from 047's:
   - teams: grid on stall, heal, rain and b2thr;
   - the move mix: the share of status and attack picks, from the R0 counts' `moves` and `attacks`/`status_moves`;
   - caches in `runs/048-evidence/sides/`.
5. **Docs**: the README player paragraph and limitations; ARCHITECTURE; FUTURE-FEATURES; the retune doc §7; RUN-STATE.

## Technical Context

**Language/Version**: Node (`sim/`); Python 3.14 (`uv`) for measurement.

**Primary Dependencies**: `expectimax2.mjs`:
- `leafValue`, `endOfTurn`, `damageOutcomes`, `hitChance`, `speedInfo`;
- `CHARGE_EFFECTS`, `eff`, `holdEffect`, `CHOICE_EFFECTS`;
- `moveInfo(X.gd, id)`, `m.ref.moveSlots`, `m.pp`, `m.choiceSlot`.

**Testing**: Node (new test file; existing suites unchanged); full pytest as the gate.

**Performance Goals**: measured (SC-006). The cost per leaf is one view (a shadow battle) for speed when both actives can attack,
plus up to 8 damage tables per step (memoised per decision).

**Constraints**: knob off is byte-identical (FR-003); no new effect values (FR-005 cites the decomp effects); no v5 registration.

**Scale/Scope**: three stories, one layer, about 13 tasks. Runs:
- identity: 2 small sides;
- grid: 4 teams × 5 arms = 20 sides, minus cache hits;
- panel: 24 sides;
- about 3 h of runs and 2 h of gates.

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | damage, accuracy, speed and charge/recharge/self-KO effects are the model's decomp-cited code; the per-turn half for two-turn moves is the game's turn count |
| II. Showdown engine | Pass | untouched |
| III. Legality | Pass | untouched |
| IV. Reproducible, honest | Pass | knob off byte-identical; deterministic; the rule fixed before the runs; losses reported |
| V. Positive controls | Pass | tests compare against hand-applied steps; the base reproduces 047's numbers |
| VI. Reference-first | Pass | against the reference and the base; speed stated |
| VII. Competent player | Pass | a competent player weighs the foe's attacks against residual damage |

Post-design re-check: unchanged.

## Project Structure

```text
specs/048-two-sided-horizon/     plan research data-model quickstart contracts/ scripts/ evidence/ tasks validation-log
sim/policy/expectimax2.mjs       horizonAttack + the call in leafValue + header note
sim/gauntlet.mjs                 CANDIDATE_KEYS.horizonAttack
sim/test/two_sided_horizon.test.mjs   NEW
```

## Risks

- **Over-estimating the foe** (best damage every turn, never a status move or switch). This under-values staying in at long H, the
  opposite of 047's bias. The grid's loss screens catch it.
- **Speed cost** of a view per leaf. If the cost is large, a cheaper order is a follow-up (no change of rule).
- **Expected damage instead of the KO probability:** a 40% KO chance becomes a deterministic non-KO. This is an approximation of the
  leaf, stated in the README.
