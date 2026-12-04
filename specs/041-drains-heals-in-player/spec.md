# Feature Specification: Drains and over-time heals in the battle player

**Feature Branch**: `041-drains-heals-in-player`

**Created**: 2026-12-04

**Status**: Draft

**Input**: User description: "Status-move work, feature two of five (owner 2026-12-04: 040 weather in the player (done, merged), 041
drains and over-time heals in the player, 042 entry hazards Stealth Rock and Toxic Spikes, 043 offer status moves by each species'
role, 044 offer the rest with their items; then the v4 retune; Substitute dropped). 041: the battle player (expectimax2-v4) models the
drain and over-time heal moves inside its two-turn search. Today Leech Seed, Ingrain, Aqua Ring and Wish are modelled as having no
effect, and Dream Eater is scored as a plain 100-power hit with no heal and no failure on an awake target. Model, each rule checked
against the decomp and the engine: Leech Seed, Ingrain, Aqua Ring, Wish, Dream Eater, and Big Root on Leech Seed, Ingrain, Aqua Ring
and Dream Eater; the state carried in the look-ahead and the AI's view; no new leaf-value term unless the owner decides otherwise; a
v4 knob `drainHeal=0` for the reference arm; v1/v2 unchanged; replay byte-identical with the knob off. Engine differences checked
and ledgered. No League Pokemon uses these moves and none is offered yet, so the player check uses a constructed team carrying them,
plus the identity check that the standing teams play byte-identically with the model on. Acceptance on both codes. Greedy unchanged.
Out of scope: hazards (042), offers (043, 044), Substitute (dropped), the retune." (Full text in the session record of 2026-12-04.)

## Overview

The owner scoped the status-move work on 2026-12-04, and revised it the same day after the Substitute and hazard investigations:
040 weather (done), 041 drains and over-time heals (this one), 042 Stealth Rock and Toxic Spikes, 043 the optimizer offers status
moves by each species' role, 044 the remaining offers with their items, then the v4 retune. Substitute was dropped.

The simulated player looks two turns ahead. Five moves that heal over time or drain the foe are misread today:

| Move | What it does in the game | How the player reads it today |
|---|---|---|
| Leech Seed | seeds the foe; each turn's end moves 1/8 of the seeded Pokemon's max HP to the seeder's side | no effect |
| Ingrain | its user heals 1/16 each turn's end and can no longer switch out | no effect |
| Aqua Ring | its user heals 1/16 each turn's end | no effect |
| Wish | at the end of the next turn, heals the Pokemon then in the user's position | no effect |
| Dream Eater | hits only a sleeping target and heals half the damage dealt | a plain 100-power hit: no heal, and it never fails |

Big Root raises the healing of all of these except Wish in the game (rules from the decomp in the plan). Feature 037 modelled it only
on the draining attacks.

No League Pokemon uses any of these moves (League parties, read 2026-12-04), and the optimizer offers none of them yet: Dream Eater is
excluded from the offers, and the status moves wait for 043 and 044. So today's measured levels cannot change through this feature: it
changes play only for a team that carries one of these moves. It prepares a player that understands them before 043 and 044 offer them.

## Clarifications

### Session 2026-12-04

- Q: Leech Seed, Ingrain and Aqua Ring heal every turn but the player looks two turns ahead; should it value the heal turns past its
  look-ahead? → A: No value is added in 041; the whole question is deferred to the v4 retune (owner). 041 models the game's rules
  exactly, and the player sees the heals only within its two turns.
- Correction during implementation (T012, 2026-12-04): the reference team's Gardevoir knows Wish, so the reference team's play
  changes with the model. It is measured by a paired check like the check team; the identity checks keep the benchmark team and
  today's B2 winner; the replay's v4 entry is re-recorded. Scenarios 3.2 and 4.2 to 4.3, FR-010, FR-011 and SC-004 are updated.
- The rest of the scan found no critical ambiguity: the scope and order are the owner's decisions of 2026-12-04, the measurement
  follows 037 (a model that changes play only for a team that carries the item or move: a constructed check team plus identity on the
  standing teams), and the default-on rule follows 033 to 040.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The player predicts drains and over-time heals (Priority: P1)

