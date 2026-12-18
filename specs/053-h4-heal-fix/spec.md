# Feature Specification: Fix H = 4's heal loss (053, v5 retune R2/R3)

**Feature Branch**: `053-h4-heal-fix`

**Created**: 2026-12-18

**Status**: Clarified

**Input**: owner, 2026-12-18: "Fix H = 4's heal loss (Recommended)", chosen over registering matchW 0.1 or moving on to R3's
other parts (own flinch odds, second-ply switches).

## Overview

052 measured H = 4 (`expectimax2-v4?kPly2=2&hitClear=1&horizon=4`: v5 with the leaf looking four end-of-turn steps ahead
instead of one) on all eight R0 teams. In levels against v5:

- stall **+2.75** [+2.17, +3.33], the largest stall gain measured so far; the stall gap narrows from 0.1705 to 0.047;
- heal **−0.552** [−0.722, −0.381], past the owner's limit of −0.5; this is the only team that fails;
- against the reference (`expectimax2-v4?kPly2=2`) H = 4 passes (heal −0.482);
- heal's failed moves rise from 454 to 1,951 per 2,000 gauntlets and its no-progress turns fall from 4.64 to 2.62 per gauntlet;
- speed is 0.67 to 0.96 of v5's.

047 traced H = 4's over-valuing of status and stall lines to the horizon being one-sided: it rolls end-of-turn effects (residual
damage, healing) forward but no attacks. 048's two-sided horizon (both actives' best expected damage per horizon turn) lost on
heal, rain and b2thr and is not to be repeated here.

**This feature**:
1. diagnoses, read-only, where H = 4 loses on heal: the positions and decisions where H = 4 and v5 diverge in heal gauntlets that
   v5 clears and H = 4 does not;
2. adds one fix, shaped by that diagnosis, as a new candidate setting on top of H = 4 (off by default);
3. judges the fixed candidate on the 8-team R0 panel under the owner's rule against v5 and against the reference.

## Clarifications

### Session 2026-12-18

- Q: How is the grid value carried to the panel chosen? → A: among values whose heal change against v5 is above −0.5 of a
  level, the one with the largest stall gain against v5; if none clears −0.5, the one with the best heal change (FR-005).
- Q: Should work stop after the diagnosis before the fix is built? → A: always stop: the owner sees the diagnosis and the
  proposed fix before any player code changes (FR-012).
- Decision after the diagnosis (owner, 2026-12-18): the race-capped horizon is approved, with a grid. Key `hzCap=<k>`, k in
  {0, 1, 2}: the horizon runs min(H, max(1, floor(t) + k)) steps, t the expected turns until either active is KO'd by the
  other's best attack (FR-003, FR-005).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The owner learns why H = 4 loses on heal (Priority: P1)

The owner reads a diagnosis that names where heal's extra losses under H = 4 come from: which trainers, which of heal's Pokémon,
which kinds of decision (attack, status, healing, switch, failed move), and a score breakdown of the leading kind showing which part
of the leaf's score drives the choice.

**Why this priority**: the fix must follow the cause; 048 shows a general change to the horizon can lose elsewhere.

**Independent Test**: replay paired R0 heal gauntlets for v5 and H = 4 with no code change; the replayed clears match the cached
sides exactly before any counts are trusted.

**Acceptance Scenarios**:

1. **Given** heal's paired R0 gauntlets, **When** the gauntlets that v5 clears and H = 4 loses are collected, **Then** the
   diagnosis reports their count and their split by the trainer that ended the run.
2. **Given** those gauntlets, **When** each is replayed side by side up to the first decision where the two players choose
   differently, **Then** the diagnosis counts those first divergences by trainer, Pokémon and decision kind.
3. **Given** the leading kind, **When** a few representative positions are broken down, **Then** the diagnosis shows each option's
   score and the parts of the score that differ between H = 1 and H = 4.

---

### User Story 2 - A fixed H = 4 is judged on all eight teams (Priority: P1)

The owner sees H = 4 plus the fix on all eight R0 teams in levels, against v5 and against the reference, with the stall gap, check's
change, no-progress and failed-move counts, speed, and the verdict.

**Why this priority**: this is the decision the owner needs: does H = 4's stall gain survive once heal is fixed?

**Independent Test**: paired R0 gauntlets against the cached v5 and reference sides, converted with 050's step table.

**Acceptance Scenarios**:

1. **Given** the fix switched off, **When** the candidate is played, **Then** its clears equal 052's H = 4 sides gauntlet for
   gauntlet (identity check); a mismatch stops the run.
2. **Given** the fix switched on, **When** played on all eight teams, **Then** the report gives each team's change in levels with
   its 95% interval in both comparisons, both stall gaps, check's change, and pass or fail under the rule.

---

### User Story 3 - The result is recorded for the owner's decision (Priority: P2)

The validation log, README and retune doc state the diagnosis, the fix, the verdict and the speed. No player is registered.

**Why this priority**: how a passing candidate lands (a new named player or a v5 revision) is the owner's decision.

**Independent Test**: read the validation log and docs after the run.

**Acceptance Scenarios**:

1. **Given** the panel, **Then** the validation log states the verdict, the failing teams if any, and the diagnosis it rests on.

---

### Edge Cases

