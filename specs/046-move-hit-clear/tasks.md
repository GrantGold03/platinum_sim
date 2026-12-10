# Tasks: The player's model clears the move-hit record after every action (046, v5 retune R1)

**Input**: `specs/046-move-hit-clear/` (spec with clarifications Q1 to Q3, plan, research R1 to R6, data-model,
contracts/hit-clear-knob.md, quickstart)

**Tests**: requested by the spec (SC-001 and SC-002 are tests; SC-003 to SC-005 are measurements).

**Working rules**:
- Run measurements and suites alone: `pgrep -a -x node; pgrep -a pytest` must be empty first.
- Never edit `sim/`, `src/` or tracked docs while a run or suite is going; draft changes in the scratchpad.
- Read times from `date`, in US Eastern. Never pipe a gating command into `tail` or `head`.
- Wait on a background job by running the job itself in the background; never poll.
- Stage only the files meant (never `.claude/scheduled_tasks.lock`, `held_items.md`, or the owner's untracked `.specify/` and
  `.claude/skills/speckit-assess-*` files). Push every commit that touches code, with the attribution line on every commit.
- The R0 caches in `runs/v5-r0/sides/` must not be overwritten (plan, Risks).

## Phase 1: Setup

- [X] T001 Start `specs/046-move-hit-clear/validation-log.md`: the branch base (`main` a7c6df1), the `main` sim_code_hash
      (sha256:7466511727d3..., R0's), and the decomp reading of research R1 with line numbers.
- [X] T002 Write `specs/046-move-hit-clear/scripts/acceptance.py` (research R5). It imports `research/v5-retune/r0_baseline.py`,
      sets its `SIDES` to `runs/046-evidence/sides/` before any run, and has three modes:
      - `identity`: v4 on b2 and stall, 200 gauntlets each. Compare per gauntlet with the first 200 entries of
        `runs/v5-r0/sides/<team>__expectimax2-v4__2000.json` (same seeds): `first_seeds` must be equal (the pairing control) and
        `cleared` must be equal (0 discordant pairs). The replay and determinism digests (T006) are the byte-level evidence;
        this check is the gauntlet-level one;
      - `panel`: the reference `expectimax2-v4?kPly2=2` and the candidate `expectimax2-v4?kPly2=2&hitClear=1` on the eight panel
        teams, 2,000 each;
      - `report`: pairs, p, stall gap per arm, speed and failed moves, written to `runs/046-evidence/report.{json,md}`.
      Check `assert_idle` first.

## Phase 2: Foundational

- [X] T003 Add the candidate key `hitClear` (values `0`/`1`, like the boolean keys) to `CANDIDATE_KEYS` in `sim/gauntlet.mjs`
      (contract).

## Phase 3: User Story 1 - The player foresees the trainer AI with the record the game holds (P1)

**Independent test**: `sim/test/hit_clear.test.mjs` passes with the knob on and off.

- [X] T004 [US1] Write `sim/test/hit_clear.test.mjs` (research R4) before the change, with the thirteen cases. Each case seeds
      `S.moveHit[1]` (the positive control) and asserts the knob-off arm keeps it. Run it: the knob-on assertions fail (red).
- [X] T005 [US1] In `sim/policy/expectimax2.mjs` `resolveTurn`'s mover loop: when `X.opts.hitClear === true`, for each branch entering
      `doMove` with the mover's active alive, set `moveHit[side] = 0` on every returned branch (research R2). Add a comment citing
      `battle_controller_player.c:3962-3986` (MoveEnd → ClearFlags) and `:4389`. Add `hitClear` to the header's knob list ("off in
      v1/v2/v4; part of v5"). Run `hit_clear.test.mjs` (green) and `flinch.test.mjs`.

## Phase 4: User Story 2 - v4 and every recorded result stay reproducible (P1)

**Independent test**: the Node suite with unchanged digests; the identity check.

- [X] T006 [US2] Run the Node suite inside `sim/` alone (`(cd sim && npm test)`). Expect 535 + the new tests pass, with the replay and
      determinism digests unchanged. Log the counts.
- [ ] T007 [US2] Commit `feat(046): hitClear knob (off in v4) and tests`; push. Then run `acceptance.py identity` alone (SC-002) and
      log it.

## Phase 5: User Story 3 - The fix is measured on the R0 panel (P2)

**Independent test**: the report exists with eight rows per arm.

- [ ] T008 [US3] Run `acceptance.py panel` alone in the background (16 sides, about 50 minutes), then `acceptance.py report`. Copy the
      report to `specs/046-move-hit-clear/evidence/`.
- [ ] T009 [US3] Record SC-003 to SC-005 in the validation log: per-team results, the stall gap per arm, speed. If any team shows a
      supported loss (p < 0.05 against the candidate), diagnose it from the decision counts and record it as FR-009 requires
      (validation log, then README Known limitations in T010).

## Phase 6: Polish

- [ ] T010 [P] README: in the player section, name `hitClear` (what it fixes; measured; off in v4; to be part of v5) with the panel
      result; add the candidate key to the key list; add a Known-limitations line if T009 found a loss. `docs/ARCHITECTURE.md`: a 046
      row.
- [ ] T011 [P] FUTURE-FEATURES (R1 done, next R2) and `docs/v4-retune-research.md` §7 (R1 result); RUN-STATE START HERE.
- [ ] T012 Gates, alone: the Node suite inside `sim/`, then the full pytest (about 2 h, in the background). Log both with exit codes;
      update the README's gate counts. Check that `git diff main --stat` shows only the planned files. Commit and push; merge to `main`
      (merge rule: SC-001 to SC-006 met, with FR-009 applied if a loss was found); push `main`.

## Dependencies

T001 and T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009 → T010 and T011 → T012. US2's identity check (T007) needs US1's code.
US3 needs US1 and US2.

## Parallel opportunities

T010 and T011 are doc-only and independent of each other. Everything else is sequential: one machine, measurements alone.

## Implementation strategy

MVP = US1 + US2 (the knob, tests, identity). US3 is the measurement that records its effect. The feature merges with the knob off;
v5 turns it on later.
