# Feature Specification: The optimizer offers the field-effect moves with their items (044a)

**Feature Branch**: `044-field-effect-offers`

**Created**: 2026-12-08

**Status**: Draft

**Input**: User description: "044a: the optimizer offers the field-effect status moves with their items. Weather moves (Sunny Day,
Rain Dance, Sandstorm, Hail) paired with their weather rocks (Heat, Damp, Smooth, Icy Rock), and Reflect / Light Screen paired with
Light Clay, as role sets in the 043 role framework (candidates.py status groups, role shapes, run.py role check and role_set_item). A
weather role set re-ranks the member's attacks under its weather (owner's decision 2026-12-08, as 025's item-conditioned sets re-rank
under an item), instead of adding weather as one more utility slot on today's attack choice. The battle player (expectimax2-v4)
already models weather, the rocks, screens and Light Clay (feature 040), so sim/ is unchanged. Keep an off switch that reproduces
main (043), and a merge rule on the B2 quick request like 043's FR-014. The drains, over-time heals, Wish, Dream Eater and Big Root
are 044b, not this feature. The runner-up question waits for the retune (owner)."

## Overview

Feature 043 gave each member a role (Attacker, Bulky attacker, Support) and offered **role sets**: status moves the battle player
models, with the rest of the set filled by the member's best attacks. Each role set is played against the current team after the
level bisection (the **role check**: paired runs, McNemar exact, sequential batches) and adopted only when it clears significantly
more often. 043 left two groups of status moves for 044, which the owner split in two on 2026-12-08. This feature, **044a**, offers
the first group: the moves that change the field for several turns, each held with the item that lengthens it.

| Move | Effect (5 turns; 8 with the item) | Item (copies before the Champion) | Learners among the 88 final-stage allowed species | TM (copies) |
|---|---|---|---|---|
| Rain Dance | rain: Water moves x1.5, Fire moves x0.5, Thunder never misses, Solar Beam weakened | Damp Rock (unlimited) | 72 | TM18 (1) |
| Sunny Day | sun: Fire x1.5, Water x0.5, Solar Beam needs no charge turn, Thunder less accurate | Heat Rock (unlimited) | 66 | TM11 (1) |
| Hail | hail: chip damage to non-Ice Pokemon, Blizzard never misses | Icy Rock (unlimited) | 23 | TM07 (1) |
| Sandstorm | sand: chip damage to non-Rock/Ground/Steel Pokemon | Smooth Rock (unlimited) | 3 (level-up only) | TM37 (none before the Champion) |
| Reflect | the side takes half damage from physical moves | Light Clay (unlimited) | 19 | TM33 (unlimited) |
| Light Screen | the side takes half damage from special moves | Light Clay (unlimited) | 26 | TM16 (unlimited) |

Counted 2026-12-08 from the game data and the availability ledger (`specs/044-field-effect-offers/evidence/offer044a.py`). The weather
effects listed are the ones the battle player already models (feature 040, which checked each against the decomp). The League uses
weather itself: Flint's Sunny Day and Bertha's Sandstorm and Sand Stream. Its moves split 50 physical to 40 special, but Cynthia's
are 5 physical to 18 special.

**The owner's decisions (2026-12-08): a weather re-ranks the attacks of the whole team under it.** A Rain Dance set is not "Rain
Dance plus today's three best attacks": its attacks are chosen again by the same coverage rule with every move valued as the weather
changes it (Water stronger, Fire weaker, Thunder sure to hit), the way feature 025's item-conditioned sets re-rank the attacks under
Wide Lens or Razor Claw. And because the weather is on the field for the whole team, every teammate's attacks are re-ranked under it
too: with a Rain Dance setter on the team, a teammate's Thunder is worth more and its Fire attacks less. A screen changes no attack, so
a screen set keeps today's attack choice for everyone.

The battle player is not changed: it already plays all six moves and the four rocks and Light Clay with their effects (040). Only what
the optimizer offers, and which sets the role check plays, change.

## Clarifications

### Session 2026-12-08

