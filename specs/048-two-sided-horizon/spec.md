# Feature Specification: The position score's horizon counts both sides' attacks, not only the residual effects (048, v5 retune R2b)

**Feature Branch**: `048-two-sided-horizon`

**Created**: 2026-12-10

**Status**: Draft

**Input**: owner, 2026-12-10: "pause the work on R3. Once the pytest finishes continue with R2b". R2b follows 047's correction
(`specs/047-leaf-horizon/validation-log.md`, "Correction").

## Overview

047 gave the player's position score (the **leaf**) a horizon: it rolls a position through H more end-of-turn steps (Toxic,
poison, burn, Leech Seed, Ingrain, Aqua Ring, Leftovers, a pending Wish, weather) before scoring it.
- **The roll-forward makes no moves.** Residual damage on the foe and healing on the player count over H turns, but the foe's
  attacks in those turns do not, and neither do the player's.
- **The effect.** Status and stall lines are over-valued, more so as H grows. On the heal team at H = 4, Toxic picks rose from 23 to
  81 and Leech Seed picks from 2 to 52 on 20 traced gauntlets, and clears fell 6.7 points over 2,000.
- **The result.** The pre-set rule could only choose H = 1. The panel then showed a supported 2.3-point loss on the threshold team
  (b2thr), so v5 cannot ship yet.

**This feature makes each horizon turn two-sided.** Before the end-of-turn step, each active Pokemon deals the other its **expected
damage per turn from its best damaging move**, in speed order. All of it comes from the model's existing, decomp-checked damage,
accuracy and speed code:
- the damage is the hit chance times the mean of the damage outcomes, capped at the target's HP;
- a Pokemon knocked out by the first attack does not attack back.

H is still the only tuned number (method A). The new behaviour is behind a knob, off by default, so 047's one-sided horizon and v4
are unchanged.

## Clarifications

### Session 2026-12-10

- Q: Which move is the foe assumed to use in each horizon turn? → A: its best expected-damage move, as for the player (FR-002).
- Q: Should b2thr also screen the grid for losses? → A: yes; stall and heal pick H, rain and b2thr are loss screens (FR-007, FR-008).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Each horizon turn includes both actives' attacks (Priority: P1)

With the knob on, the leaf's roll-forward has each active deal its best expected damage to the other each turn, faster Pokemon
first, then applies the end-of-turn step.

