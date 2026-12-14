# Feature Specification: The position score sees who the trainer sends in after a knockout (049, v5 retune R3a)

**Feature Branch**: `049-ko-replacement`

**Created**: 2026-12-14

**Status**: Draft

**Input**: owner, 2026-12-14: chose R3 (option b), then scoped it: "KO-replacement first", followed by the original three R3 parts
(do-nothing moves, own flinch odds, second-ply switches) as later features. Diagnosis: `RUN-STATE.md` START HERE (2026-12-14).

## Overview

When the player's search reaches a position where a Pokemon has just been knocked out, it scores that position (the **leaf**)
as it stands: the fainted Pokemon counts zero, and nobody has come in yet.
- **In the game, the trainer then sends in a replacement it chooses.** The trainer AI's post-KO switch-in picks a counter to the
  player's active Pokemon.
- **The model never sees that choice in the score.** Since v2 a first-turn KO ends the search line there (koStop, so the player does
  not delay KOs to keep the replacement out of view), and a second-turn KO is scored before the replacement too.
- **So a KO by a Pokemon the replacement counters scores the same as a KO by one it does not.**

**The measured cost (2026-12-14, the b2thr panel team, read-only diagnosis):**
- **The position.** Lucian, turn 4: a full Weavile faces Mr. Mime at about 45% under Reflect.
  - Switching to Garchomp scores 2.5000 and attacking with Weavile 2.4900. The 0.01 is only the Reflect-turn term.
  - 047's horizon (H = 1) runs Reflect out, the two tie, and the tie goes to the attack.
- **What happens next.** Weavile's KO brings in Gallade (Fighting), which beats Weavile. Garchomp's KO brings in Espeon, which
  Weavile, immune to Psychic, then beats.
- **The size.** Using H = 1's choice only in that matchup (the base everywhere else, 2,000 paired gauntlets) costs 23 clears
  (35 / 12 discordant, p 0.001). That is about two thirds of H = 1's whole b2thr loss (-35), the loss that keeps v5 from shipping.

**This feature makes the leaf account for the replacement.** At a leaf where the opponent's active has fainted and the opponent has
a Pokemon left, the model:
- predicts the trainer's replacement with the same trainer-AI prediction the second ply already uses;
- puts it in;
- adds a bounded matchup term: how the player's active fares against it, from the model's existing damage-race score.

The matchup term is added at **every** leaf, not only KO leaves: where the opponent's active is alive, it is that Pokemon's
matchup against the player's active (clarify Q1). So a KO line differs from a non-KO line only in who the opponent's active is,
and the term does not reward delaying or hurrying a KO, whether the KO came on the first or the second turn of the search. It is behind a knob that is off in v1, v2 and v4, so v4 is unchanged.

## Clarifications

### Session 2026-12-14

- Q: Is the matchup term added only at KO leaves or at every leaf? → A: every leaf; the opponent's active after the predicted
  replacement where it has fainted, otherwise the active as it is (FR-001, FR-004).
- Q: When the player's active has fainted at a leaf, which Pokemon does the term use? → A: the player's best matchup among the
  remaining members, by the existing damage-race score (what a player does; it is the search's existing replacement rule). When
  both fainted, the opponent's predicted replacement is put in first and the player's counter is picked against it (FR-013).
- Q: Which team picks w in the grid? → A: b2thr alone (highest rate); stall, heal and rain are loss screens (FR-008, FR-009).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A knockout's score reflects the trainer's predicted replacement (Priority: P1)

With the knob on, every leaf adds the matchup term of the player's active against the opponent's active. Where the opponent's
active has fainted and the opponent has a replacement, the predicted replacement is put in first.

**Why this priority**: this is the blind spot that causes most of the b2thr loss and keeps v5 from shipping.

**Independent Test**: hand-built positions. With the knob on, the leaf equals today's leaf on the position (with the predicted
replacement in, at a KO leaf), plus the weight times the bounded matchup score of the player's active against the opponent's
active. With the knob off, the leaf is
byte-identical to today's.

**Acceptance Scenarios**:

1. **Given** a leaf where the opponent's active has fainted and the opponent has two Pokemon left, one of which counters the
   player's active, **When** it is scored with the knob on, **Then** the replacement is the one the trainer-AI prediction picks, and
   the score is lower than the same position with a player's active the replacement does not counter.
