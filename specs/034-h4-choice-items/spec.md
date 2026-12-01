# Feature Specification: H4, Choice items

**Feature Branch**: `034-h4-choice-items`

**Created**: 2026-12-01

**Status**: Draft

**Input**: User description: "H4, Choice items (the last H4 group; the player must model move locking). Pre-Champion copies (ledger, decomp scripts_celestic_town_northwest_house.s): Choice Specs only, 1 copy (morning gift; the same house gives Wise Glasses and Black Glasses at other hours, separate flags). Choice Band and Choice Scarf are post-Champion only (Battle Frontier) and out of scope. Game: HOLD_EFFECT_CHOICE_SPATK raises Special Attack x1.5 (battle_lib.c:6727, already in sim/damage.mjs) and locks the holder into the first move it uses until it leaves the field (battle_lib.c:2307, CheckInvalidMoves CHECK_INVALID_CHOICE_ITEM); Showdown's choicespecs / choicelock do the same. No League trainer holds a Choice item or knows Trick. Three stories: (1) the player models the lock (v4): at the root the request already restricts moves; in the search, a holder that uses a move is locked to it on later plies until it switches out (both sides; status moves lock too; Struggle when the locked move has no PP); the root state reads an existing lock from the live battle; engine-vs-game checked (the 1.5x and its rounding, when the lock starts and ends, a failed or missed move, PP running out) and differences ledgered; replay green; Node unit tests; greedy unchanged; a v4 knob choiceLock=0 for the reference arm. (2) the optimizer appends Choice Specs (1 copy) last, after Lum, for every set whose strongest attack is special (014's Wise Glasses rule), and nothing else changes; extras: none. (3) acceptance: a reference-first player check under Shift on fresh seeds (B2 with Specs on its special attacker, model on vs off) with a conditions control, then the 033 protocol on both codes (B2 quick, identity, 36-member snapshot, equal levels 2,000 pairs with the 024 rule, attribution 0 defects) reporting which member took Specs. Gates: Node suite plus the full pytest (the player changes sim_code_hash). Out of scope: Choice Band and Choice Scarf (post-Champion), Trick/Switcheroo, Metronome, the damage formula, the AI port, item-conditioned extra sets for Specs."

## Overview

The Choice items raise one stat by half but lock their holder into the first move it uses for as long as it stays in. Only one is
obtainable before the Champion: **Choice Specs** (Special Attack x1.5), one copy, a morning gift in a Celestic Town house. The battles
already apply both the boost and the lock, but the simulated player looks two turns ahead as if a Specs holder could pick any move on
the second turn; it overrates the holder's options and never counts the cost of locking into a poor move. This feature teaches the
player the lock, offers Specs, and measures it. It is the last held-item group of the H4 series.

| Source | Rule |
|---|---|
| Game (decomp) | `HOLD_EFFECT_CHOICE_SPATK`: Special Attack x1.5 in the damage calculation (`battle_lib.c:6727`); the holder may use only the move it first used until it leaves the field (`battle_lib.c:2307`, the choice-item check of the invalid-move test) |
| Battle engine | `choicespecs` boosts Special Attack and starts a `choicelock` on the move used; other moves are disabled until the holder switches out or loses the item |
| Copies | Choice Specs 1 before the Champion (Celestic Town northwest house, morning); Choice Band and Choice Scarf 0 before the Champion, unlimited after it (Battle Frontier, 48 BP each), so offered only under the post-game items option |
| Band and Scarf | `HOLD_EFFECT_CHOICE_ATK`: Attack x1.5 (`battle_lib.c:6724`, already in the damage code); `HOLD_EFFECT_CHOICE_SPEED`: Speed x1.5 in the turn-order comparison (`battle_lib.c:1248`, already in the turn-order code the player uses); both lock like Specs |
| League | no trainer holds a Choice item; none knows Trick or Switcheroo |
| Player today | the damage of a Specs holder already includes the boost; at the moment of decision its moves come from the battle's own request, which applies the lock; in its look-ahead the lock is not modelled |

## Clarifications

### Session 2026-12-01

- Q: Which of a member's movesets should get Choice Specs offered? → A: A, sets whose strongest attack is special (the rule the optimizer already uses for Wise Glasses).
- Q: Should the optimizer also build an extra moveset for a Specs holder (its best four special attacks, held with Specs)? → A: B, yes: one extra set per member whose strongest attack is special.
- Q: Should Choice Band and Choice Scarf be offered when the "post-game items" legality option is on? → A: B, yes: under that option,
  Band for sets whose strongest attack is physical, Scarf for every set with an attack (appended; no extra sets for them).
