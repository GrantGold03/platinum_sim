# Implementation Plan: The v5 acceptance rule in levels, and registering expectimax2-v5 (050)

**Branch**: `050-v5-register` | **Date**: 2026-12-14 | **Spec**: [spec.md](spec.md)

## Summary

1. **Calibration** (research R1): `specs/050-v5-register/scripts/levels.py`.
   - **Teams:** for each R0 panel team it writes a copy with every member's `start_level` lowered by 1 to
     `runs/050-evidence/teams/<team>_m1.json`. It validates legality (`load_and_validate`) for the six optimizer-built teams and
     `ref`. The `bench` fixture is a worker team and is lowered directly (not validated, as in R0). An illegal team is raised by 1
     instead (FR-002).
   - **Runs:** the reference plays each copy through `r0_baseline.run_side` on the team's own R0 seeds (`v5-r0|<team>`), with the
     cache folder set to `runs/050-evidence/m1-sides/`, so a lowered team's file never sits beside a base-level file of the same
     name.
   - **Base rates:** the reference at the team's own levels comes from `runs/047-evidence/sides/`.
   - **Output:** points per level and a 95% interval per team (a normal interval on the paired differences; research R2).
2. **Verdicts** (R3): `levels.py judge` converts:
   - 047's panel (reference vs `&hitClear=1&horizon=1`, the v5 verdict, FR-004);
   - 046's panel;
   - 047's grid, 048's grid and 049's grid, all to levels against their own bases (US4).
   It writes `runs/050-evidence/levels-report.{md,json}`, which are copied to `evidence/`.
3. **Registration** (R4), only if v5 passes:
   - in `sim/policy/expectimax2.mjs`: `EXPECTIMAX2_V5 = 'expectimax2-v5'`, and
     `V5_OPTS = Object.freeze({ ...V4_OPTS, kPly2: 2, hitClear: true, horizon: 1, seedName: EXPECTIMAX2_V4 })`;
   - `expectimax2v5 = makeExpectimax2(EXPECTIMAX2_V5, V5_OPTS)`, registered in `sim/gauntlet.mjs`;
   - `seedName` keeps the opponent-sample streams of the measured candidate, which is seeded from `expectimax2-v4`.
4. **Tests**: `sim/test/v5_registration.test.mjs` (R5); `levels.py identity` (SC-003, SC-004).
5. **Docs**: README (the player list, `expectimax2-v5`, the rule); the retune doc §6 (the restated rule, replacing 2026-12-09's,
   kept as history) and §7; FUTURE-FEATURES; ARCHITECTURE; RUN-STATE.

## Technical Context

**Language/Version**: Node (`sim/`); Python 3.14 (`uv`) for the calibration and the judgement.

**Primary Dependencies**:
- `research/v5-retune/r0_baseline.py` (`run_side`, `pair`, `team_requests`, `TEAMS_DIR`, `SIDES`);
- `platsim.evaluate` (`load_and_validate`, `worker_team`), `platsim.stats`;
- `makeExpectimax2`, `registerPlayerPolicy`.

**Testing**: Node (new test file); the full pytest as the gate.

**Constraints**:
- **Registration adds a name only.** The default (`DEFAULT_PLAYER_POLICY = expectimax2-v4`) is unchanged (clarify Q1), and so
  are the fixtures and digests (FR-006).
- No `sim/` change before the verdict passes.

**Scale/Scope**: four stories, one small code change, about 14 tasks. Runs:
- calibration: 8 sides × about 3 min;
- identity: 4 sides × 200;
- gates: about 2 h.

## Constitution Check

| Principle | Status | Note |
|---|---|---|
| I. Decomp is ground truth | Pass | no model change; v5 is existing, decomp-cited knobs |
| II. Showdown engine | Pass | untouched |
| III. Legality | Pass | lowered teams are validated (bench is a fixture, as in R0); a team illegal one level lower is raised instead |
| IV. Reproducible, honest | Pass | the rule is the owner's, fixed before the judgement; the base rates are cached and reproduced seed by seed in 049; the intervals are reported with the point estimates |
| V. Positive controls | Pass | b2thr's step is checked against R0's calibration; v5 identity against the candidate; v4 identity against `main` |
| VI. Reference-first | Pass | judged against the reference |
| VII. Competent player | Pass | the rule now follows what changes a set's level |

Post-design re-check: unchanged.

## Project Structure

```text
specs/050-v5-register/        plan research data-model quickstart contracts/ scripts/levels.py evidence/ tasks validation-log
sim/policy/expectimax2.mjs    EXPECTIMAX2_V5, V5_OPTS, expectimax2v5 (only if v5 passes)
sim/gauntlet.mjs              registerPlayerPolicy(expectimax2v5)
sim/test/v5_registration.test.mjs   NEW
```

## Risks

- **Uneven steps:** a team's one-level step may differ from its step for a half level. The rule uses the one-level step, as
  specified, and the report shows the rates.
- **The cached 047 panel ran under 047's code.** 049's base matched 047 seed by seed, and v5's identity check ties the new name to
  the candidate under today's code.