- Q: Where do the field sets go in the role check: after the 043 sets with one extra test per member, competing inside 043's bounds,
  or two per member? → A: after the 043 sets, at most one field set per member, tested only if no 043 set was adopted for that member
  (option A); **and** a weather changes the whole team's move choices, not only the setter's (owner: "If another member has Rain Dance,
  then Thunder becomes more valuable on the team as a whole"). A weather set is therefore tested as a **weather team**: the setter's
  weather set, and every teammate's attacks re-ranked under that weather.
- Q: When several members can set the same weather, should it be tried on each of them, once per team, or only the best weather? →
  A: on at most **two setters per weather per team** (the two best placed). Screens: "it is usually best to have both screens on one
  setter", and **only one screen setter per team**: only one member's screen set is tested (see the next answer for its moves).
- Q: Can an Attacker be the screen setter, given that two screens are two status moves and 043 limits an Attacker to one? → A: yes,
  screens are an exception to the role bound, but carrying both is not a requirement: any member may carry 0, 1 or 2 screens. The
  screen set tested is whichever of Reflect alone, Light Screen alone or both scores best.
- Q: Does "twice per weather" mean two candidate setters with one kept, or that a team may keep two setters of the same weather? →
  A: a team may keep two (option B): after the first setter of a weather is adopted, the second best-placed setter is still tested
  on top of it, as a two-setter team.
- Q: Once one weather is adopted, are the other weathers still tried? → A: no (option A): one weather per team. Weathers are tried in
  order of their scoring value; after an adoption the other weathers are skipped (recorded as skipped).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Each member is offered the field-effect sets it can use (Priority: P1)

The user asks for a team. Each member that can legally learn a weather move or a screen at its level, and for which the move would
matter in the League, is offered one or more **field sets**: the move, held with its item, beside attacks. For a weather set the
attacks are re-ranked under the weather; for a screen set they are the member's usual best attacks. A weather set respects the
member's role bound (043); screens are exempt from it (FR-002).

**Why this priority**: it is the feature's content. Without the offers nothing can be tested or reported.

**Independent Test**: candidate generation only, no battle: for named species at a stated level, the offered field sets, their
items and their attacks are checked against hand-derived expectations.

**Acceptance Scenarios**:

1. **Given** Floatzel (Attacker, learns Rain Dance), **When** its candidates are built, **Then** it is offered a Rain Dance set held
   with Damp Rock whose three attacks are the best coverage under rain (its Water attacks valued x1.5), which may differ from its
   usual best attacks.
2. **Given** a weather whose team value (FR-005: the setter's attacks, its teammates' re-ranked attacks and the League moves it
   changes) is not positive for any setter, **When** the field plan is built, **Then** that weather is not offered (a move that does nothing for the player is never offered,
   Constitution VII).
3. **Given** a member that learns Reflect and Light Screen (Rotom, an Attacker), **When** its candidates are built, **Then** it is
   offered a screen set held with Light Clay holding Reflect, Light Screen or both, whichever scores best, with its usual best attacks
   in the other slots (screens are exempt from the role bound).
4. **Given** a member that can learn Sandstorm only through TM37, **When** its candidates are built, **Then** Sandstorm is not offered
   (no copy before the Champion; the post-game items rule changes that, as for every TM).

---

### User Story 2 - The role check plays the field sets with their items (Priority: P1)

After the level bisection the role check plays each member's field sets, held with their items, against the current team on paired
runs, and adopts one only when it clears significantly more often. An adopted field set changes the team that the descent and the
confirmation use; the report names the move, the item and the re-ranked attacks.

**Why this priority**: an offer that is never played cannot change the advice. The role check is the only judge of whether a field
set helps (FR-019 of 001: not "better" without support).

**Independent Test**: with a fake pool, the role check's order, bounds, items and records are checked; with real battles, one
member's field set is played on a quick run and its record checked.

**Acceptance Scenarios**:

1. **Given** a member with a 043 role set and a field set, **When** the role check runs, **Then** the 043 role sets are tested first
   in their 043 order and bounds, and the field set after them, held with its item.
2. **Given** a Rain Dance setter on a team with a Thunder learner, **When** the role check plays the rain set, **Then** it plays a
   weather team: the setter's rain set and every teammate's attacks re-ranked under rain (the Thunder learner may now carry Thunder),
   and the record lists what changed per member.
3. **Given** a first rain setter adopted, **When** the field phase continues, **Then** the second-placed rain setter is tested on top
   of it, and no other weather is tested.
4. **Given** a field set that needs a single-copy TM another member already uses (TM07, TM11, TM18), **When** the role check reaches
   it, **Then** it is skipped as not buildable and recorded, as 043 does for TM06 and TM76.
5. **Given** a field set adopted, **When** the result is reported, **Then** result.json holds its role-check record and the CSV's
   member rows name its moves and item, and the independent validator passes the team.

---

### User Story 3 - Accepted on both codes (Priority: P2)

The feature is accepted as 043 was: the B2 quick request on `main` and on the branch, the off switch shown to reproduce `main`, and a
check team with a screen or weather user run on both codes, with the extra run time measured.

**Why this priority**: the merge rule and the off switch protect today's results; the measurement says what the feature costs.

**Independent Test**: the acceptance script's comparison mode, which exits non-zero when a rule fails.

**Acceptance Scenarios**:

1. **Given** the B2 quick request, **When** it runs on the branch with the field offers off, **Then** the result equals `main`'s once
   the volatile fields are removed.
2. **Given** the B2 quick request, **When** it runs on the branch with the offers on, **Then** either the result equals `main`'s
   (winner, levels, sets; no field set adopted), or a field set was adopted and the expected average final level is not higher than
   `main`'s.

### Edge Cases

- The League's own weather is already up (Flint's sun, Bertha's sand): the player's model already knows a same-weather move fails and
  a different one replaces it; the offer does not change that.
- A member whose ability sets weather on entry (for example Sand Stream, Snow Warning): it is not offered a move for its own weather,
  which the ability already gives for its whole stay.
- A weather that helps one member hurts another (rain halves a Fire teammate): every teammate's attacks are re-ranked under the
  weather (FR-003a), and the role check plays the whole weather team, so the adoption decision sees the net effect.
- Only one member can carry each of Rain Dance, Sunny Day and Hail by TM (one copy each); level-up and tutor learners are not limited.
- A member with fewer than three legal attacks: the field set holds the attacks it has.
- With `--no-status-offers` (043's switch) every role offer is off, field sets included: the optimizer before 043.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The optimizer MUST offer field sets for the six moves in the Overview only (Rain Dance, Sunny Day, Hail, Sandstorm,
  Reflect, Light Screen), each legal for the member at its level through the legality code, and MUST NOT offer the 044b moves
  (Leech Seed, Ingrain, Aqua Ring, Wish, Dream Eater) or any move the player treats as having no effect.
- **FR-002**: A weather set MUST hold exactly one weather move, held with its rock (Damp Rock, Heat Rock, Icy Rock, Smooth Rock). A
  screen set MUST hold Reflect, Light Screen or both, whichever the scoring rule (FR-005) values highest once the attack each screen
  displaces is counted, held with Light Clay. Weather sets follow the member's role bound from 043 (Attacker 1, Bulky attacker 2,
  Support 4); screens are exempt from it (owner): any member may carry 0, 1 or 2 screens.
