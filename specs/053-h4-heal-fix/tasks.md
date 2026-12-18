---
description: "Task list for 053, fix H = 4's heal loss"
---

# Tasks: 053, fix H = 4's heal loss

**Input**: `specs/053-h4-heal-fix/` (spec.md, plan.md, research.md, data-model.md, contracts/report.md, quickstart.md)

**Tests**: requested by the spec as positive controls (FR-001, FR-003, SC-002) and by the clarified grid rule (FR-005).

**Two phases with a stop (FR-012)**: Phase 3 (US1) ended at T009; the owner approved the race-capped horizon with a grid on
2026-12-18, and Phases 4 to 6 below are filled in for it (analyze rerun on the changed tasks: one stale line, this one, fixed).

**Every run and suite goes alone (FR-010)**: `pgrep -a -x node; pgrep -a pytest` empty first; no edits to `sim/` or tracked docs
while it runs; gating commands are never piped.

## Phase 1: Setup

- [X] T001 Create `runs/053-evidence/diag/` and `specs/053-h4-heal-fix/evidence/`; confirm `pgrep -a -x node; pgrep -a pytest`
  is empty and both cached heal sides exist (quickstart prerequisites); confirm their `sim_code_hash` equals the current pool hash

## Phase 2: Foundational

- [X] T002 Write the request file for heal's R0 gauntlets (team requests, 2,000 seeds from `derive_seed("v5-r0|heal", i, 0)`,
  opponent) to `runs/053-evidence/diag/heal_reqs.json`, as 051's `prep.py`, inside `specs/053-h4-heal-fix/scripts/diag053.py`
  (mode `prep`)

## Phase 3: User Story 1 - why H = 4 loses on heal (P1) 🎯 MVP

**Goal**: the diagnosis report (contracts/report.md, sections 1 to 6).
**Independent test**: replay clears equal the cached sides 2000/2000 for both players; pairing passes its planted-difference check.

- [X] T003 [US1] Write `specs/053-h4-heal-fix/scripts/diag053.mjs` mode `replay <player> <g0> <g1> <out>`: wrap
  `PLAYER_POLICIES` for `expectimax2-v5` or `expectimax2-v4?kPly2=2&hitClear=1&horizon=4`, run `runGauntlet` per gauntlet with
  `log: 'full'`, write one JSON line per decision with the data-model fields (`player, g, battle, trainer, turn, me, foe, choice,
  kind, move, failed, missed`) and one line per gauntlet with `cleared` and `lost_at`; `failed` from `-fail`/`-immune` right after
  the move (051's definition, so counts match the sides' `failed`), `missed` from `-miss`
- [X] T004 [US1] Add mode `replay` to `specs/053-h4-heal-fix/scripts/diag053.py`: run T003 for both players in 16 parallel
  workers over gauntlets 0..1999 into `runs/053-evidence/diag/`, outputs to the scratchpad, waited on in the background
- [X] T005 [US1] Add to `diag053.py` a pure `first_divergence(a, b)` over two per-battle decision lists, and
  `tests/unit/test_diag053_pairing.py`: identical lists give none; a planted change at index k gives k; a shorter list gives its
  end
- [X] T006 [US1] Run the replay (T004); then `diag053.py report` checks identity of `cleared` against both cached sides
  (stop on the first mismatch) and writes sections 1 to 4 of `runs/053-evidence/diag.md/json` (discordant counts, first
  divergences by trainer × actives × kind pair for `v5only` and `h4only`, kind totals in lost battles, failed moves by id)
