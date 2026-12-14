# Feature Specification: The v5 acceptance rule in levels, and registering expectimax2-v5 (050, v5 retune)

**Feature Branch**: `050-v5-register`

**Created**: 2026-12-14

**Status**: Draft

**Input**: owner, 2026-12-14, after 049: "lets proceed with the recommended progression, but .5 of a level instead of .25".
The progression: restate the acceptance rule in levels, register v5, then R3's do-nothing-moves fix.

## Overview

The optimizer's goal is each member's four moves, held item and ability. The level is the score that compares sets, and the owner
judges a level or two on the same moveset to be negligible.
- **The old rule.** v5's acceptance rule (owner, 2026-12-09) was "no statistically supported clear-rate loss on any R0 panel team".
  With 2,000 paired gauntlets that test catches changes far smaller than a level.
- **What it blocked.** The only thing keeping v5 from shipping is 047's b2thr loss: -2.3 points of clear rate (p 0.03).
  - On the B2 winner, one level lower costs about 14 to 17 points (0.94 to 0.77 to 0.80), so -2.3 points is about 0.15 of a level.
  - On b2thr itself, one level lower costs about 45 points (0.80 to 0.35, 500 runs, R0's calibration), so it is about 0.05 of a
    level.
  - (The 18-points-per-level figure in the request is the B2 winner's step, not b2thr's own. Both put the loss far below 0.5.)

**The restated rule (owner, 2026-12-14):**
- **No R0 panel team may lose more than 0.5 of a level** against the reference `expectimax2-v4?kPly2=2`;
- **and the stall gap** (the check team's clear rate minus the stall team's, the player-made gap between kinds of set) **must
  narrow**.

**This feature:**
- measures each panel team's clear rate per level, so that a change in clear rate converts to levels;
- re-judges v5 (the reference + 046's move-hit record + 047's one-turn horizon) on 047's panel results under the restated rule;
- if v5 passes, registers `expectimax2-v5` as a named player that plays exactly as the measured candidate;
- re-states the 046 to 049 verdicts in levels.

## Clarifications

### Session 2026-12-14

- Q: Does registering v5 also make it the default player? → A: no; a named player only, and v4 stays the default until the
  retune's adopt step (R5) (FR-006, Assumptions).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Each panel team's clear rate per level is measured (Priority: P1)

The owner can read any clear-rate change on a panel team as a fraction of a level.

**Why this priority**: the restated rule is in levels, and no conversion exists except the B2 winner's.

**Independent Test**: for each of the 8 panel teams, the reference player at the team's levels and with every member one level
lower, on the same 2,000 R0 seeds. The difference is the team's points per level.

**Acceptance Scenarios**:

1. **Given** a panel team, **When** it is played one level lower on every member, **Then** the report gives its clear rate at both
   levels, the points per level, and a 95% interval.
2. **Given** b2thr, **When** calibrated, **Then** its points per level is consistent with R0's 500-run calibration (0.80 to 0.35
   with v4), allowing for the reference player and the run count.

---

### User Story 2 - v5 is judged under the restated rule (Priority: P1)

The owner sees, for v5 = the reference + 046 + 047's H = 1, every team's change against the reference in levels, the stall gap, and
a pass or fail.

**Why this priority**: this decides whether v5 is registered.

**Independent Test**: 047's cached panel results (2,000 paired gauntlets per team), converted with US1's points per level.

**Acceptance Scenarios**:

1. **Given** 047's panel and the calibration, **When** judged, **Then** each team's change in levels is reported, and any team losing
   more than 0.5 of a level fails the rule.
2. **Given** the stall gap of the reference and of v5, **When** compared, **Then** the rule's second part passes only if v5's gap is
   smaller.
3. **Given** the verdict, **Then** the validation log states it with the numbers.

---

### User Story 3 - expectimax2-v5 is registered (Priority: P1)

If v5 passes, the owner can name `expectimax2-v5` as the player in any request, and it plays exactly as the candidate the panel
measured.

**Why this priority**: it makes the retuned player usable by name, and the do-nothing-moves fix builds on it.

**Independent Test**: `expectimax2-v5` against the candidate `expectimax2-v4?kPly2=2&hitClear=1&horizon=1` on R0 seeds: zero
discordant gauntlets. v4 and every existing name are unchanged.

**Acceptance Scenarios**:

1. **Given** the registered name, **When** it plays 200 R0 gauntlets on two panel teams, **Then** every result equals the
   candidate's.
2. **Given** v1, v2, v4 and greedy, **When** the suites run, **Then** every replay fixture and digest is unchanged.
3. **Given** v5 fails the rule, **Then** nothing is registered, and the log says why.

---

### User Story 4 - The earlier verdicts in levels (Priority: P2)

