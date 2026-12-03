# Feature Specification: Exact trainer-AI speedups (constants hoisted, per-decision battler reads)

**Feature Branch**: `039-exact-ai-speedups`

**Created**: 2026-12-03

**Status**: Draft

**Input**: User description: "Exact speedups, round four, part two (owner 2026-12-02: split as recommended; 038 = the battle player,
merged at ddc1e5f with v4 1.13x; 039 = the trainer AI's D and H). From the v4 profile of 2026-12-02 (038's
evidence/profile-REPORT5.md): D, Constants.get is 4.6% self, almost all through the per-module K() helpers; the largest callers are
the calcdamage switch's case labels (mv(), 1.2%), the adapter's battlerAbility (0.8%), cmds/battler's battlerSpeed and
LoadBattlerAbility (0.5%), moveType (0.2%), createAdapter (0.2%) and checkInvalidMoves (0.1%). Resolve those names once per
constants table. H, the adapter's per-battler reads recomputed many times per decision on an unchanging state: moveEffectsMask
1.8% self, battlerAbility 1.1%; memoise per decision with the 015-017 lifecycle (beginDecision drops it, the freeze guard, the
PLATSIM_AI_CHECK control mode recomputes every hit). Exact: v1, v2, v4 and the live decomp-ai opponent byte-identical (replay
fixture: digests, choices, per-decision draw counts); the AI golden fixtures pass. The 038 rule carries over: an item under 1% on
its own is reverted; interleaved A/B pairs are the figure of record. Success: v4 single process at least 1.03x the same-session
main, pool not slower; Node suite and full pytest before the merge."

## Context

Feature 038 (merged 2026-12-02 at ddc1e5f) made the battle player's own search 1.13× faster. The trainer AI it predicts with is
now the larger share of the remaining time: in the v4 profile, AI prediction is 31.8% of all time. Two waste items in the AI remain
from that profile:

| Measure (v4 profile, 2026-12-02, fixed set, Shift) | Value |
|---|---|
| Looking up a game constant by name (`Constants.get`) | 4.6% self. It is one map read per call, but the same names are read hundreds of thousands of times: the AI damage routine resolves a dozen move names for every call just to choose a case; the AI's ability check resolves seven names each time. |
| The trainer AI's per-battler status reads (`moveEffectsMask`, `battlerAbility`) | 1.8% and 1.1% self. Each rebuilds a bit mask from the engine's volatile effects on every read, though the state the AI reads does not change during a decision. |

Both are waste:
- A constant's value never changes once the game's headers are loaded.
- A battler's effects and ability do not change while the AI scores moves on one state.

This feature removes that waste and nothing else. It is an exact speedup under constitution Principle VI.

## Clarifications

### Session 2026-12-03

