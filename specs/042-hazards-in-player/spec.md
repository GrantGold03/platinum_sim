# Feature Specification: Entry hazards in the battle player (Stealth Rock and Toxic Spikes)

**Feature Branch**: `042-hazards-in-player`

**Created**: 2026-12-05

**Status**: Draft

**Input**: User description: "Status-move work, feature three of five (owner 2026-12-04: 040 weather (merged), 041 drains and
over-time heals (merged 2026-12-04, 1eb9ca7), 042 entry hazards Stealth Rock and Toxic Spikes, 043 offer status moves by each species'
role, 044 offer the rest with their items; then the v4 retune; Substitute dropped; Spikes skipped because no allowed species learns it
outside egg moves). 042: the battle player models the entry hazards Stealth Rock and Toxic Spikes that the player's own team sets on
the League's side. Today both are modelled as having no effect. Model each rule, checked against the decomp and the engine, every
engine difference ledgered and League-relevant ones corrected; the state carried in the look-ahead and the AI's view; whether to
value the entries still to come is a clarify question; a v4 knob `hazards=0` for the reference arm; v1/v2 unchanged; replay
byte-identical with the knob off; the standing teams carry neither move and must play byte-identically with the knob on (checked from
the team files before relying on it); a constructed check team, 2,000 paired gauntlets under Shift on fresh seeds, with a pairing
control, move-use counts and the per-trainer tally; pre-evolution moves (Roserade's Toxic Spikes through Roselia at Lv 28) may be
used, with the delayed-evolution note in the report; acceptance on both codes; greedy unchanged. Out of scope: Spikes, offers (043,
044), Substitute, Rapid Spin by the player's team, Baton Pass, the retune." (Full text in the session record of 2026-12-05.)

## Overview

The owner scoped the status-move work on 2026-12-04: 040 weather (done), 041 drains and over-time heals (done), 042 Stealth Rock and
Toxic Spikes (this one), 043 the optimizer offers status moves by each species' role, 044 the remaining offers with their items, then
the v4 retune.

The simulated player looks two turns ahead. Two entry hazards are misread today:

| Move | What it does in the game | How the player reads it today |
|---|---|---|
| Stealth Rock | sets rocks on the foe's side; every foe Pokemon that enters afterwards loses a share of its max HP that depends on how weak it is to Rock (1/8 at neutral, up to 1/2 at four times weak) | no effect |
| Toxic Spikes | sets one or two layers on the foe's side; a grounded foe that enters is poisoned (one layer) or badly poisoned (two); a grounded Poison type that enters removes them | no effect |

The League's parties (read 2026-12-05 from the game data) decide what the hazards are worth:

- **Stealth Rock**: Aaron's Yanmega and Vespiquen are four times weak (each loses half its max HP on entry); Flint's Houndoom,
  Flareon, Rapidash and Magmortar and Cynthia's Togekiss are twice weak (a quarter). Bertha's Pokemon, Bronzong, Gallade, Lucario and
  Garchomp resist it.
- **Toxic Spikes**: no effect on airborne Pokemon (Yanmega, Vespiquen, Gliscor, Bronzong, Togekiss) or Steel types (Scizor, Bronzong,
  Lucario); Aaron's Drapion and Cynthia's Roserade are grounded Poison types and remove the layers when they enter. Marvel Scale
  (Milotic) is raised by poison; Synchronize (Espeon, Alakazam) and Natural Cure (Roserade) are abilities that interact with status.
- **No League Pokemon sets or removes hazards**: none knows Stealth Rock, Spikes, Toxic Spikes, Rapid Spin or Defog. So only the
  League's side ever holds hazards, and only the player's team sets them.
- **League Pokemon can enter more than once**: Aaron's Yanmega knows U-turn, and the trainer AI switches voluntarily under its own
  rules. Every trainer carries Full Restores, which cure poison.

No standing team (the benchmark team, the reference team, today's B2 winner) carries either move (team files and replay fixtures
searched 2026-12-05, with a positive control), and the optimizer offers neither yet. So today's measured levels cannot change through
this feature; it prepares a player that understands the hazards before 043 offers them (the owner's example: Blissey with Stealth
Rock).

## Clarifications

### Session 2026-12-05

- Q: Should the player count Stealth Rock and Toxic Spikes damage on League Pokemon that enter after its two-turn look-ahead? → A:
  Yes (owner). When the player scores a position, it adds the hazard's effect on each League Pokemon still to come, counted once
  each: the exact rock damage, and the poisoning unless a grounded Poison type that would clear the layers is still in the back. No
  tuned weight in 042. Owner's note (2026-12-05): this value may need tuning during the v4 retune; it is listed there.
- The rest of the scan found no critical ambiguity: the scope and order are the owner's decisions of 2026-12-04, and the measurement,
  merge and default-on rules follow 041.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The player predicts what the hazards do (Priority: P1)

A team carrying Stealth Rock or Toxic Spikes is played by a player that knows what each does, when it fails, and what happens to each
League Pokemon that enters afterwards, so it sets them when they are worth a turn and not when they are not.

**Why this priority**: it is the feature. Without it, the player treats both moves as wasted turns and never sets them.

**Independent Test**: constructed battle states in which the player's predicted outcome is compared with the game's rules for each
case below; no measurement needed.

**Acceptance Scenarios**:

1. **Given** the League's side has no rocks, **When** the player predicts its Stealth Rock, **Then** the rocks are set; a second
   Stealth Rock fails.
2. **Given** rocks on the League's side, **When** a League Pokemon enters in a predicted state (a replacement after a faint, a
   replacement chosen at the Shift prompt, or a voluntary switch), **Then** it loses max HP × its Rock weakness / 8, with the game's
   rounding and minimum, and can faint from it; Magic Guard prevents it. (U-turn's switch is not predicted by the player, a known gap;
   the engine applies the hazards after it.)
