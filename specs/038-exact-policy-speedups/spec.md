# Feature Specification: Exact battle-player speedups (merge pre-key, damage-outcome memo, damage-table key)

**Feature Branch**: `038-exact-policy-speedups`

**Created**: 2026-12-02

**Status**: Draft

**Input**: User description: "Exact speedups, round four, part one (owner 2026-12-02: speedups, then the status-move work, then the v4 retune;
split as recommended: 038 = the battle player's F, E and I; 039 = the trainer AI's D and H). From the v4 profile of 2026-12-02
(runs/038-evidence/prof5/REPORT5.md, copied to evidence/profile-REPORT5.md; main ede7791, single process, fixed set, Shift): 1.9363
gauntlets/s, 5.375 ms per decision. F: resolveTurn's end-state merge computes the full signature (4.3% self, 3.4% from the merge)
for every live branch; only 7.1% of branches share a cheap pre-key (turn, both actives' index, HP, status) with another branch of the
same call; bucket by pre-key and compute the full signature only inside a bucket with more than one branch, keeping the merge's
order. E: damageOutcomes (3.9% self) repeats 55% of its calls within a decision on (damage-table entry, target HP, target max HP,
effect, berry); memoise per decision. I: damageTable (2.7% self) builds a ~100-character string key on every lookup, hits included;
a cheaper key with the same distinctions. Exact: expectimax2-v1, -v2 and -v4 make byte-identical decisions (the replay fixture
sim/test/replay_prof_a.json: digests, every choice, every per-decision draw count); each speedup its own commit with its own
measurement; a control mode that checks each memo against the uncached computation. Success: single-process gauntlets/s on the fixed
set at least 1.05x the same-session main figure for v4, pool faster, digests identical; Node suite, fast mode and the full pytest
before the merge. Out of scope: D and H (039), the Showdown engine, gc, Shift scoring, any decision change."

## Context

The owner decided the order on 2026-12-02: the speedups, then the status-move work, then the v4 retune. The retune's ladder is the
next long run, and these speedups make it cheaper.

The profile of 2026-12-02 is the first one of `expectimax2-v4`; November's profiled v2. It is in `evidence/profile-REPORT5.md`. On
the fixed set (single process, Shift) it measured:

| Measure | Value |
|---|---|
| Throughput | 1.9363 gauntlets/s, 5.375 ms per decision |
| Merge signature in `resolveTurn` | 3.4% of time; 681,046 live branches in 183,585 calls; only 48,447 (7.1%) share a cheap pre-key with another branch of the same call |
| `damageOutcomes` | 3.9% self; 396,500 calls, 219,469 (55%) repeat within a decision on the same inputs |
| `damageTable`'s memo key | 2.7% self, mostly building a ~100-character string on every lookup, including hits |

All three are waste:
- Branches that differ in a cheap pre-key can never have equal full signatures.
- A damage-outcome list depends only on its inputs.
- The damage table's key can make the same distinctions without a long string.

This feature removes that waste and nothing else. It is an exact speedup under constitution Principle VI: the three player versions
are improved in place, and the replay test proves their decisions did not change. The trainer-AI items D and H are feature 039.

## Clarifications

### Session 2026-12-02

- Q: If one of the three speedups saves nothing measurable, should it stay in or be reverted? → A: It is reverted when its own
  commit's single-process v4 measurement gains less than 1%, about the benchmark's run-to-run noise. Added complexity must be
  justified (constitution Principle V).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The turn merge computes full signatures only where they can match (Priority: P1)

A user runs an optimization or a gauntlet. When the player merges identical end states of a hypothetical turn, it first groups the
branches by a cheap key: the turn, and each side's active index, HP and status. It builds the full state signature only for branches
that share that key with another branch. The merged result (which branches merge, their summed weights, and their order) is the same
as today's.

**Why this priority**: it is the largest of the three items, and exact by construction: equal full signatures imply equal pre-keys.

**Independent Test**: replay the fixed set with only this change and compare with the fixture. A control mode runs the old merge
beside the new one on every call and reports any difference.

**Acceptance Scenarios**:

1. **Given** the replay fixture (v1, v2, v4: digests, every choice, every per-decision draw count), **When** the 40 gauntlets per
   policy run with this change, **Then** everything matches.
2. **Given** the control mode on the fixed set, **When** every merge is computed both ways, **Then** there are 0 differences in the
   branch list, the weights (exact equality) and the order.
3. **Given** a constructed turn whose branches have equal pre-keys but different full signatures (for example a different benched
   Pokemon's HP), **When** merged, **Then** they stay separate. Branches with equal full signatures merge, keeping the first one's
   position.

---

### User Story 2 - Damage outcomes are computed once per decision for the same inputs (Priority: P1)

When the player needs the damage-outcome list (KO chance and damage buckets) for a damage-table entry against a target with a given
HP, it reuses the list computed earlier in the same decision for the same inputs: the table entry, the target's HP and maximum HP,
the move's effect, and whether a resist berry halves the hit. The list is never shared across decisions, and callers never modify
it.

**Why this priority**: 55% of the calls repeat. It is exact because the list is a pure function of those inputs.

**Independent Test**: replay with this change; the fixture matches. A control mode recomputes every reused list and compares it. A
freeze guard proves no caller writes into a reused list.

**Acceptance Scenarios**:

1. **Given** the replay fixture, **When** the gauntlets run, **Then** everything matches.
2. **Given** the control mode on the fixed set, **When** every reused list is compared with a fresh one, **Then** there are 0
   differences.
3. **Given** the reused lists frozen, **When** the replay and the player tests run, **Then** they pass.
4. **Given** two decisions, **When** the second runs, **Then** it uses no list from the first.
5. **Given** inputs that differ in any one of the key's parts, **When** the lists are looked up, **Then** they are different entries.
   Every input that changes the list is in the key: the multi-hit count via the effect; the resist berry, whose use is checked on
   the live target state and so goes in the key explicitly.

---

### User Story 3 - The damage table's memo key is cheap to build (Priority: P2)

The player's per-decision damage-table memo looks entries up by a key that makes exactly today's distinctions but is cheaper to
build than today's long string. The distinctions are:
- the attacker and target (side and index) and the move;
- both sides' five stat stages;
- both statuses;
- the attacker's low-HP state;
- both items;
- the target side's screens;
- the freshly-switched flags;
- the Metronome count when present.

**Why this priority**: the smallest item, but it runs on every damage lookup.

**Independent Test**: replay with this change; the fixture matches. A control mode builds both keys on every lookup and checks that
the new key maps one-to-one onto the old one within each decision.

**Acceptance Scenarios**:

1. **Given** the replay fixture, **When** the gauntlets run, **Then** everything matches.
2. **Given** the control mode on the fixed set, **When** both keys are built, **Then** within each decision equal new keys always
   come with equal old keys, and equal old keys with equal new keys.
3. **Given** a new key part added in future (as 034 and 035 added parts to the signature), **Then** the key's construction keeps
   one place where every part is listed, and the control test fails if a distinction is lost.

---

### User Story 4 - The speedup is measured and recorded (Priority: P2)

The owner reads how much faster the player is, before and after, as a single process and on the 16-worker pool, with each story's
contribution measured on its own commit.

**Why this priority**: Principle VI requires the run times of both versions in the validation log.

**Independent Test**: the benchmark tool on `main` and on the branch under identical conditions, alone, with the digests agreeing.

**Acceptance Scenarios**:

1. **Given** the fixed set as one process, **When** timed on `main` and after each story's commit, **Then** gauntlets/s and ms per
   decision for v4 are in the validation log, with the ratios. v2 is timed on `main` and on the final code.
2. **Given** the same set on the 16-worker pool, **When** timed on both sides, **Then** wall time and gauntlets/s are recorded, and
   the pool digest equals the single-process digest on each side.
3. **Given** the profile harness under Shift (as in the profile), **When** run before and after, **Then** the figures are recorded,
   because today's runs play Shift.

---

### Edge Cases

- **A turn with a single live branch**: no signature is needed at all; it is returned as is (same result as today).
- **Branches with weight 0**: dropped before merging, as today.
- **A pre-key bucket of two branches with different full signatures**: both kept, in their original order.
- **A damage table that is fixed damage** (Seismic Toss, Super Fang): the outcome depends on the target's HP. The HP is in the
  key, so it is memoised safely.
- **A resist berry used up between two lookups in one decision**: the berry flag is computed per call and is part of the key, so the
  lookup after it is used is a different entry.
- **The control modes** are opt-in (an environment variable, as `PLATSIM_AI_CHECK` since 015). The default Node suite runs each
  control on one battle per policy.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `expectimax2-v1`, `-v2` and `-v4` MUST make byte-identical decisions: the replay fixture (`sim/test/replay_prof_a.json`;
  digests, every player choice, every per-decision draw count) MUST pass after every commit, unchanged. The determinism and
  trainer-AI golden tests MUST pass. Nothing under `pokemon-showdown/` changes.
- **FR-002**: The end-state merge in `resolveTurn` MUST group live branches by a pre-key (the turn plus each side's active index,
  active HP and active status) and compute the full signature only for branches in a group of two or more. The output (branches,
  summed weights, order) MUST equal today's for every call.
- **FR-003**: `damageOutcomes` MUST reuse, within one decision, the list for equal (damage-table entry, target HP, target max HP,
  effect, berry flag). Reused lists MUST NOT be modified by callers (a freeze guard in the control mode) and MUST NOT outlive the
  decision.
- **FR-004**: The damage-table memo key MUST make exactly today's distinctions (User Story 3), built more cheaply than today's
  string, with every key part listed in one place.
- **FR-005**: Each of FR-002 to FR-004 MUST have a control mode that runs the old computation beside the new one and reports any
  difference. It is opt-in by environment variable, and one battle per policy runs it in the default Node suite.
- **FR-006**: Each story MUST be its own commit, with the single-process v4 benchmark figure recorded after it (attribution). A story
  whose own measurement gains less than 1% over the figure before it MUST be reverted (clarified 2026-12-02), and the revert and
  its figures recorded. Measure on the same session, alone, with at least three runs per side, because noise is about 1%.
- **FR-007**: Measurement MUST follow features 015 to 017:
  - the benchmark tool (`node sim/bench.mjs`) single process and `platsim bench --workers 16`, on `main` and the branch, alone, same
    session;
  - v4 and v2 recorded;
  - the profile harness under Shift before and after.
- **FR-008**: The merge rule is today's: the Node suite, the fast mode and the full pytest suite (the change alters
  `sim_code_hash`).
- **FR-009**: The README and FUTURE-FEATURES section 7 MUST record the measured gain per item and what remains (D and H for 039).

### Key Entities

- **Merge pre-key**: the turn plus each side's active index, HP and status. A cheap necessary condition for equal full signatures.
- **Damage-outcome memo**: per decision, from (table entry, target HP, target max HP, effect, berry flag) to the outcome list.
- **Damage-table key**: the per-decision memo key of the damage table, with today's distinctions.
- **Control mode**: an opt-in run that checks each new path against the old one on every use.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The replay fixture passes unchanged after every commit (digests, choices and draw counts for v1, v2 and v4).
- **SC-002**: The control modes report 0 differences on the fixed set for all three items.
- **SC-003**: Single-process v4 throughput on the fixed set is at least 1.05× the same-session `main` figure. The profile estimates 6
  to 9% for the three items together, so 1.05× leaves room for measurement noise. The pool is faster as well.
- **SC-004**: The Node suite, the fast mode and the full pytest suite pass. The full pytest wall time is recorded against 037's
  1 h 47 min.

## Assumptions

- The profile's shares hold on the benchmark tool's set, which plays Set style as recorded in the fixture. The profile used Shift,
  so both are measured (FR-007).
- The three items are independent, so each can be measured alone on its commit, in story order.
- D and H (the trainer AI) are feature 039. The Showdown engine (16.4%) and gc (4.6%) are not actionable.
- Evidence lives under `runs/038-evidence/` (local), with small copies under `specs/038-exact-policy-speedups/evidence/`.