The owner sees 046 to 049's results restated in levels, to judge what the restated rule would have accepted.

**Why this priority**: it records how the rule change affects past decisions. It changes no code.

**Independent Test**: each feature's cached panel or grid results converted with US1's points per level.

**Acceptance Scenarios**:

1. **Given** 046's panel, 047's grid and panel, 048's grid and 049's grid, **When** converted, **Then** each team's change in levels
   is listed, with which settings would pass the restated rule.

---

### Edge Cases

- **A team that is not legal one level lower** (a move or evolution needs the current level): that team is calibrated one level
  higher instead (the reference at +1 level against its levels), and the log says so.
- **Uneven steps:** clear rate does not fall evenly with level (b2thr falls about 17 points for its first level and about 45 for
  its second). The conversion uses the one-level-down step, which is the relevant direction for losses. Gains use the same step and
  are labelled approximate.
- **Teams near a 100% clear rate** (the reference team, about 0.98) have small steps, so small rate changes there count for more of
  a level. That is intended: a level there really is worth few points.
- **Noise:** the rule uses the point estimate. The 95% interval of each change in levels is reported alongside it as information.
- **The stall gap's second part** compares clear rates (check minus stall), as decided on 2026-12-09. Its size in levels is
  reported too.
- **Identity:** the named v5 must use the same opponent-sample streams as the measured candidate, or it would play a statistically
  equal but different game. Exact identity is required (US3).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The calibration MUST play the reference `expectimax2-v4?kPly2=2` on each of the 8 R0 panel teams with every member one
  level lower, at 2,000 gauntlets on the R0 seeds of that team, Shift, against decomp-ai. Points per level = the reference's rate at
  the team's levels (cached from 047's panel; analyze fix: R0 did not run this policy) minus the rate one level lower.
- **FR-002**: A team not legal one level lower MUST be calibrated one level higher instead, and the log MUST say so.
- **FR-003**: A change of clear rate on a team MUST convert to levels as the change divided by that team's points per level.
- **FR-004**: v5 = `expectimax2-v4?kPly2=2&hitClear=1&horizon=1` MUST be judged on 047's cached panel against the reference:
  - it fails if any team loses more than 0.5 of a level (point estimate);
  - it also fails unless the stall gap (check rate minus stall rate) is smaller than the reference's.
- **FR-005**: If v5 passes, the player MUST be registered as `expectimax2-v5` with exactly the candidate's options and opponent-sample
  streams, so that it plays exactly as the candidate.
- **FR-006**: The registration MUST NOT change v1, v2, v4, greedy, any replay fixture, digest or determinism test, or the default
  player.
- **FR-007**: The restated rule MUST be recorded as the owner's decision in the retune research doc, replacing the 2026-12-09 rule
  (kept as history).
- **FR-008**: 046 to 049's results MUST be restated in levels in this feature's validation log (US4).
- **FR-009**: The README MUST describe `expectimax2-v5`, the restated rule and the calibration.

### Key Entities

- **Points per level** (per team): the reference's clear-rate drop for one level lower on every member, with its interval.
- **Change in levels**: a clear-rate change divided by the team's points per level.
- **The restated rule**: no team loses more than 0.5 of a level; the stall gap narrows.
- **expectimax2-v5**: the reference's budget (kPly2 2) + the move-hit record (046) + the one-turn horizon (047), registered by name.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All 8 panel teams have points per level, measured at 2,000 gauntlets each, with intervals.
- **SC-002**: v5's verdict under the restated rule is stated, with every team's change in levels and the stall gap.
- **SC-003**: If registered, `expectimax2-v5` shows 0 discordant gauntlets against the candidate on 200 R0 seeds of two teams.
- **SC-004**: With v5 registered, v4 shows 0 discordant gauntlets against `main` on 200 R0 seeds of b2 and stall, and every replay
  fixture and digest is unchanged.
- **SC-005**: 046 to 049's verdicts are restated in levels.
- **SC-006**: Both gates pass: Node inside `sim/`, and the full pytest.

## Assumptions

- **The default player stays `expectimax2-v4`** until the retune's adopt step (R5: switch the default, re-record replay fixtures,
  re-run the standing results). The owner confirmed this in clarify Q1.
- **047's cached panel stands for v5.** The 049 grid's base reproduced 047's seed by seed, and v5's identity check ties the
  registered name to the candidate that played.
- **One-level-down on every member** is the level unit, matching R0's calibration and the optimizer's level search over the team.
- **Cost.** All local, no paid compute: the calibration is 8 sides × about 3 minutes; the identity checks are four small sides;
  the gates take about 2 h.

## Out of Scope

- Making v5 the default, re-recording fixtures, and re-running standing results (R5).
- The do-nothing-moves fix (the next feature, judged by the restated rule).
- Re-running any panel: the conversion uses cached results.