2. **Given** the Lucian position (Weavile vs Mr. Mime at about 45%, Gallade and Espeon in reserve), **When** the root is scored with
   the knob on, **Then** attacking with Weavile scores lower than it does today (its KO lines now see Gallade come in), and both
   scores are logged. Whether the switch then wins is measured by US2 and US3, not asserted.
3. **Given** a leaf where the opponent has no Pokemon left, **When** scored, **Then** the score is today's (a win needs no
   replacement).
4. **Given** a leaf where the opponent's active is alive, **When** scored, **Then** the score is today's plus w times the bounded
   matchup score of the two actives, with no replacement predicted.
5. **Given** the knob off, **When** any position is scored, **Then** the score is byte-identical to today's.

---

### User Story 2 - The term's weight is tuned on the threshold team with loss screens (Priority: P1)

The owner gets a measured weight for the matchup term, chosen by a rule set before the run.

**Why this priority**: the matchup score is in different units from the leaf (it is a damage-race ratio), so its scale must be
tuned, as H was in 047.

**Independent Test**: each weight against the base on the same seeds, McNemar exact.

**Acceptance Scenarios**:

1. **Given** the grid, **When** played at 2,000 paired gauntlets per team and weight, **Then** the report gives each weight's clear
   rate, discordant pairs, p and speed, and the losses at each trainer.
2. **Given** the grid result, **When** the weight is chosen by the rule, **Then** the choice and its reason are logged.

---

### User Story 3 - The chosen weight on the whole panel, alone and with H = 1, with the v5 verdict (Priority: P1)

The owner sees the chosen setting on all eight R0 teams under the decided v5 acceptance rule, both alone and combined with 047's
H = 1 (the v5 candidate that failed only on b2thr).

**Why this priority**: this is the evidence for registering v5, which is a separate feature, as decided in 047's clarify Q1.

**Independent Test**: each candidate against the base and the reference `expectimax2-v4?kPly2=2`, 2,000 paired gauntlets per team.

**Acceptance Scenarios**:

1. **Given** the chosen weight, **When** played on the eight teams alone and with H = 1, **Then** the report gives every team's rate,
   discordant pairs and p against the base and the reference, the stall gap, b2thr and rain, and speed.
2. **Given** the result, **Then** the validation log states whether each v5 candidate (the reference + 046 + this setting, with and
   without H = 1) meets the decided rule, and if not, which teams fail.

---

### Edge Cases

- **Several possible replacements:** the prediction may give a mix of replacements. The matchup term is the probability-weighted
  mean over them.
- **The matchup score can leave [-1, 1]** only through fixed-damage moves, which are not capped at the target's HP (research R2,
  corrected). The term is bounded to a fixed range, so one term
  cannot outweigh a whole member's alive value.
- **Both actives fainted at the leaf:** the opponent's replacement is predicted first, then the player's counter to it is picked
  (FR-013), the order the search already uses. If the player has no Pokemon left, the position is lost and scored as today.
