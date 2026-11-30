# Feature Specification: Seeds-test timestamp flake

**Feature Branch**: `032-seeds-test-timestamp`

**Created**: 2026-11-30

**Status**: Draft

**Input**: User description: "Seeds-test timestamp flake (FUTURE-FEATURES item 7). sim/test/seeds.test.mjs ("Showdown accepts a derived seed and replays identically") compares two replays' raw battle logs, which include Showdown's |t:|<Unix seconds> lines (wall clock, one per turn); when the two battles straddle a second boundary the logs differ and the test fails (seen 2026-10-31, 2026-11-23, 2026-11-24; a rerun passes). One story: the test compares logs with the timestamp lines removed, reusing the existing stripTimestamps from sim/gauntlet.mjs rather than a new filter. Keep the test's strength: the same-seed logs must still match line for line on everything else, the different-seed positive control must still differ after stripping, and the stripped log must still contain |turn|. Add a check that fails on the old comparison: two logs identical apart from different |t:| values compare equal after stripping, and the strip removes nothing else. Test-only: no change to sim/ engine code, src/, the player or any measurement; engine diff empty; code hashes affected only by the test file. Gates: Node suite green, run several times in a row to show the flake is gone (it cannot be forced by timing, so the added check is the evidence); the fast pytest mode suffices, since no Python or engine code changes. Out of scope: other tests' timestamp handling, Showdown's log format."

## Clarifications

### Session 2026-11-30