- **The diagnosis finds no single dominant cause** (for example, losses spread over many trainers and kinds). Then the fix
  targets the largest share found, and the log states what share of the loss it addresses.
- **A fix helps heal but costs stall's gain.** The verdict still follows the rule; the report shows stall's change next to heal's so
  the trade is visible.
- **The stall gap narrows only because check gets worse** (052's trap). Check's change is reported next to the gap.
- **The ref team's step is 0.85 points per level**; it fails a candidate only on a supported loss (052 clarify Q1).
- **H = 4 raises failed moves** (mostly forced, 047). They are reported, not judged.
- **Code hash.** The fix changes the player's code, so the code hash changes and the cached v5, reference and H = 4 sides no
  longer match by hash. They are rerun under the new code and must equal the cached sides gauntlet for gauntlet before use.
- **The fix fails.** The result is recorded with its numbers, the setting stays off, and nothing is registered.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The diagnosis MUST be read-only (no change to the player or the simulator) and MUST use heal's R0 gauntlets
  (`v5-r0|heal` seeds) for v5 and H = 4. Replayed clears MUST equal the cached sides before counts are reported.
- **FR-002**: The diagnosis MUST report the count of gauntlets v5 clears and H = 4 loses (and the reverse), the first divergent
  decision in each, counted by trainer, heal Pokémon and decision kind, and score breakdowns of at least three positions of the
  leading kind.
- **FR-003**: The fix MUST be one new candidate setting, off by default, that applies on top of H = 4. With it off, v1, v2, v4, v5
  and H = 4 MUST play exactly as before (same clears on every cached side).
- **FR-004**: The fix MUST be shaped by the diagnosis and MUST NOT be 048's two-sided horizon or a re-weighting of `wFR` (051)
  or `matchW` (049).
- **FR-005**: If the fix has a strength or weight, a small grid (at most three values) MAY be run first on stall and heal at 2,000
  paired gauntlets against v5's cached sides. The value carried to the panel MUST be, among the values whose heal change against
  v5 is above −0.5 of a level, the one with the largest stall gain against v5; if none clears −0.5, the one with the best heal
  change (clarify 2026-12-18).
- **FR-006**: The candidate MUST be played on all eight R0 teams (b2thr, b2, check, stall, heal, rain, ref, bench) at 2,000
  gauntlets on R0 seeds, paired with `expectimax2-v5` and with the reference `expectimax2-v4?kPly2=2`.
- **FR-007**: Results MUST be converted to levels with `runs/050-evidence/steps.json`. The report MUST give, per team: the clear
  rates, the change in levels with its 95% interval in both comparisons, the stall gap before and after, check's change, the
  no-progress and failed-move counts, and the speed in gauntlets per second; H = 4 without the fix is shown alongside.
- **FR-008**: The candidate passes only under the owner's rule against both v5 and the reference: no team's point estimate below
  −0.5 of a level (the ref team fails only if the upper end of its 95% interval is below −0.5), and the stall gap narrows.
- **FR-009**: This feature MUST NOT register a named player or change the default.
- **FR-010**: Runs MUST go one at a time, with no other measurement or suite running.
- **FR-011**: The validation log, README and retune doc MUST record the diagnosis, the fix, the verdict and the speed cost.
- **FR-012**: After the diagnosis (US1), work MUST stop and the owner MUST see the findings and the proposed fix; no player code
  changes until the owner approves the fix (clarify 2026-12-18).

### Key Entities

- **Divergent gauntlet**: a heal R0 gauntlet that one player clears and the other does not, with its first differing decision.
- **Candidate**: `expectimax2-v4?kPly2=2&hitClear=1&horizon=4` plus the new setting.
- **Comparison base**: `expectimax2-v5` and the reference `expectimax2-v4?kPly2=2`.
- **Step table**: `runs/050-evidence/steps.json`.
- **Verdict**: pass or fail under FR-008, with failing teams named.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The diagnosis accounts for heal's extra losses by trainer and decision kind, and names the leading kind with its share.
- **SC-002**: With the fix off, every rerun side equals its cached side gauntlet for gauntlet.
- **SC-003**: The candidate has a verdict on all eight teams in both comparisons, with each team's change in levels and interval.
- **SC-004**: Heal's change against v5 is reported next to H = 4's −0.552, and stall's next to H = 4's +2.75.
- **SC-005**: The speed cost against v5 is stated.
- **SC-006**: The Node suite and the full pytest pass before the merge.

## Assumptions

- **The base is H = 4 on v5's options** (`kPly2=2&hitClear=1&horizon=4`), since 052 showed it is the candidate closest to passing
  with a large stall gain.
- **One fix.** If the diagnosis shows two separate causes, the larger is fixed here and the other is recorded for a later feature.
- **Cost.** All local, no paid compute. Diagnosis: replays of about 2,000 heal gauntlets per player, minutes. Grid (if any): up to
  3 values × 2 teams × 2,000 gauntlets, about 1.5 hours. Panel: 8 teams × 2,000 gauntlets at about 9 per second, about 35 minutes,
  plus reruns of the v5, reference and H = 4 sides on all eight teams under the new code hash (24 sides, about 3 minutes
  each, about 75 minutes). Gates: about 2 hours.
- **Out of scope:** registering a player or changing the default (owner's decision); matchW; own flinch odds and second-ply
  switches.