- Q (at implementation, T010): the player check found a supported loss with the lock modelled (pooled over two fresh seed sets 17
  against 32 differing, p 0.044, Specs on Rotom); how should 034 proceed? → A: diagnose, then decide. Hypothesis (untested): the
  look-ahead's second turn offers moves only, so a locked holder looks stuck with no way out, while a real player would switch.
  Test it by letting a locked holder's second turn also switch out, and re-run the player check on new fresh seeds; if it passes,
  keep the lock model; if not, stop and report to the owner, who decides.
- Q (at implementation, T012): the Specs extra set as specified (the four best-scoring special attacks) was dropped for every eligible
  member on B2 and B5, because the top four by score hold two moves of one type and the weaker is dead; how should it be built? → A:
  the coverage rule: the optimizer's own pool-and-ranking rule (marginal coverage of the League, cost-free moves first, the 026/027
  set choice with dead-move repair), restricted to the member's special attacks; the dead-move rule still applies.
- Q: If the new player check still finds a loss, fall back automatically or stop and report? → A: B, stop and report to the owner
  with the evidence; the owner decides the next step.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The battle player knows a Choice holder is locked (Priority: P1)

When a member holds Choice Specs, the simulated player expects that, once it uses a move, it can use only that move until it switches
out, as a competent player knows, so its look-ahead neither credits options the holder no longer has nor ignores the cost of locking.

**Why this priority**: an item the player misjudges cannot be measured fairly (constitution Principle VII).

**Independent Test**: unit tests on constructed battle states; the replay test unchanged; the engine-versus-game comparison recorded.

**Acceptance Scenarios**:

1. **Given** a Specs holder that uses a move on the first turn of the look-ahead, **When** the player considers its second turn,
   **Then** the only move it may use is that one (switching stays possible in the game; the look-ahead's second turn considers
   moves only, as today).
2. **Given** a locked holder that switches out, **When** it comes back in the look-ahead, **Then** it is free to choose again.
3. **Given** a holder already locked in the live battle, **When** the player decides, **Then** its look-ahead starts from that lock.
4. **Given** a locked move with no PP left, **When** the holder must move, **Then** the player expects Struggle.
5. **Given** a holder that uses a status move, or whose move misses or fails, **When** the next turn is considered, **Then** it is
   locked to that move as in the game.
6. **Given** a member without a Choice item, **When** the player decides, **Then** nothing changes (no lock).
7. **Given** the knob that turns the model off, **When** set, **Then** the player behaves exactly as today on a Specs-holding team.
8. **Given** any replay team (none holds a Choice item), **When** the replay test runs, **Then** every decision is byte-identical.
9. **Given** each point where the battle engine and the game could differ (the x1.5 and its rounding; when the lock starts, including
   after a miss, a failure or a status move; when it ends; Struggle when the locked move has no PP), **When** checked against the
   decomp, **Then** it is confirmed equal or recorded as a divergence ledger entry with its impact.

---

### User Story 2 - The optimizer offers Choice Specs (Priority: P2)

Each member whose set's strongest attack is special can be recommended Choice Specs, and a special attacker also gets one extra set
built for Specs: its four best special attacks, so the lock costs as little as it can.

**Why this priority**: the point of the group; it depends on story 1 for a fair measurement.

**Independent Test**: candidate item lists for the B2 species and the 36 benchmark members: Specs appended last for every set whose
strongest attack is special; one Specs extra set per special attacker where it is possible and live; every other part unchanged.

**Acceptance Scenarios**:

1. **Given** a set whose strongest attack is special, **When** its item candidates are built, **Then** Choice Specs appears once, last,
   after the existing candidates (after Lum Berry).
2. **Given** a set whose strongest attack is physical, or a set with no attack, **When** built, **Then** Specs is not offered.
3. **Given** a team, **When** checked for legality, **Then** at most one member holds Choice Specs.
4. **Given** any member, **When** its candidates are built with the default legality options, **Then** its base sets, existing extra
   sets and existing items equal today's; Choice Band and Choice Scarf are never offered.
5. **Given** a member whose strongest attack is special and whose legal attacks include at least four special attacks, **When** its
   candidates are built, **Then** one extra set appears: its best four special attacks by the coverage rule, held with Choice Specs (as feature 025 does
   for Razor Claw), unless that set equals an existing set or one of its moves is never the set's best attack against any League
   Pokemon (feature 027's dead-move rule), in which case the reason is recorded.
6. **Given** a member with fewer than four legal special attacks, or whose strongest attack is physical, **When** built,
   **Then** no Specs extra set is made.

7. **Given** the post-game items option on, **When** a set's item candidates are built, **Then** Choice Band is appended (after Specs's
   place) for a set whose strongest attack is physical and Choice Scarf for every set with an attack; with the option off (the
   default), neither ever appears.