When the simulated player looks ahead, each of the five moves has the game's effect at the right point in the turn, its state (seeded,
rooted, ring, a pending wish) carries through the prediction, and the trainer AI's predicted choices see that state as the real AI
would.

**Why this priority**: a move the player reads as doing nothing is never chosen well, and a move it reads as always working (Dream
Eater) is chosen when it fails. 043 and 044 will offer these moves; the levels they report depend on the player using them as a
competent human would (constitution Principle VII).

**Independent Test**: unit tests on constructed battle states; the replay test with the knob off; the player check (story 3).

**Acceptance Scenarios**:

1. **Given** a foe not yet seeded and not Grass type, **When** Leech Seed hits (accuracy 90), **Then** at each later turn's end the
   foe loses 1/8 of its max HP and the Pokemon in the seeder's position gains that amount (the game's rounding and minimum), until the
   seeded Pokemon leaves the field.
2. **Given** a Grass-type target, or a target already seeded, **When** Leech Seed is used, **Then** it fails.
3. **Given** a seeded Pokemon with Liquid Ooze, or a seeder or seeded Pokemon with Magic Guard, **When** the drain happens, **Then** the
   game's rule for each applies (the seeder loses instead of gains; Magic Guard per the decomp).
4. **Given** a Pokemon that used Ingrain, **When** later turns are predicted, **Then** it heals 1/16 of its max HP at each turn's end,
   and the player offers it no voluntary switch while it is in. The Shift swap after a KO stays open, because the game's Shift prompt
   does not check trapping (plan research R1, L2).
5. **Given** a Pokemon that used Aqua Ring, **When** later turns are predicted, **Then** it heals 1/16 of its max HP at each turn's end.
6. **Given** Ingrain or Aqua Ring already active on its user, **When** used again, **Then** it fails.
7. **Given** a Pokemon that used Wish, **When** the end of the next turn is predicted, **Then** the Pokemon then in its position heals by
   the game's amount; a second Wish while one is pending fails.
8. **Given** Dream Eater against an awake target, **When** predicted, **Then** it fails and deals no damage. **Given** a sleeping target,
   **Then** it deals its damage and heals its user half of the damage dealt, rounded as in the game.
9. **Given** a Big Root holder, **When** Leech Seed's drain, Ingrain, Aqua Ring or Dream Eater heals it, **Then** the heal is raised as
   the game raises it; Wish is not raised unless the game raises it.
10. **Given** the end of a turn, **When** several end-of-turn effects apply (weather, Leftovers, Black Sludge, Leech Seed, Ingrain, Aqua
    Ring, Wish, poison, burn), **Then** they apply in the game's order.
11. **Given** the trainer AI's predicted choice inside the search, **When** the prediction's state differs from the live battle (a
    seed, a root, a ring), **Then** the AI's prediction reads the predicted state, as the real AI would on that turn.
12. **Given** the knob `drainHeal=0`, **When** set, **Then** the player behaves exactly as today, whatever the live battle state.
13. **Given** v1 and v2, **When** they play, **Then** they behave exactly as today (the model is v4 only).

---

### User Story 2 - The battles match the game (Priority: P1)

The battles run in the engine. Each rule the player now models is compared with the game's code, so the player and the battle agree
with the game.

**Why this priority**: a player that models the game's rule is wrong if the battle applies another one; the measurement would then be
of neither (constitution Principles I and II).

**Independent Test**: the comparison per rule, recorded; a constructed battle for any rule that is corrected.

**Acceptance Scenarios**:

1. **Given** each modelled rule (story 1, scenarios 1 to 10), **When** the engine's handling is compared with the decomp, **Then** it is
   confirmed equal, corrected through the engine patch layer when it can occur in a gauntlet with an allowed team (with a ledger entry
   and a test), or recorded as accepted with its impact.

---

### User Story 3 - The change is measured reference-first (Priority: P2)

The model changes play only for a team that carries one of the five moves. It is measured on a constructed team that carries them,
and the standing teams are shown to be unaffected.

