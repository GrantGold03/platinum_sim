# Implementation Plan: The player's model clears the move-hit record after every action (046, v5 retune R1)

**Branch**: `046-move-hit-clear` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/046-move-hit-clear/spec.md`

## Summary

The change is in the battle player's model (`sim/policy/expectimax2.mjs`) and its candidate parser (`sim/gauntlet.mjs`).

1. **The clear** (research R1, R2): in `resolveTurn`'s mover loop, when the knob `hitClear` is on, every branch that leaves a
   mover's action has `S.moveHit[side] = 0`. A mover takes an action when its active Pokemon is alive at the start of that action.
   This is the game's `ClearFlags` at `MoveEnd` (`battle_controller_player.c:3986`, `:4389`), run once per action whatever path the
   action took. Switches (`doSwitch`) and the AI's Full Restore already clear the record and are unchanged.
2. **The knob** (R3): `hitClear` is off in V1, V2 and V4 opts, and is a candidate key (`expectimax2-v4?...&hitClear=1`). With it off
   the code path is skipped, so decisions are byte-identical.
3. **Tests** (R4): a Node test per kind of action with the knob on and off, plus the existing replay, determinism and flinch suites
   unchanged.
4. **Measurement** (R5): the reference `expectimax2-v4?kPly2=2` and the candidate `expectimax2-v4?kPly2=2&hitClear=1` on the eight
   R0 panel teams, 2,000 paired gauntlets each, using the R0 tooling with a separate cache folder. Also v4 on b2 and stall, 200
   gauntlets each, against `main`'s R0 sides (SC-002).
5. **Docs**: README (the player section and the candidate keys), `docs/ARCHITECTURE.md`, FUTURE-FEATURES, RUN-STATE.

## Technical Context

**Language/Version**: Node (the battle worker, `sim/`); Python 3.14 (`uv`) only for the measurement scripts.

**Primary Dependencies**:
- `sim/policy/expectimax2.mjs`: `resolveTurn` (the mover loop), `doMove`, `applyHit`, `flinchStop`, `doSwitch`, the opts objects.
- `sim/gauntlet.mjs`: `CANDIDATE_KEYS`.
- `research/v5-retune/r0_baseline.py`: `team_requests`, `run_side`, `pair`.
- `sim/ai/opponent.mjs`: the live tracker, read only, the model to match.

**Storage**: `runs/046-evidence/` (local, gitignored), with small copies under `specs/046-move-hit-clear/evidence/`.

**Testing**:
- Node: `sim/test/hit_clear.test.mjs` (new). `flinch.test.mjs`, `replay.test.mjs`, `determinism.test.mjs` and
  `policy_speedups.test.mjs` pass unchanged.
- pytest: the full suite as the gate. No Python code changes.

**Target Platform**: this machine, 16 workers. Measurements run alone.

**Project Type**: CLI / library (the battle worker)

**Performance Goals**: the candidate within 5% of the reference's speed (SC-005). More identical end states may merge with the
fix on.

**Constraints**:
- v4, v2 and v1 byte-identical (FR-003). Replay digests unchanged.
- No new policy name and no default changed (FR-005).
- Every changed line cites the decomp (FR-007).

**Scale/Scope**: three stories, one layer (the player model), 12 tasks (thirteen test cases). Machine time: about 17 sides of 3 to 4 minutes (about
1 h) plus the gates (about 2 h).

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | the rule is `ClearFlags` at `MoveEnd` (`battle_controller_player.c:3962-3986`, `:4389`); every action's route to `MoveEnd` was read (R1) |
| II. Showdown is the engine | Pass | the engine is untouched; only the player's model of the trainer AI changes |
| III. Legality | Pass | not touched |
| IV. Reproducible, honest | Pass | knob off = byte-identical; paired seeds; McNemar exact; every result logged, losses included (FR-009) |
| V. Positive controls | Pass | each test asserts the record set before the action (so a clear is observable); the knob-off arm must keep it; the 030 flinch test is the existing control |
| VI. Reference-first | Pass | a correctness fix measured against the decided reference (`kPly2=2`), the heavier search family |
| VII. Competent player | Pass | a competent player knows the trainer AI's behaviour, which includes what it remembers; the fix only makes that knowledge match the game. A supported loss becomes a recorded limitation (FR-009) |

Post-design re-check: unchanged.

## Project Structure

```text
specs/046-move-hit-clear/      plan.md research.md data-model.md quickstart.md contracts/ scripts/ evidence/ tasks.md validation-log.md
sim/policy/expectimax2.mjs     the clear in resolveTurn's mover loop; hitClear in the header's knob list
sim/gauntlet.mjs               CANDIDATE_KEYS.hitClear
sim/test/hit_clear.test.mjs    NEW
specs/046-move-hit-clear/scripts/acceptance.py   NEW: the panel measurement and the v4 identity check
README.md, docs/ARCHITECTURE.md, FUTURE-FEATURES.md, RUN-STATE.md
```

## Phase 0: [research.md](research.md) R1 to R6. Phase 1: [data-model.md](data-model.md), [contracts/hit-clear-knob.md](contracts/hit-clear-knob.md), [quickstart.md](quickstart.md).

## Complexity Tracking

None. A single guarded assignment and one candidate key.

## Risks

- **A supported loss.** Foreseeing fewer AI switches may expose a leaf weakness. Per clarify Q3 the fix is adopted anyway, and the
  loss is recorded and diagnosed (FR-009). v5's own rule then needs R2 or R3 to recover it.
- **Aliasing.** If two branches returned by `doMove` share one state object, the clear touches both. That is harmless: both come from
  the same action. R2 checks that `doMove` clones whenever it splits.
- **The cache must not be overwritten.** `r0_baseline.py` names its caches without the code hash. The acceptance script uses
  `runs/046-evidence/sides/` so R0's `main` sides stay intact.
