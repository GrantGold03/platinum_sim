# Tasks: The player's position score sees the residual effects past its two-turn look-ahead (047, v5 retune R2)

**Input**: `specs/047-leaf-horizon/` (spec with clarifications Q1 and Q2, plan, research R1 to R6, data-model,
contracts/horizon-knob.md, quickstart)

**Tests**: requested by the spec (SC-001 and SC-002 are tests; SC-003 to SC-006 are measurements).

**Working rules**: as in 046. Measurements and suites run alone (`pgrep -a -x node; pgrep -a pytest` empty first). No edits to
`sim/`, `src/` or tracked docs during a run. Times from `date`, in Eastern. Never pipe a gating command into head or tail. Wait on
background jobs by running them in the background. Stage only the files meant; push every code commit. Never overwrite the
`runs/v5-r0/` or `runs/046-evidence/` caches.

## Phase 1: Setup

- [X] T001 Start `specs/047-leaf-horizon/validation-log.md`: the branch base (`main` cd4ed26), `main`'s sim_code_hash
      (sha256:9bddfca579445e0e..., 046's), and research R1's reading of `endOfTurn` (no randomness, the steps covered).
- [X] T002 Write `specs/047-leaf-horizon/scripts/acceptance.py` (research R5), with the modes `identity`, `grid`, `choose`,
      `panel --h N` and `report`. Caches go in `runs/047-evidence/sides/`. The rule in `choose` is FR-006 exactly: no supported loss
      on stall, heal or rain; the highest stall + heal sum; ties within 0.5 points go to the smaller H; if every value loses, H = 0.

## Phase 2: Foundational

- [X] T003 Add the candidate key `horizon` (`^\d$`, 0 to 8) to `CANDIDATE_KEYS` in `sim/gauntlet.mjs` (contract).

## Phase 3: User Story 1 - The position score counts the residual effects (P1)

- [X] T004 [US1] Write `sim/test/leaf_horizon.test.mjs` (research R4, nine groups of cases) before the change. Run it: red.
- [X] T005 [US1] In `sim/policy/expectimax2.mjs` `leafValue`: when `(X.opts.horizon ?? 0) > 0` and not `terminal(S)`, clone `S`, apply
      `endOfTurn` up to H times (stopping at a terminal state), and score the copy with the unchanged code. Comment citing research R1
      and the decomp lines of `endOfTurn`'s steps. Add `horizon` to the header's knob list. Run the new test (green).

## Phase 4: H = 0 reproducible (US1, SC-002), then the grid (User Story 2)

- [X] T006 [US1] Run the Node suite inside `sim/` alone. Expect 550 plus the new tests to pass, with the digests unchanged. Log it.
      Commit `feat(047): horizon knob (0 in v4) and tests`; push.
- [X] T007 [US1] `acceptance.py identity` alone (SC-002); log it.
- [X] T008 [US2] `acceptance.py grid` alone in the background (15 sides). Then `choose`; log the grid table, the failed-move
      counts, speed and the chosen H with its reason (SC-003).

## Phase 5: User Story 3 - The chosen horizon on the whole panel (P1)

- [X] T009 [US3] `acceptance.py panel --h <chosen>` alone in the background (24 sides), then `report`. Copy the evidence to
      `specs/047-leaf-horizon/evidence/`.
- [X] T010 [US3] Log SC-004 (stall), SC-005 (the panel, rain, B2 switches, the v5 verdict under the decided rule) and SC-006
      (speed). If the verdict fails, name the teams and what R3 must address.

## Phase 6: Polish

- [X] T011 [P] README: the player paragraph (the horizon, the chosen H, its effect and cost); the "does not model" list; the v5
      retune lines; Known limitations if needed. `docs/ARCHITECTURE.md`: the player row.
- [X] T012 [P] FUTURE-FEATURES (R2 done; next: v5 registration if the verdict passes, else R3); `docs/v4-retune-research.md` §7 (R2
      result); RUN-STATE START HERE.
- [X] T013 Gates alone: Node inside `sim/`, then the full pytest in the background. Log both with exit codes; update the README gate
      counts. Check that `git diff main --stat` shows only the planned files. Commit and push; merge to `main` (merge rule: SC-001 to
      SC-007 met; the knob is off in v4, so the merge does not depend on the v5 verdict); push `main`.

## Dependencies

T001, T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009 → T010 → T011 and T012 → T013.

## Parallel opportunities

T011 and T012 only (docs). Everything else is sequential on one machine.

## Implementation strategy

MVP = US1 (the knob, tests and identity). US2 and US3 are the measurements that decide H and the v5 verdict. The feature merges with
the knob at 0 in v4.