**Why this priority**: a change to the player's strength is a change to the measurement and is made reference-first (constitution
Principles VI and VII).

**Independent Test**: paired gauntlets under Shift on fresh seeds; identity runs on the standing teams.

**Acceptance Scenarios**:

1. **Given** a constructed check team of allowed species carrying the five moves (with a way to put a foe to sleep for Dream Eater)
   at obtainable sources, **When** 2,000 paired gauntlets are played with the model on and off, **Then** the clear rates, the
   discordant pairs, the p-value, the losing trainer per side and how often each move was used are recorded, and the model shows no
   supported loss (two-sided, 0.05). A supported loss stops the feature at a report to the owner.
2. **Given** the benchmark team and today's B2 winner, which carry none of the five moves, **When** they play with the model on and
   off on the same seeds, **Then** the battle logs are identical. The reference team's Gardevoir knows Wish (found in T012), so the
   reference team is measured like the check team (scenario 1), not by identity.
3. **Given** the measurement is done, **When** the README is updated, **Then** it states what changed, on which team, and the speed cost
   in plain terms.

---

### User Story 4 - Accepted on both codes (Priority: P3)

The usual acceptance runs compare the branch with `main`.

**Why this priority**: confirms the change did not affect the search and records that the measurement did not move.

**Independent Test**: the acceptance script's output on both codes.

**Acceptance Scenarios**:

1. **Given** the optimizer is not changed, **When** the 36-member candidate snapshot is taken on both codes, **Then** it is identical.
2. **Given** the B2 quick search on both codes, **When** compared, **Then** the winner and its levels are identical, and the identity
   evaluation of 014's B2 team is identical apart from code-version fields (no offered set carries the five moves). The reference
   team's identity evaluation differs (its Gardevoir's Wish) and is reported.
3. **Given** the final code, **When** the replay test's v4 entry is checked, **Then** it changes (the replay set includes the reference
   team and its Wish), so it is re-recorded with the reason; v1, v2 and v4 with `drainHeal=0` match the old fixture.

### Edge Cases

- **The seeder switches out**: the seed stays on the foe; the heal goes to whichever Pokemon is in the seeder's position.
- **The seeded Pokemon faints from the drain**: it faints at that point in the end of turn, as in the game.
- **The seeder's position is empty** (its Pokemon fainted earlier that turn): the game's rule from the decomp applies.
- **A rooted Pokemon faints**: its replacement is free to switch.
- **A rooted Pokemon at the Shift prompt** (the foe fainted): it may be swapped out, as in the game.
- **Wish's user faints or switches before the wish lands**: the Pokemon then in the position receives it, by the game's rule.
- **Dream Eater against a target that wakes this turn**: it fails if the target is awake when Dream Eater executes.
- **Sleep from Rest or Yawn**: counts as asleep for Dream Eater, as in the game.
- **The search horizon**: a heal that keeps paying past two turns is seen for at most two turns of the look-ahead; the value of later
  turns is invisible, as for every move today. Valuing them is deferred to the v4 retune (owner, clarify 2026-12-04).
- **Leech Seed against a foe with a substitute**: Substitute is not modelled (dropped); no League Pokemon uses it.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: v4's prediction MUST carry, per active Pokemon, whether it is seeded (and by which position), rooted, and ringed, and per
  side a pending wish with its turns and amount; these MUST be set by the moves with the game's success and failure rules and cleared
  by the game's rules (switching, fainting).
- **FR-002**: At each predicted turn's end, Leech Seed, Ingrain, Aqua Ring and Wish MUST apply with the game's amounts, rounding,
  minimums, immunities (Grass, Magic Guard, Liquid Ooze) and order relative to the other end-of-turn effects.
- **FR-003**: Dream Eater MUST fail against a target that is not asleep when it executes and MUST heal its user half of the damage dealt,
  rounded as in the game.