- **FR-003**: A weather set's attacks MUST be chosen by the optimizer's coverage rule with every move valued under that weather, as the
  battle player computes the weather's effect on damage and accuracy (040): Fire and Water power, Solar Beam's power and charge turn,
  Thunder's and Blizzard's accuracy. Dead moves are replaced and fillers named as for every set (026, 027).
- **FR-003a**: A weather set MUST be tested as a **weather team**: the setter holds its weather set, and every teammate's attacks are
  re-ranked under the same weather by the same rule, each teammate keeping its status moves (from 043 sets adopted earlier) and its
  held item unless the item no longer acts on its attacks (043's item rule). Teammates' re-ranked sets obey the copy limits and the
  legality code like any set; a teammate that cannot be rebuilt keeps its current set, and the record says so.
- **FR-004**: A screen set's attacks MUST be the member's usual best-coverage attacks (a screen changes no attack).
- **FR-005**: Field moves MUST be chosen by a stated scoring rule over the League's parties (search tuning, named as such in the
  README and every report): a weather by what it changes for the setter's and its teammates' attacks and for the League moves it
  faces (a team value per setter; a weather with no positive value for any setter is not offered); a screen by the
  League damage of its category it would halve (Cynthia weighted 2, as everywhere). A field move that scores nothing is not offered.
