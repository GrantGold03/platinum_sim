# Tasks: Seeds-test timestamp flake

**Input**: Design documents from `specs/032-seeds-test-timestamp/` (spec, plan, research, data-model, quickstart)

**Tests**: this feature *is* a test change; the self-check (FR-005) is the requested test.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [X] T001 Record the pre-change baseline in `specs/032-seeds-test-timestamp/validation-log.md`: start time from `date`, `git rev-parse main`, `sim_code_hash()` and `platsim_code_hash()` on `main` (`uv run python -c "from platsim.version import sim_code_hash, platsim_code_hash; print(sim_code_hash(), platsim_code_hash())"`), and the Node suite count on the branch before any code change (its code is identical to `main`; 418 expected; run `cd sim && npm test` once, alone on the machine: `pgrep -a -x node` empty first)

## Phase 2: Foundational

None: the filter `stripTimestamps` already exists (`sim/gauntlet.mjs:112`) and is not changed.

## Phase 3: User Story 1 - The seed-determinism test passes whenever the seeds are deterministic (Priority: P1)

**Goal**: same-seed logs compared without the wall-clock `|t:|` lines; strength kept; a timing-free self-check added.

**Independent Test**: `cd sim && node --test test/seeds.test.mjs` passes, and the self-check fails against the old raw comparison (SC-001).

- [X] T002 [US1] In `sim/test/seeds.test.mjs`, import `stripTimestamps` from `../gauntlet.mjs` and change `play()` to return `log: stripTimestamps(battle.log).join('\n')` (research R3), so the same-seed equality, the different-seed `notEqual` control and the `|turn|` check all run on the stripped log (FR-001, FR-002, FR-003, FR-004); update the file's header comment to say timestamp lines are excluded and why; leave the "known vector and format" test and the `startingSeed` assertion unchanged
- [X] T003 [US1] In `sim/test/seeds.test.mjs`, add a test "timestamp lines are the only lines the comparison ignores" on fixed hand-made lines (research R4): log A and log B identical except `|t:|100` vs `|t:|101`, each also containing `|turn|1` and a line with `|t:|` not at its start (e.g. `|-message|see |t:|5`); assert the raw `join('\n')` of A and B differ, the stripped joins are equal, and `stripTimestamps(A)` deep-equals A filtered to the lines not starting with `|t:|`, in order, with the mid-line `|t:|` line present; and a log C with no `|t:|` lines comes back from `stripTimestamps` unchanged (spec edge case: the strip is a no-op) (FR-005; data-model "Stripped log" rule: "A line containing `|t:|` anywhere but its start is not a timestamp line and stays")
- [X] T004 [US1] SC-001 demonstration: copy the T003 test to the session scratchpad with its equality assertion applied to the raw joins (old comparison), run it with `node --test <scratchpad copy>` (imports pointed at the absolute `sim/` paths) and record the failure output; then run `cd sim && node --test test/seeds.test.mjs` and record every test in the file passing; both into `specs/032-seeds-test-timestamp/validation-log.md`
- [X] T005 [US1] Commit `sim/test/seeds.test.mjs` and the feature's docs on branch `032-seeds-test-timestamp` (attribution line per the session rule) and push

**Checkpoint**: User Story 1 complete and independently tested.

## Phase 4: Polish & Gates

- [ ] T006 Node suite five times in a row, alone on the machine: `cd sim && npm test`, each exit status 0, every test passing, count above the T001 baseline; record each run's start/end (from `date`) and counts in `specs/032-seeds-test-timestamp/validation-log.md` (SC-002); never pipe the command into `tail`/`head`
- [ ] T007 Fast pytest `uv run pytest -m "not battle_sim"` passes; record the summary line and times in `specs/032-seeds-test-timestamp/validation-log.md` (SC-003; with T006 this is the merge gate)
- [ ] T008 Scope and hashes: `git diff main --stat -- sim src pyproject.toml` lists only `sim/test/seeds.test.mjs`; `sim_code_hash()` and `platsim_code_hash()` on the branch equal the T001 values; record in `specs/032-seeds-test-timestamp/validation-log.md` (FR-006, SC-004)
- [ ] T009 Docs: on the feature branch, effective when it merges (FR-007): in `FUTURE-FEATURES.md` mark item 7 resolved by feature 032; in `RUN-STATE.md` add the 032 block to START HERE and drop "`seeds.test.mjs` can fail on a timestamp line (rerun)" from the standing traps; README test count updated if it changed (FR-007); state the new merge gate (supersedes feature 012 FR-007, owner 2026-11-30): Node suite plus fast pytest mode; Node suite plus full pytest when the change affects the battle worker (alters `sim_code_hash` or touches `src/platsim/sim/`) in the README testing section (around `README.md:884`, where the full run is called "the merge gate") and in `RUN-STATE.md` START HERE (FR-008)
- [ ] T010 Commit and push the gate evidence and docs; report to the owner for the merge decision (merge only on the owner's go)

## Dependencies & Execution Order

- T001 before any code change (baseline on `main`'s code).
- T002 → T003 → T004 → T005 (same file, sequential).
- T006, T007, T008 after T005; run one at a time (measurements alone). T009 after the gates; T010 last.

## Parallel Opportunities

None worth taking: one file, and the gates must run alone. T008's diff and hash checks are cheap and may run before T006.

## Implementation Strategy

Single story = MVP. Build T002 to T005, prove with T004, then gates T006 to T008, docs, and hand to the owner for merge.
