# Feature Specification: Weather in the battle player

**Feature Branch**: `040-weather-in-player`

**Created**: 2026-12-04

**Status**: Draft

**Input**: User description: "Status-move work, feature one of four (owner 2026-12-04: 040 weather in the player, 041 drains and
over-time heals, 042 offer status moves by each species' role, 043 offer the rest with their items; then the v4 retune). 040: the
battle player (expectimax2-v4) models weather inside its two-turn search. Today weather never changes or expires in the search
(sim/policy/expectimax2.mjs KNOWN GAPS): Sunny Day, Rain Dance, Sandstorm and Hail have no modelled effect, and the damage table reads
the live battle's weather. The League uses Sunny Day (Flint) and Sandstorm (Bertha); Bertha's Hippowdon has Sand Stream. Model, each
checked against the decomp (pokeplatinum): the four weather moves set weather for 5 turns (fail if the same weather is already up), the
weather rocks (Damp, Heat, Smooth, Icy Rock) extend to 8, the weather abilities on entry (Drizzle, Drought, Sand Stream, Snow Warning:
permanent in Gen 4) on a modelled switch-in, the countdown and expiry at end of turn, Cloud Nine / Air Lock; the damage effects through
the shared damage code (Fire/Water x1.5/x0.5, Solar Beam's power in rain/sand/hail and no charge in sun, Weather Ball, Rock types'
Special Defense in sand if Gen 4 has it), accuracy (Thunder in rain and sun, Blizzard in hail if Gen 4), the weather heals (Synthesis,
Moonlight, Morning Sun 2/3 in sun and 1/4 in other weather), the residual damage already modelled (sand, hail), and the weather
abilities the League or the candidates use (Swift Swim, Chlorophyll, Rain Dish, Ice Body, Dry Skin, Solar Power, Hydration, Leaf Guard,
Sand Veil, Snow Cloak; exact list from the decomp and the League parties). Light Clay (8-turn Reflect / Light Screen; the player models
screens at 5 turns today) is modelled too. A v4 knob weather=0 restores today's reading for the reference arm; v1/v2 unchanged; replay
byte-identical with the knob off; new signature or damage-key content only when weather differs from today's reading. Engine-vs-game
differences checked, ledgered, League-relevant ones corrected. Player check under Shift on fresh seeds on Flint and Bertha fights (and a
team with a weather user or Light Clay holder if one is needed). Nothing is offered yet (the optimizer's offers are 042 and 043);
greedy unchanged. Out of scope: drains (041), Substitute and hazards (041), offering moves or items (042, 043), the retune."

## Overview

The owner scoped the status-move work on 2026-12-04 as four features: 040 (this one), 041 (drains and over-time heals), 042 (the
optimizer offers status moves by each species' role) and 043 (the remaining offers, with their items). The v4 retune follows.

The simulated player predicts two turns ahead. Today, inside that prediction, the weather is frozen at whatever the live battle shows:
- a weather move (Sunny Day, Rain Dance, Sandstorm, Hail) is scored as doing nothing;
- weather never runs out;
- a Pokemon whose ability sets weather on entry changes nothing when the player predicts it switching in.

The League uses weather in two fights, read from the League parties on 2026-12-04:

| Trainer | Weather source | Weather-dependent moves in the party |
|---|---|---|
| Flint | Sunny Day (Houndoom, Rapidash) | Fire moves on every member; Solar Beam (Rapidash, Magmortar) |
| Bertha | Sandstorm (Whiscash, Golem); Sand Stream (Hippowdon, on entry) | none; sand chips non-Rock/Ground/Steel Pokemon and helps Rock types |

So the player misjudges exactly the moments when Flint's Fire moves are about to hit 1.5 times as hard, Flint's Solar Beam is about to
skip its charge turn, or Bertha's sand is about to start or end. This feature closes that gap. It also models Light Clay and the weather
rocks, which lengthen screens and weather, so that 043 can offer them to a player that already understands them.

Nothing new is offered to the user's team in this feature.

## Clarifications

### Session 2026-12-04

- The clarify scan found no critical ambiguity, so no question was asked. The scope and order come from the owner's decisions of
  2026-12-04. The measurement follows feature 030 (a player change in play for every team: three check teams, then acceptance on both
  codes). The default-on rule (on once the check shows no supported loss) follows 033 to 037. The rules marked "if Gen 4" are settled
  from the decomp in the plan, with the game's rule as the requirement.
- Analyze (2026-12-04) fixes applied: the "if Gen 4" points are settled from the decomp (research R1: Blizzard in hail and Rock SpD in
  sand are both Gen 4); the edge cases state the game's resolved rules; the plan's task count is 18. Where the engine differs from the
  game (W2, W9), the player follows the game, as for every rule; both differences are out of League play and ledgered.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The player predicts weather (Priority: P1)

When the simulated player looks ahead, a weather move sets the weather for its turns, a weather ability sets it on entry, the weather
counts down and ends, and every effect of the weather the game applies (damage, accuracy, charge turns, heals, residual damage, speed and
other ability effects) uses the weather at that point in the prediction, not the live weather.

**Why this priority**: the player plays Flint and Bertha with a wrong picture today; the levels it reports for those fights are
measured with a misjudging player (constitution Principle VII).

**Independent Test**: unit tests on constructed battle states; the replay test with the knob off; the player check (story 3).

**Acceptance Scenarios**:

1. **Given** no weather and a Pokemon using Sunny Day, **When** the player predicts the turn, **Then** sun is up for 5 turns
   counting that one (the game's count), and a Fire move later in the prediction does 1.5 times the damage, a Water move half.
2. **Given** sun already up, **When** a Pokemon uses Sunny Day, **Then** the move fails and the remaining turns do not change.
3. **Given** a weather move used by a holder of the matching rock, **When** predicted, **Then** the weather lasts 8 turns.
4. **Given** weather with one turn left, **When** the turn's end is predicted, **Then** the weather ends and the next turn has none.
5. **Given** a predicted switch-in of a Pokemon with Drizzle, Drought, Sand Stream or Snow Warning, **When** it enters, **Then** that
   weather starts with no end (Gen 4).
6. **Given** a Pokemon with Cloud Nine or Air Lock on the field, **When** any weather effect would apply, **Then** none applies.
7. **Given** sun, **When** Solar Beam is used, **Then** it fires on the same turn. **Given** rain, sand or hail, **Then** it still
   charges and its power is halved.
8. **Given** each weather, **When** Thunder, Blizzard, Weather Ball, Synthesis, Moonlight or Morning Sun is
   predicted, **Then** the accuracy, type, power or heal is the game's.
9. **Given** the weather abilities that matter to the League or the candidates (the exact list is fixed in the plan from the decomp and
   the League parties), **When** their weather is up, **Then** their effect is the game's.
10. **Given** a Light Clay holder using Reflect or Light Screen, **When** predicted, **Then** the screen lasts 8 turns instead of 5.
11. **Given** the trainer AI's predicted choice inside the search, **When** the weather in the prediction differs from the live
    weather, **Then** the AI's prediction reads the prediction's weather, as the real AI would on that turn.
12. **Given** the knob `weather=0`, **When** set, **Then** the player behaves exactly as today, whatever the live battle state.
13. **Given** v1 and v2, **When** they play, **Then** they behave exactly as today (the model is v4 only).

---

### User Story 2 - Weather in the battles matches the game (Priority: P1)

The battles themselves run in the engine. Each weather rule the player now models is checked against the game's code, so the player
and the battle agree with the game.

**Why this priority**: a player that models the game's rule exactly is wrong if the battle applies a different one; the measurement
would then be of neither (constitution Principles I and II).

**Independent Test**: the comparison per rule, recorded; a constructed battle for any rule that is corrected.

**Acceptance Scenarios**:

1. **Given** each modelled rule (story 1, scenarios 1 to 10), **When** the engine's handling is compared with the decomp, **Then** it is
   either confirmed equal, corrected through the engine patch layer when it can occur in League play (with a ledger entry and a test),
   or recorded as accepted with its impact.

---

### User Story 3 - The change is measured reference-first (Priority: P2)

Flint and Bertha are in every gauntlet, so the weather model is in play for every team, and the levels the tool reports may move
(as with flinch in feature 030). The change is measured before anything depends on it: the player with the model against the player
without, on the same battles, for three standing teams.

**Why this priority**: a change to the player's strength is a change to the measurement and is made reference-first (constitution
Principles VI and VII); it must not make play worse.

**Independent Test**: paired gauntlets under Shift on fresh seeds on the reference team, the benchmark team and the B2 winner, 2,000
pairs each, with a pairing control (the same player against itself, zero differences) and a conditions control (a known team's clear
rate matches the optimizer's own measurement).

**Acceptance Scenarios**:

1. **Given** each of the three teams, **When** 2,000 paired gauntlets are played with the model on and off, **Then** the clear rates,
   the discordant pairs, the p-value, and the Flint and Bertha results are recorded, and the model shows no supported loss (two-sided,
   0.05). A supported loss on any team stops the feature at a report to the owner.
2. **Given** the measurement is done, **When** the README is updated, **Then** it states the change in clear rate per team and the speed
   cost in plain terms.

---

### User Story 4 - Accepted on both codes (Priority: P3)

The usual acceptance runs compare the branch with `main`: the B2 quick search, equal-level pairs and the optimizer's candidate
snapshot.

**Why this priority**: confirms the measurement change did not break the search, and records what it changed.

**Independent Test**: the acceptance script's output on both codes.

**Acceptance Scenarios**:

1. **Given** the optimizer is not changed, **When** the candidate snapshot of 36 members is taken on both codes, **Then** it is identical.
2. **Given** the B2 quick search on both codes, **When** the winners are compared at equal levels over 2,000 pairs, **Then** the branch
   shows no supported loss and an expected average final level at most 1.0 above `main`'s; a winner that differs is reported with the
   reason.
3. **Given** the identity evaluations, **When** compared, **Then** they are expected to differ (weather changes play), and each
   difference is reported, not treated as a defect.
4. **Given** the final code, **When** the replay test's v4 entries are recorded again with the model on, **Then** the change is recorded
   with its reason, and v1, v2 and the knob-off v4 match the old fixture exactly.

### Edge Cases

- **Two weather setters in one turn**: the later one in the turn order wins, as in the game.
- **Weather set by a move that misses or fails**: no change.
- **Permanent ability weather replaced by a weather move**: a different weather move replaces it with the move's turns; the same
  weather fails, except Hail against Snow Warning's hail, which succeeds (research R1, W1 and W2).
- **Weather ending and residual damage on the same turn**: on the turn the weather ends there is no sand or hail damage and no
  weather-ability effect (research R1, W4).
- **A Pokemon with Cloud Nine switching out**: the weather's effects apply again while it remains up.
- **The search horizon**: weather turns beyond two turns are counted but not looked past; a weather move's later value is invisible
  beyond the horizon, as for every move today.
- **Live weather with an unknown remaining count**: the player reads the remaining turns from the battle; ability weather has none.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: v4's prediction MUST carry the weather and its remaining turns as part of the predicted battle state, set by weather
  moves (5 turns, 8 with the matching rock; a move fails when the same weather is up) and by weather abilities on a predicted entry (no
  end), counted down and ended at the end of each turn by the game's rule, and suppressed by Cloud Nine and Air Lock.
- **FR-002**: Every weather effect the player computes MUST use the predicted weather: damage (Fire and Water, Solar Beam's power,
  Weather Ball, Rock types' Special Defense in sand if Gen 4 has it), accuracy (Thunder; Blizzard if Gen 4), Solar Beam's charge turn,
  the weather heals, residual damage, and the effects of the weather abilities in the plan's list. The trainer AI's prediction inside
  the search MUST read the predicted weather.
- **FR-003**: Light Clay MUST make the player's predicted Reflect and Light Screen last 8 turns.
- **FR-004**: The model MUST have a v4 knob `weather` that turns it off. With the knob off, decisions MUST equal today's whatever the
  live battle state. The default MUST be on once the player check (FR-007) passes. New signature or damage-key content MUST appear only
  when the knob is on.
- **FR-005**: v1, v2 and greedy MUST be unchanged; greedy's need for no change is confirmed and recorded.
- **FR-006**: Each modelled rule MUST be checked against the decomp, with one of three outcomes (035's rule): equal; corrected through the
  engine patch layer when it can occur in League play, with the ledger entry and a test; or recorded as accepted with its impact.
- **FR-007**: The reference-first player check (story 3) MUST run on the reference team, the benchmark team and the B2 winner: 2,000
  paired gauntlets each under Shift on fresh seeds, model on against off, with a pairing control and a conditions control and the
  Flint and Bertha results reported. A second fresh set runs on a team whose first set leans against the model at p below 0.2. A
  supported loss (alpha 0.05) on any team stops the feature at a report to the owner.
- **FR-008**: The replay fixture's v4 entries MUST be re-recorded with the model on, after the check passes, with the reason recorded.
  v1, v2 and v4 with `weather=0` MUST match the old fixture.
- **FR-009**: Acceptance on both codes (story 4) follows feature 030's protocol: the 36-member candidate snapshot identical; B2 quick on
  both codes with the equal-levels check over 2,000 pairs (no supported loss, expected average final level at most 1.0 above `main`'s);
  the identity evaluations' differences reported. It runs alone on the machine, with times in Eastern. The merge gate is the Node suite
  plus the full pytest suite.
- **FR-010**: The README MUST state what the player now models about weather and, per Principle VII, the check's result; the player's
  KNOWN GAPS list MUST be updated; FUTURE-FEATURES MUST record 040 as done.

### Key Entities

- **Predicted weather**: the weather kind (none, rain, sun, sand, hail) and its remaining turns (a count, or none for ability weather),
  part of each predicted battle state.
- **Weather rules**: each game rule the weather changes, with its decomp reference and its engine comparison outcome.
- **Player check**: paired gauntlets of a fixed team with the model on and off, under Shift, on three standing teams.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every constructed case in story 1 matches the game's rule exactly, and the knob off restores today's behaviour.
- **SC-002**: v1, v2 and v4 with the knob off reproduce the replay fixture exactly.
- **SC-003**: With the model, the player clears each of the three check teams at least as often as without it (no supported loss over
  2,000 pairs each on fresh seeds).
- **SC-004**: Every weather rule has a recorded engine comparison; no League-relevant difference is left uncorrected.
- **SC-005**: The Node suite and the full pytest suite pass on the final code.
- **SC-006**: B2 quick on the branch is not worse than `main`'s at equal levels, and its expected average final level is at most 1.0
  above `main`'s; the candidate snapshot is identical.

## Assumptions

- The weather rocks and Light Clay have pre-Champion copies (to be confirmed from the ledger in the plan). No League trainer holds one,
  and nothing offers them before 043, so their model is covered by unit tests here; their value is measured when 043 offers them.
- The check teams use no weather move, because none is offered yet (a member may still have a weather ability); the check measures
  mainly the player's reading of the League's weather.
- The decomp is the reference for every rule; where the description says "if Gen 4", the plan settles it from the decomp.
- No item or move is offered by this feature; the optimizer is unchanged.
