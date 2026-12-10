# Implementation Plan: The player's position score sees the residual effects past its two-turn look-ahead (047, v5 retune R2)

**Branch**: `047-leaf-horizon` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/047-leaf-horizon/spec.md`

## Summary

1. **The roll-forward** (research R1, R2): `leafValue(X, S)` gains a first step. When `X.opts.horizon > 0` and the position is not
   terminal, it clones `S` and applies the model's own `endOfTurn` H times, stopping early if one side has nothing left. It then
   scores the rolled copy with the unchanged leaf code. `S` itself is never modified (FR-004).
2. **The knob** (R3): `horizon`, an integer 0 to 8. Absent (0) in v1, v2 and v4; a candidate key `horizon=N`.
3. **Tests** (R4): hand-built positions per effect (Toxic at a counter, poison, burn, Leech Seed, Ingrain, Aqua Ring, Leftovers,
   a pending Wish, sandstorm, a residual KO, screens counting down). Each checks that the leaf with H equals the leaf of the state after
   H `endOfTurn` calls, and that H = 0 equals today's leaf exactly.
4. **Tuning and measurement** (R5): the R0 tooling, with caches in `runs/047-evidence/sides/`:
   - identity: v4 on b2 and stall, 200 each, against `main`;
   - the grid: the base and H in {1, 2, 4, 8} on stall, heal and rain;
   - H chosen by FR-006;
   - the panel: the reference, the base and the base with the chosen H on all eight teams.
5. **Docs**: README (the player paragraph, the "does not model" list, the v5 retune lines), ARCHITECTURE, FUTURE-FEATURES, the
   retune research doc §7, RUN-STATE.

## Technical Context

**Language/Version**: Node (the battle worker, `sim/`); Python 3.14 (`uv`) only for the measurement scripts.

**Primary Dependencies**:
- `sim/policy/expectimax2.mjs`: `leafValue`, `endOfTurn`, `cloneState`, `terminal`/`aliveCount`, the opts objects.
- `sim/gauntlet.mjs`: `CANDIDATE_KEYS`.
- `research/v5-retune/r0_baseline.py`: `team_requests`, `run_side`, `pair`.

**Storage**: `runs/047-evidence/` (local, gitignored), with copies under `specs/047-leaf-horizon/evidence/`.

**Testing**:
- Node: `sim/test/leaf_horizon.test.mjs` (new). The replay, determinism, policy-speedups and expectimax2 tests pass unchanged.
- pytest: the full suite as the gate.

**Target Platform**: this machine, 16 workers, measurements alone.

**Project Type**: CLI / library (the battle worker).

**Performance Goals**: the cost is H `endOfTurn` calls and one clone per leaf. Measured and stated (SC-006); no hard limit, since
the owner decides v5 on clear rates and the cost.

**Constraints**: H = 0 byte-identical (FR-002); no new effect values (FR-009); no v5 registration (FR-011); `endOfTurn` unchanged.

**Scale/Scope**: three stories, one layer (the player model), about 13 tasks. Machine time:
- identity: 2 small sides;
- grid: 15 sides;
- panel: 24 sides, about 3 to 4 minutes each, so about 2.5 h;
- gates: about 2 h.

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | the roll-forward is the existing `endOfTurn`, every step cited to the decomp in 040 to 042; no new values (FR-009) |
| II. Showdown is the engine | Pass | untouched |
| III. Legality | Pass | not touched |
| IV. Reproducible, honest | Pass | H = 0 byte-identical; deterministic roll-forward; paired seeds; the grid and the choice rule fixed before the runs (FR-006); losses reported |
| V. Positive controls | Pass | each test compares against `endOfTurn` applied by hand, and against H = 0; the base reproduces 046's numbers |
| VI. Reference-first | Pass | measured against the decided reference and the base; the speed cost is stated |
| VII. Competent player | Pass | a competent player knows Toxic grows and Leech Seed drains; the leaf now counts what such a player counts |

Post-design re-check: unchanged.

## Project Structure

```text
specs/047-leaf-horizon/          plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md validation-log.md
sim/policy/expectimax2.mjs       the roll-forward in leafValue; horizon in the header's knob list
sim/gauntlet.mjs                 CANDIDATE_KEYS.horizon
sim/test/leaf_horizon.test.mjs   NEW
specs/047-leaf-horizon/scripts/acceptance.py   NEW
README.md, docs/ARCHITECTURE.md, FUTURE-FEATURES.md, docs/v4-retune-research.md, RUN-STATE.md
```

## Phase 0: [research.md](research.md) R1 to R6. Phase 1: [data-model.md](data-model.md), [contracts/horizon-knob.md](contracts/horizon-knob.md), [quickstart.md](quickstart.md).

## Complexity Tracking

None beyond the tuned H, which the owner decided (method A).

## Risks

- **Over-valuing residuals the opponent would switch away from.** The trainer AI switches; the roll-forward assumes the actives stay.
  A long H may over-count. The grid and the choice rule's preference for small H guard against it.
- **Double counting poison** (the fixed penalty plus the HP loss). The assumptions record it as evidence for method C if it shows.
- **Speed.** At H = 8, each leaf runs eight `endOfTurn` calls. If the chosen H costs a lot, the owner weighs it at v5 registration.
- **No change on stall.** If the stall team's problem is the move choice (healing at full HP), not the leaf, the stall gap may not
  narrow. SC-004 reports that plainly; R3 is then the next lever.