- The clarify scan found no critical ambiguity, so no question was asked. Scope (the profile's hot callers only), the exactness
  checks (replay, golden fixtures, the 015 to 017 control mode) and the keep-or-revert rule (038's clarification, 1% on an
  interleaved A/B) are carried over from decisions already on record.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The trainer AI resolves its hot constant names once (Priority: P1)

A user runs an optimization or a gauntlet. Where the trainer AI's hot routines compare against named game constants, the names are
resolved once per constants table and then read as fields. Those routines are:
- the damage routine's move switch and its type constants;
- the ability check;
- the speed and ability loads of the battler commands;
- the move-type routine;
- the adapter's setup;
- the invalid-move check.

Every value is the same as the name lookup gives.

**Why this priority**: it is the larger item, and exact by construction: the values come from the same constants table.

**Independent Test**: replay the fixed set with only this change and compare with the fixture. A test resolves every hoisted name
both ways and compares them.

**Acceptance Scenarios**:

1. **Given** the replay fixture (v1, v2, v4 and the live opponent's draws), **When** the gauntlets run, **Then** everything matches.
2. **Given** every hoisted record, **When** each field is compared with `Constants.get` of its name, **Then** all are equal. A record
   with a deliberately wrong field is detected (positive control).
3. **Given** a second constants table (the cold instance the 015 test builds), **When** the AI runs on it, **Then** the hoisted values
   are that table's own. A record is never reused across tables.
4. **Given** the AI golden fixtures, **When** they run, **Then** they pass unchanged.

---

### User Story 2 - The trainer AI reads each battler's effects and ability once per decision (Priority: P1)

Within one decision of the trainer AI on one state, a battler's move-effects mask and effective ability are computed once and reused,
in the same per-decision cache that already holds the damage inputs (features 015 to 017). The cache is dropped at the start of
every decision. Under the freeze guard nothing can write into it, and under the control mode every reuse is recomputed and
compared.

**Why this priority**: it is the second item; exact because the AI reads but never writes battle state during a decision.

**Independent Test**: replay with this change; the fixture matches. The control mode on one battle per policy reports 0
differences and a nonzero count of checks. A corrupted memo entry is reported.

**Acceptance Scenarios**:

1. **Given** the replay fixture, **When** the gauntlets run, **Then** everything matches.
2. **Given** `PLATSIM_AI_CHECK=1` on one battle per policy (the default Node suite) and on the full fixed set (once, recorded),
   **When** every memo hit is recomputed, **Then** there are 0 mismatches.
3. **Given** a battle where a battler's effects change between two decisions (Leech Seed, Ingrain, Gastro Acid), **When** the AI
   decides, **Then** it reads the new state. `beginDecision` dropped the memo.
4. **Given** a memo entry corrupted through a test hook, **When** the control mode is on, **Then** it is reported, and it is ignored
   when the control mode is off.

---

### User Story 3 - The speedup is measured and recorded (Priority: P2)

The owner reads how much faster the player is, as in 038:
- interleaved pairs against `main`'s code for v4 in a single process;
- v2 single process;
- the 16-worker pool;
- the Shift profile harness.

Each story's own gain comes from an interleaved A/B against the code before it.

**Acceptance Scenarios**:

1. **Given** each story's commit, **When** it is measured in five interleaved pairs against the code before it, **Then** the median
   ratio is recorded; under 1.01, the story is reverted.
2. **Given** the final code, **When** it is measured against `main`'s code, **Then** the ratios and digests are in the validation
   log, README and FUTURE-FEATURES.

### Edge Cases

- **An unknown constant name**: today it throws when the name is read. A hoisted record resolves its names when first built, so an
  unknown name throws earlier, at the routine's first call. The names are fixed in code and every one exists (the test resolves
  them all), so no run changes.
- **The live opponent AI's adapter**, which lives for the whole battle: its memo is dropped at every `beginDecision`, as its damage
  inputs are today.
- **Shadow adapters made for one hypothetical state**: one decision each. The memo lives and dies with the adapter.
- **A read of an empty battler slot** (2 and 3 in singles): today it returns 0. It is memoised the same way or not at all.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: v1, v2 and v4, and the live `decomp-ai` opponent, MUST make byte-identical decisions: the replay fixture passes
  unchanged after every commit, and the AI golden and determinism tests pass. Nothing under `pokemon-showdown/` changes.
- **FR-002**: The hot constant reads (User Story 1) MUST come from records resolved once per constants table, with values equal to
  `Constants.get` of the same names.
- **FR-003**: The adapter MUST memoise `moveEffectsMask(b)` and `battlerAbility(b)` per decision and per battler. The memo:
  - is dropped by `beginDecision`;
  - holds numbers only, so nothing can be written into an entry;
  - is recomputed and compared on every hit under `PLATSIM_AI_CHECK=1` (`CHECK_STATS`), with a corruption positive control.
- **FR-004**: Each story MUST be its own commit with its own interleaved A/B measurement. A story under a 1.01 median ratio is reverted
  (the 038 clarification carried over) and recorded.
- **FR-005**: Measurement as in 038's T014 (interleaved against `main`'s code: v4 five pairs, v2, the pool, Shift; the control
  mode on the full set).
- **FR-006**: The merge rule: the Node suite and the full pytest suite (which contains the fast mode).
- **FR-007**: The README and FUTURE-FEATURES section 7 MUST record each item's gain.

### Key Entities

- **Hoisted constants record**: per module and per constants table, the names a hot routine compares against, as fields.
- **Battler read memo**: per adapter decision, the mask and the ability per battler id.

## Success Criteria *(mandatory)*

- **SC-001**: The replay fixture passes unchanged after every commit.
- **SC-002**: The control mode reports 0 mismatches on the full fixed set, and the record test reports 0 differences.
- **SC-003**: v4 single process is at least 1.03× the same-session `main` figure (median of five interleaved pairs), and the pool is not
  slower. The profile bounds the two items at about 2.5% (D's hot callers) plus 2 to 3% (H), so 1.03× is the realistic bar.
- **SC-004**: The Node suite and the full pytest suite pass.

## Assumptions

- The process has one constants table in practice (`loadConstants` caches it). Records are still keyed by table, so tests that
  build a second table stay correct.
- D covers only the callers the profile shows as hot. The other ~250 `K()` sites cost under 0.1% each and stay as they are, because
  touching them adds risk for no measurable gain.
- The status-move work and the v4 retune follow, in the owner's order.