---

### User Story 3 - Measured on both codes (Priority: P3)

The owner reads a player check (with and without the lock model on a team holding Specs) and the acceptance table on both codes.

**Why this priority**: the player change alters the measurement, and Specs may be chosen.

**Independent Test**: the player check and the acceptance table complete; the merge rule passes or the merge is blocked with the cause.

**Acceptance Scenarios**:

1. **Given** the B2 team with Specs on its special attacker (Rotom, in place of its Wise Glasses), **When** 2,000 paired gauntlets are
   played with and without the model under Shift on fresh seeds, with a conditions control on a known team, **Then** the model is not
   worse (no supported loss at alpha 0.05) and the difference and its exact McNemar p are reported.
2. **Given** the acceptance protocol, **When** both sides run, **Then** the table shows both winners, which member took Specs, the item
   deviations screened, the equal-levels verdict, the identity rows and the attributed diff.

---

### Edge Cases

- **A set with status or setup moves on a Specs holder**: using one locks the holder into it; the player now sees that cost.
- **The holder is forced out** (a foe's Roar or Whirlwind; none in the League's stored movesets) or **faints**: the lock ends.
- **A locked move becomes unusable** (no PP): Struggle, as in the game.
- **Wise Glasses and Choice Specs** are different items (one copy each): a team may hold both on different members.
- **The Shift free switch** after a knockout is a switch: it ends the lock like any other.
- **Opponent side**: no League Pokemon holds a Choice item; the model is written for both sides but only the player's members use it.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The battle player MUST, in its look-ahead, restrict a Choice-item holder that has used a move to that move on every later
  turn until it leaves the field; on both sides. A switch or a faint MUST end the lock.
- **FR-001a**: In the look-ahead's second turn, a Choice holder that is locked MUST also be able to switch to each healthy bench member
  (the player's options as a competent player sees them: the locked move or a switch); a holder that is not locked, and every other
  Pokemon, keeps today's second-turn options (moves only), so play without a Choice item is unchanged (owner's decision 2026-12-01,
  after the player check).
- **FR-002**: The lock MUST start after any move the holder uses, including a status move, a move that misses and a move that fails, as
  the game does (checked under FR-005).
- **FR-003**: The player's starting state MUST carry a lock that already exists in the live battle.
- **FR-004**: When the locked move has no PP left, the player MUST expect Struggle.
- **FR-005**: Each point where the battle engine's Choice items could differ from the game's (story 1, scenario 9) MUST be checked
  against the decomp and either confirmed equal or recorded as a divergence ledger entry with its impact.
- **FR-006**: The player's model MUST have a switch that turns the lock model off (the reference arm); with it off, decisions MUST equal
  today's. The default MUST be on once the player check (FR-010) passes.
- **FR-007**: The battle player's decisions MUST be byte-identical to today's for the replay test's teams and the identity evaluation
  teams (none holds a Choice item).
- **FR-008**: The screening player (greedy) MUST be confirmed to need no change (it chooses each turn from the battle's own move list,
  which applies the lock), with the check recorded.
- **FR-009**: The optimizer MUST append Choice Specs once, last, after each moveset's existing item candidates (after Lum Berry), for
  every set whose strongest attack is special (feature 014's rule for Wise Glasses; owner's decision 2026-12-01), only while a copy
  exists; at most one member of a team may hold it. Base sets, existing extra sets and existing item candidates MUST be unchanged.
  Choice Band and Choice Scarf MUST NOT be offered with the default legality options (no copy before the Champion; FR-015).