3. **Given** the League's side has no layers, one layer, or two, **When** the player predicts its Toxic Spikes, **Then** the layer count
   rises to one, then two; a third use fails.
4. **Given** one layer (or two), **When** a grounded League Pokemon that is not Poison or Steel and has no status enters, **Then** it is
   poisoned (or badly poisoned); an airborne one (Flying type or Levitate) is unaffected; a Steel type is unaffected; an already
   statused one keeps its status; any other immunity the game applies is applied.
5. **Given** layers on the League's side, **When** a grounded Poison type enters (Drapion, Roserade), **Then** all layers are removed
   and it is not poisoned.
6. **Given** a hazard on the League's side, **When** the player compares moves, **Then** the hazard's effect on entries inside the
   look-ahead counts in the comparison, and so does its effect on each League Pokemon still in the back, counted once each (the
   exact rock damage; the poisoning unless a grounded Poison type that would clear the layers is still in the back).
11. **Given** rocks set and League Pokemon still in the back, **When** a position at the end of the look-ahead is scored, **Then**
    each unfainted League Pokemon that has not yet entered adds the rock damage it will take once; one that already took the rocks
    and is in the back adds nothing more (re-entries are not counted ahead).
7. **Given** a poisoned or badly poisoned League Pokemon that entered over Toxic Spikes, **When** later turns are predicted, **Then**
   the poison follows the rules already modelled (the damage each turn, Marvel Scale, Full Restore). Synchronize does not act on
   poison from a hazard entry except after Roar or Whirlwind, which no team carries (research H2i); Roserade is never poisoned by the
   layers because it removes them (H2h).
8. **Given** the trainer AI decides its move with hazards on its side, **When** the player predicts the AI's choice, **Then** the AI's
   view of the battle includes the hazards the player predicts.
9. **Given** the knob set to off, **When** the player decides, **Then** its decisions are exactly today's.
10. **Given** a state with no hazard set, **When** the player decides with the knob on, **Then** nothing it computes differs from
    today's.

---

### User Story 2 - The engine matches the game on the hazards (Priority: P1)

The battle engine applies Stealth Rock and Toxic Spikes as the game does, on every case the League can produce.

**Why this priority**: the measured levels come from the engine; the player's model is only as useful as the engine it predicts.