- [X] T007 [US1] Add mode `breakdown <g> <trainer> <turn>` to `diag053.mjs`: at that position score every root option under
  `V5_OPTS` and under `{...V5_OPTS, horizon: 4}`, and per opponent reply print the leaf value at H = 1 and H = 4 with the
  residual credit of each horizon step (as 051's `brk.mjs`)
- [X] T008 [US1] Run T007 on at least three positions of the leading kind from T006; write section 5 and a proposed fix
  (section 6) into `diag.md`; record R4's proposal in `specs/053-h4-heal-fix/research.md`; copy the report to `evidence/`;
  commit and push
- [X] T009 [US1] **STOP (FR-012)**: show the owner the diagnosis and the proposed fix; wait for approval or direction. The proposal must respect FR-004 (one key on top of H = 4; not 048's two-sided
  horizon; not a `wFR` or `matchW` weight). Then
  update tasks.md Phases 4 to 6 with the approved fix's files and rerun analyze on the changed tasks

## Phase 4: User Story 2 - a fixed H = 4 on all eight teams (P1) — approved 2026-12-18 (`hzCap`, grid k = 0, 1, 2)

**Goal**: the panel report and verdict. **Independent test**: with the key off, reruns equal the cached sides (SC-002).

- [ ] T010 [US2] Write the Node test first, `sim/test/hzcap_key.test.mjs`: `hzCap` parses through `CANDIDATE_KEYS` for 0, 1, 2
  only; it is absent from V1/V2/V4/V5 option objects; H = 4 without it plays two heal R0 gauntlets exactly as before (identity) and
  `hzCap=0` plays differently on at least one (control); at diag.md's T1 position (heal R0 gauntlet 0, Cynthia turn 1,
  H = 4's play) `hzCap=0` scores Leech Seed below Grass Knot and H = 4 without it does not
- [ ] T011 [US2] Implement `hzCap` in `sim/gauntlet.mjs` (`CANDIDATE_KEYS`: `/^[012]$/`) and `sim/policy/expectimax2.mjs`
  (`rollHorizon`: with `opts.hzCap` set, steps = min(H, max(1, floor(t) + k)), t = min over the two actives of target HP ÷ the
  attacker's best expected damage × accuracy, Infinity if neither can damage; no attack applied inside the horizon), off by
  default; `node --test sim/test/hzcap_key.test.mjs` passes
- [ ] T012 [US2] Write `specs/053-h4-heal-fix/scripts/fix053.py` from 052's `rev052.py`: mode `identity` reruns v5, the
  reference and H = 4 on the teams compared and requires equality with the cached sides; modes `grid` and `panel`; reuses
  `verdict()`, `team_fails()`, `overall()`; the report gives per team the clear rates, levels with 95% intervals against both bases, the stall gap, check's change,
  the no-progress and failed-move counts and gauntlets per second (FR-007), plus an H = 4 column and lines comparing heal's change with H = 4's −0.552 and stall's with +2.75 (SC-004)
- [ ] T013 [US2] Write `tests/unit/test_fix053_pick.py` and the pure `pick(grid)` in `fix053.py`: "among values with heal change
  against v5 above −0.5 of a level, the largest stall gain against v5; if none clears −0.5, the best heal change"; cases for
  both branches and a tie
- [ ] T014 [US2] Run `fix053.py identity` alone: v5 and the reference on all eight teams and H = 4 on all eight (24 sides, about
  3 minutes each) under the new code hash, each equal to its cached side gauntlet for gauntlet; stop on any mismatch
- [ ] T015 [US2] Run `fix053.py grid`: `...horizon=4&hzCap=k` for k = 0, 1, 2 on stall and heal, 2,000 each, against v5; pick by T013
- [ ] T016 [US2] Run `fix053.py panel` for the chosen candidate on all eight teams; write `runs/053-evidence/panel.md/json`;
  copy to `evidence/`

## Phase 5: User Story 3 - record for the owner (P2)

- [ ] T017 [US3] Write `specs/053-h4-heal-fix/validation-log.md`: diagnosis, fix, identity, grid, panel, verdict, speed; no
  player is registered and no default changes (FR-009)
- [ ] T018 [P] [US3] Update `README.md`, `docs/v4-retune-research.md` (item 11), `docs/FUTURE-FEATURES.md`, `RUN-STATE.md`

## Phase 6: Polish and gates

- [ ] T019 Node suite alone (`node --test sim/test/`, unpiped, output to `evidence/node053_gate.txt`)
- [ ] T020 Full pytest alone (unpiped, output to `evidence/pytest053_gate.txt`); then merge to `main` and push

## Dependencies

- T001 → T002 → T003 → T004; T005 independent of T003/T004; T006 needs T004 and T005; T007 → T008 → T009.
- Nothing in Phases 4 to 6 starts before T009's approval. T010 → T011 → T012/T013 → T014 → T015 → T016 → T017/T018 → T019 → T020.

## Parallel opportunities

- T005 alongside T003. T013 alongside T012. T018 alongside T017.

## Implementation strategy

MVP is US1 (the diagnosis), which ends at the owner's stop. US2 and US3 follow only after approval.