- **FR-006**: The role check MUST run in two phases.
  1. **The 043 phase, unchanged**: each member's 043 role sets in slot order, with 043's order, bounds and sequential test.
  2. **The field phase**, after it, on the team that phase leaves, by the same sequential test (batches of the preset's ability-screen
     count, at most 4; adopt at McNemar exact p < 0.05 with the set ahead; stop at p >= 0.5 or when not ahead):
     - **Weathers**, in order of their best scoring value (FR-005). For each weather, its two best-placed setters (by the scoring rule,
       ties to the lower slot), each tested as a weather team (FR-003a): the first against the current team; the second against the
       current team whether or not the first was adopted, so after an adoption it is a two-setter team against the one-setter team.
       Once any weather is adopted, the other weathers are skipped and recorded as skipped: a team keeps at most one weather and at
       most two setters of it.
     - **Screens**: one member only, the best-placed screen setter, with its best screen set (FR-002), against the current team.
  A member whose 043 set was adopted in phase 1 is not a field setter. No member is tested with more than one field set (a member
  adopted as a weather setter is not the screen setter). Sets that cannot be built are skipped and recorded, and the next-placed
  member takes their place.
- **FR-007**: Copy limits MUST hold team-wide (TM07, TM11 and TM18 one copy each; TM37 none); a field set the copies left cannot build
  MUST be skipped and recorded, not counted.
- **FR-008**: An option MUST turn the field offers off; with it, a request MUST give a result identical to `main` after 043 once the
  volatile fields (code versions, timings) are removed. `--no-status-offers` MUST keep reproducing the optimizer before 043.
- **FR-009**: The screen (greedy-v1) MUST be unchanged; field sets are not screened, as role sets are not.
- **FR-010**: result.json MUST record each tested field set (and each skip) with its move, item, attacks, scoring value, team changes
  and role-check record, as 043's role-check entries are recorded; an adopted one is reported like any set in result.json, the CSV and
  the spreadsheet, with its item's source.
- **FR-011**: The README MUST describe the field offers, the re-ranking under weather, the scoring rule, what is not offered and why.
- **FR-012**: The battle player (expectimax2 v1, v2, v4), the trainer-AI port and the replay MUST be unchanged (`sim/` not edited).
- **FR-013** (merge rule): on the B2 quick request, either the result equals `main`'s (winner, levels, sets; no field set adopted), or
  a field set was adopted and the expected average final level is not higher than `main`'s. Otherwise the feature does not merge
  until the owner decides.
- **FR-014**: The extra run time of the role check MUST be measured on the B2 quick request and on a check team with a weather or
  screen user, and recorded.

### Key Entities

- **Field move**: one of the six moves; its kind (weather or screen), its item, its scoring value for a member.
- **Field set**: a role set holding one weather move, or one or two screens (whichever scores best), with its item; for a weather, attacks re-ranked under the weather; carries its
  legality sources.
- **Weather team**: the team as the role check plays a weather set: the setter's weather set and each teammate's attacks re-ranked
  under that weather (with what changed per teammate recorded).
- **Role-check entry**: as in 043 (slot, set, item, levels, batches, discordant counts, p-values, verdict, adopted), with the set's
  kind (`weather` or `screen`), the field move's scoring value and, for a weather, the team changes.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For the named examples (Floatzel's Rain Dance, a Light Screen user, a Sandstorm learner by TM only, a member for whom a
  weather changes nothing), the offered field sets match the hand-derived expectation (tests on the candidates, no battle).
- **SC-002**: Every field set the optimizer can output for the standing teams' species passes the independent validator.
- **SC-003**: With the field offers off, the B2 quick result is identical to `main`'s once the volatile fields are removed.
- **SC-004**: The merge rule (FR-013) holds on the B2 quick request.
- **SC-005**: The extra run time is stated for the B2 quick request and the check team.
- **SC-006**: Both gates pass: the Node suite and the full pytest suite.

## Assumptions

- The battle player already models every offered move and item (040), so no player change is needed; if the work finds a gap in
  that model, the feature stops for the owner rather than changing `sim/` (FR-012).
- The two-turn player undervalues effects that pay off over several turns (043's stall gap); field sets may therefore rarely be
  adopted. The role check decides, and a low adoption rate is a finding for the v4 retune, not a defect of this feature.
- The re-ranking assumes the weather is up for the member's whole stay, as 025's item-conditioned sets assume the item; the role
  check's battles play the real duration.
- Weather Ball stays not offered (a variable-power move no player computes, 024).
- The runner-up comparison is unchanged; whether role sets should be tried on the runner-up waits for the retune (owner, 2026-12-08).
- Per the size rule this feature is one layer (the optimizer) with three stories. The weather team (FR-003a) and the two-phase field
  check (FR-006) make it larger than 043; if the plan exceeds about 30 tasks, the screens (one setter, no team re-ranking) can be split
  into their own feature.
