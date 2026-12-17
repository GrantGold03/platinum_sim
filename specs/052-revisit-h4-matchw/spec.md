# Feature Specification: Revisit 047's H = 4 and 049's matchW ≤ 0.5 on the full panel (052, v5 retune R3)

**Feature Branch**: `052-revisit-h4-matchw`

**Created**: 2026-12-17

**Status**: Clarified

**Input**: owner, 2026-12-16: "Let's revisit the 2 settings after 51." 2026-12-17: "go ahead". The two settings are 047's leaf
horizon H = 4 and 049's matchup weight `matchW` ≤ 0.5. Both were rejected under the old rule (any supported loss on a grid team),
before the rule was restated in levels (2026-12-14) and before v5 existed. This feature measures them again on all eight R0 teams
under today's rule.

## Overview

Two settings were dropped earlier because they lost on one team, though they gained a lot on others:

- **047's H = 4** (the leaf looks four steps ahead instead of one). On top of `expectimax2-v4?kPly2=2&hitClear=1`, 2,000 paired
  gauntlets each (047 grid, 2026-12-10):
  - stall 0.7385 → **0.8815** (+14.3 points, about +3.6 levels at stall's 4.0 points per level);
  - heal 0.8040 → 0.7370 (−6.7 points, about −0.45 of a level at 14.95 points per level);
  - rain 0.8470 → 0.8520 (no supported change).
  - Against v5 (H = 1, heal 0.8195) the heal loss is about −8.3 points, about −0.55 of a level.
  - It was measured on three teams only.
- **049's matchW ≤ 0.5** (a matchup term in every leaf). On top of `...&hitClear=1` without a horizon, 2,000 paired gauntlets each
  (049 grid, 2026-12-14):

  | w | b2thr | stall | heal | rain |
  |---|---|---|---|---|
  | base | 0.7950 | 0.7385 | 0.8040 | 0.8470 |
  | 0.1 | 0.7240 | 0.7755 | 0.7970 | 0.8745 |
  | 0.25 | 0.7285 | 0.7675 | 0.7815 | 0.8750 |
  | 0.5 | 0.7105 | 0.7750 | 0.7460 | 0.8700 |

  - In levels, b2thr's 7 to 8.5-point loss is about −0.2 of a level (42.35 points per level). Stall gains about +0.7 to +0.9 of a
    level, and rain gains about +0.1.
  - 049's cause for the b2thr loss is that a static matchup term breaks the winning Rotom/Weavile switch loop against Alakazam.
  - The term costs about 3.5 to 4 times the time.
  - It was never measured with v5's horizon (H = 1) or on all eight teams.

Under the owner's rule in levels (no R0 panel team loses more than 0.5 of a level, and the stall gap narrows), both may now pass.
That is unverified: the old numbers are against a different base and cover three or four teams.

**This feature** makes no change to the player. Both settings are already candidate keys (`horizon`, `matchW`). It:
1. plays each candidate on all eight R0 teams at 2,000 paired gauntlets, on top of v5's options;
2. converts the results to levels against `expectimax2-v5` and against the reference `expectimax2-v4?kPly2=2`, with the
   no-progress count, and states the verdict for each candidate under the rule.

## Clarifications

### Session 2026-12-17

- Q: How should the ref team (step 0.85 points per level, interval including 0) count in the pass/fail rule? → A: supported
  loss only: on ref a candidate fails only if the upper end of the 95% interval of its change is below −0.5 of a level; the
  other seven teams keep the point-estimate rule (FR-006).
- Q: Which matchW weights run on all eight teams? → A: 0.1, 0.25 and 0.5, 049's set (FR-001).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - H = 4 is judged on all eight teams (Priority: P1)

The owner sees `expectimax2-v4?kPly2=2&hitClear=1&horizon=4` (v5 with H = 4) on all eight R0 teams in levels, against v5 and
against the reference, with the stall gap, the no-progress counts, the failed-move counts and the speed, and the verdict.

**Why this priority**: H = 4 is the largest stall gain measured so far (+14 points), and the rule changed since it was dropped.

**Independent Test**: paired gauntlets on R0 seeds against the cached v5 and reference sides, converted with 050's step table.

**Acceptance Scenarios**:

1. **Given** H = 4 on stall, heal and rain, **When** played under this feature's code, **Then** the clears equal 047's H = 4
   grid sides gauntlet for gauntlet (positive control); a mismatch stops the run until the difference is explained.
2. **Given** H = 4 on all eight teams, **When** paired with v5 and with the reference, **Then** the report gives each team's change
   in levels with its 95% interval, both stall gaps, and pass or fail under the rule.

---

### User Story 2 - matchW ≤ 0.5 with v5's horizon is judged on all eight teams (Priority: P1)

The owner sees v5 plus `matchW=w` for each weight in the set on all eight teams, against v5 and against the reference, with the
same report and verdict.

**Why this priority**: the matchup term gained on stall and rain and its b2thr loss is small in levels. It was never measured on
top of v5.

**Independent Test**: as US1.

**Acceptance Scenarios**:

1. **Given** each weight in the set, **When** played on all eight teams, **Then** the report gives each team's change in levels with
   its interval against v5 and the reference, the stall gap, the no-progress counts, the b2thr losses at Lucian and the speed.
2. **Given** the results, **Then** each weight's verdict is stated, and if more than one passes, the pre-stated rule (FR-006) names
   the best.

---

### User Story 3 - The result is recorded for the owner's decision (Priority: P2)

The validation log, README and retune doc state which settings pass, by how much, and at what speed. No player is registered.

**Why this priority**: how a passing setting lands (a new named player, a v5 revision, or nothing) is the owner's decision.

**Independent Test**: read the validation log and docs after the runs.

**Acceptance Scenarios**:

1. **Given** the panels, **Then** the validation log states each candidate's verdict and which teams fail, if any.

---

### Edge Cases

- **The ref team's step is 0.85 points per level**, and its interval includes 0 (050). A loss of 0.43 points (about 9 clears in
  2,000) is "half a level" there, so the ref team can fail any candidate on noise alone. 051 failed only on it. In 052 the ref
  team fails a candidate only on a supported loss (clarify Q1, FR-006).
