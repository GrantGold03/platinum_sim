# Implementation Plan: The position score sees who the trainer sends in after a knockout (049, v5 retune R3a)

**Branch**: `049-ko-replacement` | **Date**: 2026-12-14 | **Spec**: [spec.md](spec.md)

## Summary

1. **The matchup term in `leafValue`** (research R1 to R3). When `X.opts.matchW > 0` and the position is not terminal:
   - `S = cloneState(S)`, then `replaceFainted(X, S)`: the search's existing post-KO step. The opponent's replacement comes from
     `predictOpponent(X, S, 'repl', 1)` (the trainer AI's PostKOSwitchIn, memoised per signature), then the player's from the
     best `matchupScore` (FR-002, FR-013). Entry effects (hazards, Intimidate, weather abilities) apply as in any `doSwitch`.
   - 047's horizon then runs on that position, as today.
   - The leaf is computed on the result as today, plus `matchW × clamp(race(X, S, me, foe), -1, 1)` for the two actives, when both
     are alive (FR-001, FR-003, FR-004).
2. **`race(X, T, mm, foe)`** (R2): the body of `matchupScore` factored out. `matchupScore` keeps its clone, its `fresh` flag and its
   boost reset and calls `race`, so its results are byte-identical. The leaf calls `race` on the actives as they are, boosts
   included, because they are on the field.
3. **The knob** (R4): `matchW`, a candidate key with values 0 to 2 in steps of 0.05 (`0.1`, `0.25`, `0.5`, `1`). Absent in
   v1/v2/v4 (read as 0), so the guard keeps today's leaf byte-identical.
4. **Tests** (R5): `sim/test/ko_replacement.test.mjs`.
5. **Measurement** (R6): `specs/049-ko-replacement/scripts/acceptance.py`, adapted from 048's:
   - grid on b2thr (picks w), stall, heal and rain (loss screens);
   - the losses at each trainer from `lost_at`;
   - panel arms: the base, the chosen w, H = 1, and w with H = 1, against the reference;
   - caches in `runs/049-evidence/sides/`.
   The Lucian position from the diagnosis is re-scored with w on (US1 scenario 2) by an evidence trace script.
6. **Docs**: the README player paragraph and limitations; ARCHITECTURE; FUTURE-FEATURES; the retune doc §6 (the owner's R3
   scoping) and §7; RUN-STATE.

## Technical Context

**Language/Version**: Node (`sim/`); Python 3.14 (`uv`) for measurement.

**Primary Dependencies**: `expectimax2.mjs`:
- `leafValue`, `replaceFainted`, `predictOpponent`, `doSwitch`, `matchupScore`;
- `damageOutcomes`, `hitChance`, `staticInfo`, `cloneState`, `terminal`, `activeOf`.

**Testing**: Node (new test file; existing suites unchanged); the full pytest as the gate.

**Performance Goals**: measured (SC-006). The new costs per leaf:
- a state clone;
- a trainer-AI replacement prediction at a KO leaf. It needs a view (a shadow battle) per new signature, memoised per decision,
  and shared with the second ply's own replacement predictions;
- a damage race (up to 8 damage tables, memoised per decision).

**Constraints**: w = 0 is byte-identical (FR-005); no new game values; no v5 registration (FR-012).

**Scale/Scope**: three stories, one layer, about 13 tasks. Runs:
- identity: 2 small sides;
- grid: 4 teams × 5 arms = 20 sides (the base reruns, as the code hash changes);
- panel: 8 teams × 5 policies = 40 sides, minus the grid's overlap;
- about 3 h of runs and 2 h of gates. All local.

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | the replacement is the trainer AI's own PostKOSwitchIn (`sim/ai`, decomp port), already used by the second ply; the race uses the decomp-cited damage and accuracy code |
| II. Showdown engine | Pass | untouched |
| III. Legality | Pass | untouched |
| IV. Reproducible, honest | Pass | w = 0 byte-identical; deterministic (the model's own sample streams); the rule fixed before the runs; losses reported |
| V. Positive controls | Pass | tests compare against the hand-applied replacement and race; the base reproduces 047's numbers; the Lucian position is re-scored |
| VI. Reference-first | Pass | against the reference and the base; speed stated |
| VII. Competent player | Pass | a competent player thinks about what the trainer sends in next, and brings in its best counter |

Post-design re-check: unchanged.

## Project Structure

```text
specs/049-ko-replacement/      plan research data-model quickstart contracts/ scripts/ evidence/ tasks validation-log
sim/policy/expectimax2.mjs     race() factored from matchupScore; the term in leafValue; header note
sim/gauntlet.mjs               CANDIDATE_KEYS.matchW
sim/test/ko_replacement.test.mjs   NEW
```

## Risks

- **The race is a heuristic**, and it now enters every leaf. A large w could make the player chase favourable matchups over damage
  (switching too much). The grid's loss screens catch it, and the voluntary-switch counts are reported.
- **Speed**: a view per new KO signature. If the cost is large, a cheaper replacement read is a follow-up; the rule does not
  change.
- **K = 1 replacement sample**: the same budget the second ply uses. The prediction is then a single Pokemon, so the
  probability-weighted mix of FR-002 has one entry. A larger budget is out of scope.