- **FR-015**: Under the post-game items legality option only, the optimizer MUST append Choice Band for every set whose strongest attack
  is physical (feature 014's Muscle Band rule) and Choice Scarf for every set with an attack, after Specs's place, copies as the ledger
  gives them; no extra sets for them (owner's decision 2026-12-01). With the option off (the default) neither is offered, and every
  default run is unchanged by this requirement. The player's lock model applies to all three items alike; the engine checks of FR-005
  MUST also cover Band's Attack x1.5 and Scarf's Speed x1.5 (turn order, including the player's own turn-order prediction).
- **FR-014**: For a member whose strongest attack is special and whose legal attacks (the full legal list, as feature 031 used, since
  the ten-move pool can leave special attacks out) include at least four special attacks, the
  optimizer MUST offer one item-conditioned extra set (owner's decisions 2026-12-01): the best four-move set of its special attacks by
  the optimizer's own pool-and-ranking rule (marginal coverage of the League, cost-free moves first, the 026/027 set choice with
  dead-move repair; the coverage rule), held with Choice Specs, following feature 025's pattern; not offered when it equals an existing set, or when one of its moves is dead under
  feature 027's rule (the reason recorded, as feature 031 does). The new extra kind MUST be known to the screen (the screen's list of
  extra kinds; feature 031's guard test).
- **FR-010**: A reference-first player check MUST run before the optimizer change (after FR-001a, on fresh seeds not used before:
  `034-fresh3`, a second set if the first leans against at p < 0.2, decided on that set or pooled over the new sets only; if it fails,
  the feature stops at a report to the owner, who decides): 2,000 paired gauntlets under Shift on fresh seeds,
  with and without the model, on the B2 team with Specs on its special attacker, plus a conditions control on a known team; a supported
  loss (alpha 0.05) blocks the feature; a gain is reported, not required.
- **FR-011**: Acceptance MUST follow feature 033's protocol on both codes (pre-feature side before any code change, B2 quick, the
  identity evaluations, the 36-member candidate snapshot, the equal-levels paired check on 2,000 gauntlets with feature 024's rule,
  which member took Specs, the attributed diff with 0 defects, new extras allowed only of the Specs kind), alone on the machine with Eastern times.
- **FR-012**: The merge rule is feature 024's: a supported loss at equal levels or an expected average final level more than one level
  above today's blocks the merge. The merge gate is the Node suite plus the full pytest suite (the player changes, so the battle worker
  is affected; owner's rule of 2026-11-30).
- **FR-013**: The README MUST state the item offered, the lock the player now models, and per constitution Principle VII what the
  player change does to the measurement; FUTURE-FEATURES section 0 MUST record the H4 series as done (Metronome aside, if still open).

### Key Entities

- **Choice Specs**: a held item that raises Special Attack by half and locks its holder into the first move it uses until it leaves the
  field; one copy before the Champion.
- **Lock**: per Pokemon on the field, the move it is restricted to, or none.
- **Specs extra set**: a special attacker's four best special attacks, held with Choice Specs (one per member at most).
- **Player check**: paired gauntlets of one fixed team with and without the player's lock model, under Shift.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The constructed cases match exactly (second turn restricted to the first move; a switch frees it; an existing lock
  carried; Struggle with no PP; a status move, a miss and a failure lock; no Choice item, no lock; the switch off restores today's
  behaviour).
- **SC-002**: The replay test's teams and the identity evaluation teams get byte-identical decisions and results.
- **SC-003**: With the model (lock plus the locked holder's second-turn switch), the player clears the Specs-holding team at least as
  often as without (no supported loss over 2,000 pairs on new fresh seeds); otherwise the feature stops for the owner's decision.
- **SC-004**: Over the 36 benchmark members, base sets, existing extra sets and existing item candidates are unchanged; every set whose
  strongest attack is special is offered Specs exactly once, last; no other set is; each member gains at most one Specs extra set, and
  each member eligible under FR-014 either gains it or records why not.
- **SC-005**: The branch's B2 quick winner is not worse at equal levels and its expected average final level is at most one level above
  today's.
- **SC-006**: The Node suite and the full pytest suite pass on the final code.
- **SC-007**: With the post-game items option on, Band is offered exactly on the sets whose strongest attack is physical and Scarf on
  every set with an attack; with it off, neither appears anywhere; the engine matches the game on Band's Attack and Scarf's Speed.

## Assumptions

- Choice Specs has one pre-Champion copy and Band and Scarf none, as the item ledger records (checked 2026-12-01).
- The game's lock rule is as read in the decomp's invalid-move check; the details (a missed or failed move, a status move) are
  confirmed in story 1's engine checks.
- "Strongest attack" is the measure feature 014 already uses to pick Wise Glasses or Muscle Band for a set.
- The B2 team's special attacker is Rotom (Thunderbolt, Shadow Ball, Charge Beam, Thunder Shock; today with Wise Glasses), which holds
  Specs in the player check.
- Specs may well be offered and not chosen, as most H4 items were; either outcome is valid.
- Checkpoints from before this feature do not resume (the player's and the candidate code's hashes change).
- Evidence lives under `runs/034-evidence/` (local) with small copies under `specs/034-h4-choice-items/evidence/`.