**Independent Test**: constructed engine battles for each rule, compared with the rule read from the game's code.

**Acceptance Scenarios**:

1. **Given** each rule in Story 1 (the damage per Rock weakness and its rounding, the failures, the layers, the immunities, the
   removal by a grounded Poison type, the order against other entry effects and abilities), **When** run in the engine, **Then** the
   result matches the game's code, or the difference is recorded in the divergence ledger; a difference a League battle can reach is
   corrected.
2. **Given** a difference no League battle can reach, **When** found, **Then** it is recorded as accepted with the reason.

---

### User Story 3 - Measured reference-first (Priority: P2)

The player with the model is measured against the player without it on a team that carries both moves, and on the standing teams.

**Why this priority**: the model changes the measurement for teams that carry the moves (constitution Principles VI and VII); a loss
stops the feature.

**Independent Test**: paired gauntlets with the knob on and off, same seeds per pair.

**Acceptance Scenarios**:

1. **Given** a constructed check team of allowed species with obtainable moves, carrying Stealth Rock and Toxic Spikes and validated by
   the legality code, **When** 2,000 paired gauntlets run under Shift on fresh seeds with the model on and off, **Then** the clear rates,
   discordant pairs, p value, per-trainer losses, the uses of each hazard move per side, and the speed are recorded, after a pairing
   control with 0 discordant pairs. No supported loss is allowed.