- **Hazards on the opponent's side** (from 042) apply to the replacement as they do now for benched Pokemon.
- **Full Restore** (the leaf's assumption that a low active is healed if the trainer has one) applies to whichever Pokemon is
  active after the replacement, as for any active, because the leaf is today's leaf on the position with the replacement in
  (analyze fix: the draft said it did not apply; the AI can use one on the replacement's next turn).
- **The leaf's horizon (047)** runs on the position after the replacement is in, when both knobs are on.
- **Determinism:** the prediction uses the model's own sample streams, so the leaf stays deterministic, and the search state is not
  changed.
- **Cost:** a trainer-AI prediction per KO leaf, and a matchup score per leaf, cost time. The speed cost is measured and
  reported.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The model MUST offer a knob, the matchup weight w (0 = off). With w > 0, every non-terminal leaf MUST add w times the
  bounded matchup score of the player's active against the opponent's active. At a leaf where the opponent's active has fainted
  and the opponent has a Pokemon left, the trainer's predicted replacement MUST be put in first and is the opponent's active for
  the term.
- **FR-002**: The replacement MUST be predicted by the same trainer-AI post-KO switch-in prediction the second ply already uses
  (one sample, so a single Pokemon; analyze note),
  with the same sample budget. A mix of predicted replacements MUST be weighted by probability.
- **FR-003**: The matchup score MUST be the model's existing damage-race score (the one used to rank switch targets and the
  player's own replacement), bounded to [-1, 1].
- **FR-004**: The term MUST apply the same way to every leaf, KO or not, and whether the line stopped at a first-turn KO (koStop)
  or reached the leaf after the second turn.
- **FR-005**: With w = 0, the leaf MUST be byte-identical to today's. The knob is 0 in v1, v2 and v4, and every existing decision,
  replay fixture, digest and determinism test MUST be unchanged.
- **FR-006**: The knob MUST be settable as a candidate key.
- **FR-007**: The term MUST NOT change the state the search continues from. It MUST NOT advance the battle's or the real AI's
  random number streams.
- **FR-008**: The grid MUST be w in {0.1, 0.25, 0.5, 1.0}. The base is `expectimax2-v4?kPly2=2&hitClear=1`. Each weight is played
  at 2,000 paired gauntlets on b2thr (which picks w) and on stall, heal and rain (loss screens), McNemar exact.
- **FR-009**: w MUST be chosen by this rule. Among weights with no supported loss (p < 0.05) on any grid team, the highest b2thr
  rate wins. Ties within 0.5 points go to the smaller w. If every weight loses, the knob stays off and the finding is logged.
- **FR-010**: The chosen w MUST be measured on all eight R0 teams, alone and with H = 1, against the base and the reference, at
  2,000 paired gauntlets. The validation log MUST state the v5 verdict for each candidate under the decided rule.
- **FR-011**: The README MUST describe the term, its chosen weight, its effect and cost, and its approximations.
- **FR-013**: At a leaf where the player's active has fainted and the player has a Pokemon left, the player's replacement MUST be
  the remaining member with the best damage-race score against the opponent's active (the search's existing rule), put in after
  the opponent's predicted replacement when both fainted, and the term MUST use it.
- **FR-012**: This feature MUST NOT register `expectimax2-v5` or change any default policy.

### Key Entities

- **Matchup weight w**: 0 (off) or a positive weight; 0 in v1, v2 and v4.
- **Predicted replacement**: the trainer-AI post-KO switch-in prediction's distribution over the opponent's remaining Pokemon.
- **Matchup score**: the existing damage-race score of the player's active against a Pokemon, bounded to [-1, 1].
- **Base, reference, R0 panel**: as in 047.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For each acceptance scenario of US1, a hand-built position shows the stated result. With w = 0 the leaf equals
  today's exactly.
- **SC-002**: With w = 0, the Node suite passes with all digests unchanged. v4 on 200 R0 seeds of b2 and stall gives 0 discordant
  pairs against `main`.
- **SC-003**: The grid is run and w is chosen by FR-009, with the reason logged.
- **SC-004**: On b2thr, the losses at Lucian at the chosen w are reported against the base and against H = 1 (59 and 93 per 2,000
  before this feature).
- **SC-005**: The panel run is complete, and the v5 verdict is stated for both candidates.
- **SC-006**: The speed cost over the panel is measured and stated.
- **SC-007**: Both gates pass: Node inside `sim/`, and the full pytest.

## Assumptions

- **Method.** Leaf method A with one tuned number (w), as with H in 047. The matchup score's form is the model's existing rule, not
  a new fit.
- **The player's replacement** at a leaf is its best counter by the damage-race score (clarify Q2), as a player would choose. In
  Shift battles the player may also switch when the trainer sends in a replacement; that offer is not modelled in the leaf.
- **Grid teams.** b2thr picks w because it is where the blind spot was measured. Stall, heal and rain are loss screens, as in 048.
- **Cost.** All local, no paid compute. The grid is 4 teams × 5 arms (the base reran if the code hash changes), about 1 h. The panel
  is 8 teams × about 5 policies, about 2.5 h. The gates take about 2 h.
- **v5 registration** is a separate feature, after a passing verdict (047 clarify Q1).

## Out of Scope

- Registering v5 (FR-012).
- The other R3 parts (do-nothing moves, own flinch odds, second-ply switches): later features, per the owner's scoping.
- The switch loops seen against Alakazam in the diagnosis logs (a do-nothing case for a later R3 feature).
- Removing koStop or deepening the search.