- **Stall's step is measured one level up** (stall is illegal one level lower), so its 4.0 points per level is an approximation.
- **H = 4 raises failed moves** (stall 454 → 5,853 per 2,000 in 047). Most are forced (stall's Blissey has no attack). They are
  reported, not judged.
- **matchW is slow** (about 4 times v5). Eight teams at three weights take several hours of wall time; runs go one at a time.
- **Identity:** v5 and the reference are not rerun if this feature changes nothing in `sim/`. Their sides cached under 051's code
  hash are reused as they are. Any change to `sim/` invalidates the caches, and they are rerun and checked against 051's.
- **Determinism:** no new code runs inside the search, so every replay fixture and digest is unchanged.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The candidates MUST be `expectimax2-v4?kPly2=2&hitClear=1&horizon=4` (H = 4) and
  `expectimax2-v4?kPly2=2&hitClear=1&horizon=1&matchW=<w>` for w in {0.1, 0.25, 0.5} (clarify Q2).
- **FR-002**: This feature MUST NOT change `sim/`, any player, any default or any version. If a code change turns out to be
  needed, it goes through its own Spec Kit change, and the caches are rerun and checked (FR-004).
- **FR-003**: Every candidate MUST be played on all eight R0 teams (b2thr, b2, check, stall, heal, rain, ref, bench) at 2,000
  gauntlets on R0 seeds (`v5-r0|<team>`), paired with `expectimax2-v5` and with the reference `expectimax2-v4?kPly2=2`.
- **FR-004**: The v5 and reference sides MUST be 051's cached sides (`runs/051-evidence/sides/`), reused only when the code hash
  matches. Where 047's or 049's grid sides exist for the same candidate and team, the new side MUST be compared with them
  gauntlet for gauntlet, and the result logged (positive control).
- **FR-005**: Results MUST be converted to levels with `runs/050-evidence/steps.json` (050's `levels.py`). The report MUST give,
  per candidate and team: the clear rates, the change in levels with its 95% interval against v5 and against the reference, the
  stall gap (check rate minus stall rate) before and after, the no-progress counts (051's `noprog`), the failed moves, the b2thr
  losses at Lucian and the speed in gauntlets per second.
- **FR-006**: A candidate passes only if no team loses more than 0.5 of a level against v5 and against the reference, and the
  stall gap narrows against both (051's clarify Q2). A team loses more than 0.5 of a level when its point estimate is below
  −0.5, except the ref team, which fails only if the upper end of its 95% interval is below −0.5 of a level (a supported loss;
  clarify Q1). The ref team's point estimate and interval are reported either way. If more than one candidate passes, the report names the one with the largest stall gain in levels against v5 (ties within
  0.05 of a level go to the faster candidate), and also
  lists every passing candidate.
- **FR-007**: The validation log, README and retune doc MUST record each candidate's verdict, its gains and losses in levels, and
  its speed cost.
- **FR-008**: This feature MUST NOT register a named player or change the default; how a passing setting lands is the owner's
  decision.
- **FR-009**: Runs MUST go one at a time, with no other measurement or suite running.

### Key Entities

- **Candidate**: a policy name with v5's options plus `horizon=4` or `matchW=w`.
- **Comparison base**: `expectimax2-v5` and the reference `expectimax2-v4?kPly2=2`; their sides are cached from 051.
- **Step table**: `runs/050-evidence/steps.json`, points per level per team.
- **Verdict**: pass or fail under FR-006, with the failing teams named.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every candidate has a verdict on all eight teams in both comparisons, with each team's change in levels and its
  interval.
- **SC-002**: The positive control holds. The reused v5 and reference sides carry the current code hash, and H = 4's sides on
  stall, heal and rain equal 047's cached grid sides gauntlet for gauntlet.
- **SC-003**: The stall gap before and after is stated for every candidate.
- **SC-004**: The speed cost of every candidate is stated.
- **SC-005**: No file under `sim/` changes. If none does, the Node suite and the full pytest still pass before the merge.

## Assumptions

- **No player code changes.** `horizon` (047) and `matchW` (049) are candidate keys already, so this is a measurement feature: a
  runner script modelled on `specs/051-do-nothing-loops/scripts/fr051.py`, its reports and the docs.
- **The base is v5.** Both settings are measured on top of v5's options (`hitClear=1`, and `horizon=1` for matchW), since v5 is
  the player a passing setting would revise. H = 4 replaces v5's H = 1.
- **Combinations** (H = 4 with matchW) are out of scope. If both pass separately, a combination is a later feature.
- **Expected outcome.** H = 4 may fail on heal against v5 (about −0.55 of a level by the old numbers). matchW may pass on b2thr
  (about −0.2 of a level) but fail on heal at 0.5 (about −0.4 against the old base). Either result is valid and is recorded.
- **Cost.** All local, no paid compute. H = 4: 8 teams × 2,000 gauntlets at about 8.6 per second, about 35 minutes. matchW: about 3.5
  per second, about 10 minutes per team, about 80 minutes per weight. Gates: about 2 hours.
- **Out of scope:** own flinch odds and second-ply switches (later R3 parts); `wFR` (051); changing the default player (R5).