2. **Given** the standing teams (the benchmark team, the reference team and today's B2 winner), **When** they play with the model on
   and off on the same seeds, **Then** every battle log is identical, and the speed is unchanged. Before relying on this, the team files
   are checked for both moves.

---

### User Story 4 - Accepted on both codes (Priority: P3)

The optimizer's results are unchanged, because no offered set carries either move.

**Why this priority**: the merge rule.

**Independent Test**: the acceptance script on both codes.

**Acceptance Scenarios**:

1. **Given** the candidate snapshot on both codes, **When** compared, **Then** it is identical.
2. **Given** the B2 quick search on both codes, **When** compared, **Then** the winner and its levels are identical, and the identity
   evaluations are identical apart from code-version fields.
3. **Given** the final code, **When** the replay test is checked, **Then** every entry matches (the replay teams carry neither move).

---

### Edge Cases

- A League Pokemon faints from Stealth Rock on entry: the next replacement enters at once (and takes the rocks too); the Shift prompt
  follows the game's rule for a faint at that point.
- Both a hazard and the player's Shift-prompt switch happen in one replacement: the player's Pokemon enters first, then the League's,
  then the hazards on the League's side apply (the order recorded for Shift in FUTURE-FEATURES).
- A League Pokemon re-enters after U-turn or a voluntary switch: it takes the rocks again; it is poisoned again only if it has no
  status.
- A badly poisoned Pokemon from two layers switches out and back in: the bad-poison counter follows the game's rule.
- Toxic Spikes on a Pokemon holding a status-curing berry, or with Natural Cure switching out: the game's rules, as far as the League
  carries them.
- Full Restore on a poisoned League Pokemon: cures it; the trainer AI's item rules already decide when.
- A hazard set while the League's last Pokemon is in: no further entry is possible; the hazard has no value.
- Synchronize (Espeon, Alakazam) poisoned by Toxic Spikes: in the game it passes plain poison to the player's Pokemon only when Roar or
  Whirlwind dragged it in; the engine never does. No team carries either move; ledgered as accepted (research H2i).
- Magic Guard in the League: none (checked); the rule is still modelled.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The player MUST carry, in each predicted state, whether rocks are set on each side and the number of Toxic Spikes layers
  on each side, and MUST read them from the live battle at the root.
- **FR-002**: The player MUST predict Stealth Rock and Toxic Spikes as the game applies them: setting, failure, the entry damage and
  poisoning, the immunities, the removal of layers by a grounded Poison type, and the order against other entry effects (Story 1).
- **FR-003**: Every League entry the player predicts (a replacement after a faint, a Shift-prompt replacement, a voluntary switch)
  MUST apply the hazards on the League's side. U-turn's switch is not predicted (an existing gap); the engine applies the hazards
  after it.
- **FR-004**: The trainer AI's view of the battle, as the player predicts it, MUST include the predicted hazards.
- **FR-005**: When scoring a position at the end of its look-ahead, the player MUST count each unfainted League Pokemon that has not
  yet entered as entering once: with rocks set, the exact rock damage it will take (capped by its HP); with layers set, its poisoning
  (or bad poisoning) if it would be affected, unless a grounded Poison type that would remove the layers is still in the back. No
  tuned weight is applied (clarify, 2026-12-05); the retune may add one.
- **FR-006**: The model MUST sit behind a v4 knob that, when off, gives exactly today's decisions; v1 and v2 never read it; the default
  turns on only after the check (Story 3) passes.
- **FR-007**: A state without hazards MUST give the same computations as today with the knob on (the standing teams play
  byte-identically).
- **FR-008**: Every difference between the engine and the game on these rules MUST be recorded in the divergence ledger; a difference
  a League battle can reach MUST be corrected.
- **FR-009**: The player check (Story 3) MUST use a constructed team of allowed species with obtainable moves carrying both hazard
  moves, validated by the legality code: 2,000 paired gauntlets under Shift on fresh seeds, with a pairing control, the per-trainer
  tally and the move-use counts.
- **FR-010**: A move that only a pre-evolution learns (Roserade's Toxic Spikes through Roselia at Lv 28) MUST be accepted by the
  legality code for the check team, and the report for a team carrying it MUST say that evolution is delayed to that level. If the
  existing move source does not carry the note to the report, that is fixed here only as far as the check team needs; offering such
  moves stays with 043 and 044.
- **FR-011**: Acceptance on both codes MUST show an identical candidate snapshot, an identical B2 quick winner and levels, and
  identical identity evaluations apart from code-version fields.
- **FR-012**: The README MUST say what the player now knows about hazards, the check team's result and move-use counts, that the
  standing teams are unchanged, and any accepted engine difference.
- **FR-013**: The greedy player MUST be unchanged.

### Key Entities

- **Hazard state of a side**: rocks set (yes or no); Toxic Spikes layers (0, 1 or 2). Only the League's side can hold hazards in
  practice; the model carries both sides.
- **Entry**: a League Pokemon entering the field, by any of the four routes in FR-003; the point where the hazards apply.
- **Check team**: a constructed, legal team carrying both moves, used only for measurement.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every Story 1 scenario has a constructed test that passes, and every Story 2 rule has an engine test that agrees with
  the game's code or a ledger entry.
- **SC-002**: With the knob off, every battle log on the standing teams and the check team equals `main`'s; the replay matches.
- **SC-003**: On the check team, the model shows no supported loss over 2,000 paired gauntlets (and over a second, pooled set if the
  first leans against it at p below 0.2).
- **SC-004**: The standing teams' battle logs are identical with the model on and off.
- **SC-005**: The ledger lists every engine difference found, each with a reason and a decision.
- **SC-006**: Acceptance on both codes passes the merge rule (FR-011).
- **SC-007**: The standing teams' speed with the model on is within the run-to-run noise of the speed with it off, measured in both
  orders.

## Assumptions

- Only the player's team sets hazards in any League battle (no League Pokemon knows a hazard move); the model still carries both
  sides so the AI's view is complete.
- The look-ahead stays two turns. Entries after it are valued once per League Pokemon still to come (clarify); re-entries (U-turn,
  voluntary switches) and Full Restore on poison are not counted ahead, so the count is a floor for rocks and an estimate for
  poison.
- The constructed check team follows 041's pattern: the 041 check team or B4 with members swapped for a Stealth Rock setter among the
  allowed TM76 learners and a Toxic Spikes user (Roserade through Roselia, Tentacruel or Drapion), whichever validates.
- The measurement method, the merge rule, the default-on rule and the working rules follow 041.
- Rapid Spin, Defog and Spikes are not used by anyone in these battles (the League's parties; out of scope for the player's team).