- **FR-004**: Big Root MUST raise the heals the game raises (Leech Seed's drain, Ingrain, Aqua Ring, Dream Eater), by the game's amount,
  under the existing `bigRoot` knob as well as the new one.
- **FR-005**: A rooted Pokemon MUST NOT be offered a voluntary switch by the player, at the root or in the look-ahead. The Shift swap
  after a KO stays available, as in the game (the Shift prompt has no trap check).
- **FR-006**: The trainer AI's prediction inside the search MUST read the predicted seed, root and ring state.
- **FR-007**: The model MUST have a v4 knob `drainHeal` that turns it off. With the knob off, decisions MUST equal today's whatever the
  live battle state. The default MUST be on once the player check passes. New signature content MUST appear only in branches where the
  new state is set.
- **FR-008**: v1, v2 and greedy MUST be unchanged; greedy's need for no change is confirmed and recorded.
- **FR-009**: Each modelled rule MUST be compared with the decomp, with one of three outcomes (035's rule): equal; corrected through the
  engine patch layer when it can occur with an allowed team, with a ledger entry and a test; or recorded as accepted with its impact.
- **FR-010**: The player check (story 3) MUST run on a constructed check team of allowed species with obtainable moves, and on the
  reference team (its Gardevoir knows Wish): 2,000 paired gauntlets each under Shift on fresh seeds, model on against off, with a
  pairing control; the identity of the benchmark team and today's B2 winner with the model on MUST be shown. A second fresh set runs if the first leans against the model at p below 0.2. A supported loss (alpha 0.05) stops the
  feature at a report to the owner.
- **FR-011**: Acceptance on both codes (story 4) MUST show an identical candidate snapshot, an identical B2 quick winner and levels,
  and an identical identity evaluation of 014's B2 team; the reference team's identity evaluation is expected to differ (Wish) and
  is reported, not treated as a defect.
  Runs are alone on the machine, with times in Eastern. The merge gate is the Node suite plus the full pytest suite.
- **FR-012**: The README MUST state what the player now models and the check's result (Principle VII); the player's KNOWN GAPS list
  MUST be updated; FUTURE-FEATURES MUST record 041 as done.

### Key Entities

- **Predicted drain and heal state**: per active Pokemon, seeded (with the seeder's position), rooted, ringed; per side, a pending wish
  (turns left, amount). Part of each predicted battle state.
- **Drain and heal rules**: each game rule, with its decomp reference and its engine comparison outcome.
- **Check team**: a constructed team of allowed species carrying the five moves, used for the paired check.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every constructed case in story 1 matches the game's rule exactly, and the knob off restores today's behaviour.
- **SC-002**: v1, v2 and v4 with the knob off reproduce the replay fixture exactly.
- **SC-003**: On the check team, the player with the model clears at least as often as without it (no supported loss over 2,000 pairs
  on fresh seeds).
- **SC-004**: The benchmark team's and today's B2 winner's battle logs are identical with the model on and off; on the reference team
  the model shows no supported loss.
- **SC-005**: Every modelled rule has a recorded engine comparison; no difference that can occur with an allowed team is left
  uncorrected unless recorded as accepted with its impact.
- **SC-006**: The Node suite and the full pytest suite pass on the final code; B2 quick's winner and levels are identical on both codes.
- **SC-007**: The player's speed on the standing teams is not measurably changed (the new state is absent there); on the check team the
  cost is recorded.

## Assumptions

- No League Pokemon uses any of the five moves (League parties, 2026-12-04), so only the user's side sets these states in a gauntlet;
  the foe side is modelled anyway, by the same rules, for completeness and for the AI's view.
- Allowed learners exist (learnsets, 2026-12-04): Leech Seed (Torterra, Cherrim), Ingrain (Abomasnow, Carnivine, Tangrowth), Aqua Ring
  (Azumarill, Lumineon, Mantine, Milotic, Seaking, Vaporeon), Wish (Gardevoir), Dream Eater (34 species by TM). Pre-evolution learners
  may also be used (owner, 2026-12-04), with the delayed-evolution note; the check team's sources are fixed in the plan.
- The two-turn horizon undervalues a heal that pays over many turns. This feature adds no value for turns past the horizon; that
  question belongs to the v4 retune (owner, 2026-12-04).
- Baton Pass, Substitute and hazards are out of scope.
- No item or move is offered by this feature; the optimizer is unchanged.