- Q: Must the full pytest suite pass before a merge (feature 012's FR-007: "The merge gate MUST stay: the full pytest suite plus the Node test suite, before any merge")? → A: No. The owner changed the rule: the merge gate is the Node suite plus the fast pytest mode (`-m "not battle_sim"`); the full suite is no longer required before a merge. Owner: "The point of the fast test is to avoid having to run the full suite. Forcing the full suite before a merge defeats that point." Applies from this feature on; supersedes 012 FR-007.
- Q: When is the full pytest suite still required? → A: Whenever a change affects the battle worker (owner: "The full suite should still run anytime a change affects the battle worker, so I am okay with the risk of skipping the full suite for small changes"). Objective test: the change alters `sim_code_hash` (any hashed file under `sim/`, i.e. outside `sim/test/` and `sim/spikes/`) or touches `src/platsim/sim/` (the Python side that starts and talks to the worker, `pool.py`). Then the merge gate is the Node suite plus the full pytest suite; otherwise the Node suite plus the fast mode. This feature changes neither, so the fast gate applies.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The seed-determinism test passes whenever the seeds are deterministic (Priority: P1)

The owner runs the Node suite as a merge gate on every feature. One test, "Showdown accepts a derived seed and replays identically", plays the same battle twice from one derived seed and requires the two battle logs to be identical. The logs carry wall-clock timestamp lines (one per turn, whole seconds). When the two replays fall on either side of a second boundary, those lines differ, and the test fails even though the seed plumbing is correct. This has happened three times (2026-10-31, 2026-11-23, 2026-11-24); each time a rerun passed, at the cost of time and doubt about the gate.

After this feature, the test ignores the timestamp lines and nothing else. It still catches what it exists to catch: a seed that does not reproduce the battle, or two different seeds that produce the same battle.

**Why this priority**: It is the only story. A gate that fails at random trains people to rerun failures instead of reading them.

**Independent Test**: Run the Node suite. The added self-check proves the comparison is immune to timestamp differences without relying on timing luck, and the existing assertions prove the test's strength is kept.

**Acceptance Scenarios**:

1. **Given** two replays from the same derived seed whose timestamp lines differ, **When** the test compares them, **Then** they compare equal, because every non-timestamp line matches line for line.
2. **Given** two hand-made logs identical apart from different timestamp values, **When** the timestamp lines are removed, **Then** the logs are equal; and the removal took out exactly the timestamp lines and no others (the line count drops by the number of timestamp lines, every remaining line is unchanged and in order). Under the old raw comparison these two logs differ, so the check fails against the old test.
3. **Given** replays from two different derived seeds, **When** the timestamp lines are removed from both, **Then** the logs still differ (the positive control survives the strip).
4. **Given** a replay, **When** its timestamp lines are removed, **Then** the remaining log still contains a turn marker, proving the battle progressed and the comparison is not over an empty log.
5. **Given** the derived seed, **When** the battle starts, **Then** the battle's starting seed equals the derived seed (existing assertion, kept).

### Edge Cases

- A log line that contains the text `|t:|` other than at the start of the line is not a timestamp line and must be kept (the strip matches the line prefix only).
- A replay with no timestamp lines (for example if a future Showdown stops writing them) still compares correctly; the strip is a no-op.
- The "known vector and format" test in the same file is unaffected.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The seed-determinism test MUST compare the two same-seed replays with the timestamp lines removed, and MUST require every other line to match, in order.
- **FR-002**: The removal MUST reuse the project's existing timestamp filter (the one the gauntlet already uses), not a second copy of the rule.
- **FR-003**: The different-seed positive control MUST compare the stripped logs and MUST still require them to differ.
- **FR-004**: The test MUST assert that the stripped log still contains a turn marker.
- **FR-005**: The test file MUST gain a self-check on fixed, hand-made log lines: two logs identical apart from their timestamp values compare equal after removal, the raw logs differ (so the check would fail with the old comparison), and the removal keeps every non-timestamp line unchanged and in order, including a line that contains `|t:|` other than at its start; and a log with no timestamp lines comes back unchanged.
- **FR-006**: The code change MUST be confined to the test file `sim/test/seeds.test.mjs`; documentation (this feature's docs, README, RUN-STATE, FUTURE-FEATURES) is exempt. No engine code under `sim/`, no code under `src/`, no player or measurement code changes; the engine diff is empty and both code hashes (`sim_code_hash`, `platsim_code_hash`) are unchanged, since `sim/test/` is outside the engine hash.
- **FR-007**: FUTURE-FEATURES item 7 and the RUN-STATE trap about this flake MUST be marked resolved on the feature branch, so the marks take effect when it merges.
- **FR-008**: The project's documentation of the merge gate (README testing section, RUN-STATE) MUST state the new rule (supersedes feature 012 FR-007): the Node suite plus the fast pytest mode before a merge; the Node suite plus the full pytest suite when the change affects the battle worker, i.e. it alters `sim_code_hash` or touches `src/platsim/sim/`.

### Key Entities

- **Battle log**: the ordered lines Showdown writes for a battle; timestamp lines start with `|t:|` and carry wall-clock seconds, all other lines are determined by the seed and the choices.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The added self-check fails when run against the old raw comparison and passes against the new one (shown once during implementation and recorded in the validation log).
- **SC-002**: The Node suite passes with every test green, five runs in a row, with the test count one or more higher than before (417 on `main` counted by `npm test`; recorded elsewhere as 418 because a bare `node --test` also counts the helper module `test/ai_fixtures.mjs`, see validation log T001).
- **SC-003**: The fast pytest mode (`-m "not battle_sim"`) passes; together with SC-002 this is the merge gate (Clarifications 2026-11-30).
- **SC-004**: `git diff main --stat` for code shows only `sim/test/seeds.test.mjs`; both code hashes equal `main`'s.

## Assumptions

- Timestamp lines are the only source of run-to-run difference in a same-seed log; checked 2026-11-30 on a 10-turn battle, whose only wall-clock content was 12 `|t:|<seconds>` lines.
- Five consecutive green Node runs are supporting evidence, not proof, because the flake depends on timing; the self-check (SC-001) is the proof.
- The full pytest suite is not this feature's merge gate: it changes neither `sim_code_hash` nor `src/platsim/sim/` (owner's rule, Clarifications 2026-11-30). The fast mode skips the 32 tests marked `battle_sim` (counted 2026-11-30), which start the battle worker; this feature changes nothing they exercise.
- Other tests that handle timestamp lines (the gauntlet's own strip, `tests/integration/test_final_levels.py`) are out of scope and unchanged.