**Why this priority**: the one-sided horizon over-values residual and stall play (047's correction); a two-sided one is the direct
fix.

**Independent Test**: hand-built positions. The leaf with the knob on equals today's leaf on the position after H steps of: the
faster active's attack (its best expected damage, floor, capped at HP), the slower active's attack if it is still alive, and then
`endOfTurn`. With the knob off, the leaf equals 047's exactly.

**Acceptance Scenarios**:

1. **Given** two healthy actives where the player is faster, **When** the leaf is scored with H = 1 and the knob on, **Then** the
   foe loses the player's best expected damage, and the player loses the foe's, both by the model's damage and accuracy rules,
   followed by the end-of-turn step.
2. **Given** a foe whose HP is below the player's expected damage and a faster player, **When** scored, **Then** the foe is knocked
   out (alive weight lost) and deals no damage that turn.
3. **Given** a Pokemon whose usable moves (PP left; only the locked one under a Choice lock) are all status moves, **When** scored,
   **Then** it deals no damage. With no PP left at all it uses Struggle, as in the game.
4. **Given** the knob off, **When** any position is scored, **Then** the score is byte-identical to 047's at the same H.

---

### User Story 2 - The horizon is re-tuned with the two-sided roll-forward (Priority: P1)

The owner gets a measured choice of H for the two-sided horizon, by 047's rule, on the stall and heal teams, with loss screens.

**Why this priority**: H was capped at 1 by the one-sided bias. With the bias removed, a longer H may be both safe and stronger.

**Independent Test**: each grid value against the base on the same seeds, McNemar exact.

**Acceptance Scenarios**:

1. **Given** the grid, **When** played at 2,000 paired gauntlets per team and value, **Then** the report gives each value's clear
   rate, p and speed, and the move mix (status and attack picks).
2. **Given** the grid result, **When** H is chosen by the rule, **Then** the choice and its reason are logged.

---

### User Story 3 - The chosen horizon on the whole panel, with the v5 verdict (Priority: P1)

The owner sees the chosen two-sided H on all eight R0 teams under the decided v5 acceptance rule.

**Why this priority**: this is the evidence for registering v5 (a separate feature, as in 047 clarify Q1).

**Independent Test**: the base with the chosen setting against the base and against the reference `expectimax2-v4?kPly2=2`,
2,000 paired gauntlets per team.

**Acceptance Scenarios**:

1. **Given** the chosen H, **When** played on the eight teams, **Then** the report gives every team's rate, discordant pairs and p
   against the base and the reference, the stall gap, rain, b2thr, and speed.
2. **Given** the result, **Then** the validation log states whether v5 (the reference + 046 + 048's setting) meets the decided
   rule, and if not, which teams fail.

---

### Edge Cases

- **Speed order** uses the model's own first-mover probability for the actives (speedInfo). The player attacks first when that
  probability is at least 0.5. A deterministic order keeps the roll-forward deterministic.
- **Moves that need two turns** (charge moves without their weather, recharge moves) deal half their expected damage per horizon
  turn, the game's two-turn rate. **Moves that knock out the user** (Explosion, Self-Destruct) are not counted.
- **Not modelled in the horizon's attacks:** secondary effects, recoil, draining, stat changes and priority. This is a deliberate
  approximation, and the Assumptions state it.
- **Choice lock:** a locked Pokemon uses only its locked move.
- **Immune targets, protect and substitutes:** the existing damage code returns no damage for immunities. Protect and substitutes
  are not modelled in the horizon.
- **Terminal positions** are scored as today. The roll-forward stops when one side has nothing left.
- **Determinism:** no random draws. Expected values are used, floored to whole HP.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The model MUST offer a knob (two-sided horizon, on or off). With it on and H > 0, each horizon step is: the faster
  active's attack, then the slower's if it is still alive, then the model's existing end-of-turn step.
- **FR-002**: A Pokemon's attack in the horizon MUST be its best damaging move by expected damage. Expected damage is the model's
  hit chance times the mean of the model's damage outcomes (each outcome capped at the target's HP), floored, among moves with PP
  left (only the locked move under a Choice lock). The FR-005 adjustments apply.
- **FR-003**: With the knob off, the leaf MUST be byte-identical to 047's for every H. The knob is off in v1, v2 and v4, and every
  existing decision, replay fixture, digest and determinism test MUST be unchanged.
- **FR-004**: The knob MUST be settable as a candidate key. It has an effect only when H > 0.
- **FR-005**: Two-turn moves (a charge turn, or a recharge turn after) MUST count half their expected damage per step. Moves that
  knock out the user MUST NOT be counted. These adjustments MUST cite the decomp's move effects.
- **FR-006**: The roll-forward MUST NOT change the state the search continues from. It MUST NOT draw random numbers.
- **FR-007**: The grid MUST be H in {1, 2, 4, 8} with the knob on. The base is `expectimax2-v4?kPly2=2&hitClear=1`. Each value is
  played at 2,000 paired gauntlets on stall and heal (which pick H) and on rain and b2thr (loss screens), McNemar exact. The move
  mix (status and attack picks) is counted from the logs.
- **FR-008**: H MUST be chosen by 047's rule. Among values with no supported loss (p < 0.05) on any grid team, the highest summed
  stall + heal rate wins. Ties within 0.5 points go to the smaller H. If every value loses, the knob stays off and method C is
  raised.
- **FR-009**: The chosen setting MUST be measured on all eight R0 teams against the base and the reference, at 2,000 paired
  gauntlets. The validation log MUST state the v5 verdict under the decided rule.
- **FR-010**: The README MUST describe the two-sided horizon, its chosen H, its effect and cost, and the remaining approximations.
- **FR-011**: This feature MUST NOT register `expectimax2-v5` or change any default policy.

### Key Entities

- **Two-sided knob**: on or off; off in v1, v2 and v4.
- **Horizon H**: from 047, 0 to 8.
- **Base, reference, R0 panel**: as in 047.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For each acceptance scenario of US1, a hand-built position shows the leaf equal to today's leaf on the position after
  the stated steps. With the knob off, the leaf equals 047's exactly.
- **SC-002**: With the knob off, the Node suite passes with all digests unchanged. v4 on 200 R0 seeds of b2 and stall gives 0
  discordant pairs against `main`.
- **SC-003**: The grid is run and H chosen by FR-008, with the reason logged.
- **SC-004**: The status-move share on the heal team at the chosen H is reported against the base, showing whether the
  over-valuation is gone.
- **SC-005**: The panel run is complete and the v5 verdict is stated, including b2thr and rain against the reference.
- **SC-006**: The speed cost over the panel is measured and stated.
- **SC-007**: Both gates pass: Node inside `sim/`, and the full pytest.

## Assumptions

- **Best expected damage, for both sides.** Each active attacks with its best expected-damage move. For the foe that is a threat
  estimate, not the trainer AI's choice: the AI's move scoring is too costly to run per leaf. The player's real choice is at least as
  good as the estimate. Clarify Q1 confirmed this for the foe.
- **The approximations** (no secondary effects, recoil, drain, priority, Protect or switches inside the horizon) are acceptable for a
  leaf estimate. H is what the tuning controls, and the grid's loss screens catch a bad estimate.
- **Cost.** All local. The grid is 4 teams × 5 arms (about 20 sides; the base sides of stall, heal and rain are reused from 047's
  cache if the code hash allows, otherwise rerun). The panel is about 24 sides, about 2.5 h; the gates about 2 h.
- **v5 registration** is a separate feature, after a passing verdict (047 clarify Q1).

## Out of Scope

- Registering v5 (FR-011).
- The search-shape work (R3: do-nothing moves, own flinch odds, second-ply switches), paused by the owner.
- Fitted weights (method C), unless FR-008's fallback triggers.
- The trainer AI's move scoring inside the horizon.
