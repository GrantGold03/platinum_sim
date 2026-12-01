# Feature Specification: H4, Metronome

**Feature Branch**: `035-h4-metronome`

**Created**: 2026-12-01

**Status**: Draft

**Input**: User description: "H4, Metronome (the held item; the last H4 group). Game (decomp): HOLD_EFFECT_BOOST_REPEATED, param 10; BattleSystem_UpdateMetronomeCount (battle_lib.c:6160) raises the holder's count when it uses the same move as last time (cap 10) and resets it to 0 on a different move; BattleSystem_VerifyMetronomeCount (:6181) takes back this turn's increase when the move had no effect (a miss or an immunity); a switch clears the remembered move (:2134, :2212); Thrash, Uproar, multi-turn and move-locked turns do not count; damage x(10 + count)/10 (battle_script.c:1350), already ported in sim/damage.mjs:536. Unlimited copies before the Champion (Veilstone Game Corner, 1000 coins; ledger). No League trainer holds one. Showdown's gen4 metronome: increments only when the last use succeeded, else resets to 0; no cap at 10; applied in onModifyDamagePhase2: likely engine-vs-game differences to check and ledger. Three stories: (1) the player models the count (v4): a per-Pokemon count and remembered move in its state, from the live battle at the root, updated as the game does in the look-ahead (same move +1 up to 10, other move 0, a switch clears it, a miss keeps it), fed to the damage calculation instead of today's 0; both sides; replay green; Node unit tests; greedy unchanged; a v4 knob metronome=0 for the reference arm. (2) the optimizer appends Metronome (unlimited) last, after the Choice items, for every set with an attack, and nothing else changes; extras: none. (3) acceptance: a reference-first player check under Shift on fresh seeds (B2 with Metronome on one member, model on vs off) with a conditions control, a second fresh set if it leans against at p < 0.2, a supported loss stops at a report to the owner; then the 034 protocol on both codes (B2 quick, identity, 36-member snapshot, equal levels 2,000 pairs with the 024 rule, attribution 0 defects) reporting which member took Metronome. Gates: Node suite plus the full pytest (the player changes sim_code_hash). Out of scope: the Metronome move, the damage formula, the AI port, item-conditioned extra sets."

## Overview

The Metronome held item rewards using the same move turn after turn: each consecutive use adds a tenth to its damage, up to double
after ten repeats; using another move or switching out starts over. Copies are unlimited before the Champion (the Veilstone Game
Corner). The battles already apply it, but the simulated player only reads the live count and keeps it fixed through its look-ahead
(a Pokemon that just switched in counts 0), so it neither sees a streak grow nor sees one reset, and does not value keeping a streak
going. This feature teaches the player the count, offers the item, and measures it. It is the last
held-item group of the H4 series.

| Source | Rule |
|---|---|
| Game (decomp) | `HOLD_EFFECT_BOOST_REPEATED` (param 10). After a move is used, the count rises by 1 (at most 10) if it is the same move as the holder's last one, else resets to 0 (`battle_lib.c:6160`); if the move then had no effect (a miss or an immunity), this turn's rise is taken back (`:6181`); a switch forgets the last move (`:2134`, `:2212`); turns of Thrash, Uproar, a multi-turn move's later turns and move-locked turns do not change it. Damage x (10 + count) / 10 (`battle_script.c:1350`) |
| Battle engine (Gen 4 rules) | the count rises only when the previous use succeeded, else resets to 0; no cap at 10; applied at a different step of the damage calculation. These may differ from the game and are checked |
| Copies | unlimited before the Champion (Veilstone Game Corner, 1,000 coins; also held by some wild Chatot and Kricketot) |
| League | no trainer holds a Metronome |
| Player today | the damage model already has the game's formula; the player passes the live battle's count for an active Pokemon that has not just switched in (0 otherwise) and never updates it in the look-ahead |

## Clarifications

### Session 2026-12-01

- Q: If the engine's Metronome differs from the game's, correct the engine or record the difference as accepted? → A: A, correct any
  difference that can occur in League play (through the existing engine patch layer, with a test showing the corrected behaviour and
  that nothing else changes); record the rest (for example a streak past 10) as accepted with its impact.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The battle player knows the Metronome count (Priority: P1)

When a member holds a Metronome, the simulated player knows how many times in a row it has used its move, expects the boosted damage,
and sees that switching moves or switching out resets the streak, as a competent player would.

**Why this priority**: an item the player misjudges cannot be measured fairly (constitution Principle VII).

**Independent Test**: unit tests on constructed battle states; the replay test unchanged; the engine-versus-game comparison recorded.

**Acceptance Scenarios**:

1. **Given** a holder that used a move last turn and uses it again, **When** the player computes the damage, **Then** it is the game's
   damage with the count raised by one (x1.1 for the second use, and so on, up to x2.0).
2. **Given** a holder that switches to a different move, **When** the damage is computed, **Then** the count is back to 0.
3. **Given** a holder that switches out and back in, **When** it attacks, **Then** the count starts from 0.
4. **Given** a holder whose repeated move misses or hits an immune target, **When** the next use is considered, **Then** the count is
   what it was before the miss (the miss neither raises nor resets it), as in the game.
5. **Given** a count already built up in the live battle, **When** the player decides, **Then** its look-ahead starts from that count.
6. **Given** a member without a Metronome, **When** the player decides, **Then** nothing changes.
7. **Given** the knob that turns the model off, **When** set, **Then** the player behaves exactly as today on a Metronome-holding team.
8. **Given** any replay team (none holds a Metronome), **When** the replay test runs, **Then** every decision is byte-identical.
9. **Given** each point where the battle engine and the game could differ (the multiplier and its rounding step; the cap at 10; a miss
   or an immunity; a status move in between; a switch), **When** checked against the decomp, **Then** it is confirmed equal or recorded
   as a divergence ledger entry: corrected when it can occur in League play, accepted with its impact otherwise.

---

### User Story 2 - The optimizer offers Metronome (Priority: P2)

Every member can be recommended a Metronome for a set with an attack.

**Why this priority**: the point of the group; it depends on story 1 for a fair measurement.

**Independent Test**: candidate item lists for the B2 species and the 36 benchmark members: Metronome appended last for every set with
an attack; every other part of each list unchanged.

**Acceptance Scenarios**:

1. **Given** a set with an attack, **When** its item candidates are built, **Then** Metronome appears once, last, after the existing
   candidates (after the Choice items when offered).
2. **Given** a set with no attack, **When** built, **Then** Metronome is not offered.
3. **Given** any member, **When** its candidates are built, **Then** its base sets, extra sets and existing items equal today's.

---

### User Story 3 - Measured on both codes (Priority: P3)

The owner reads a player check (with and without the count model on a team holding Metronome) and the acceptance table on both codes.

**Why this priority**: the player change alters the measurement, and Metronome may be chosen.

**Independent Test**: the player check and the acceptance table complete; the merge rule passes or the feature stops with the cause.

**Acceptance Scenarios**:

1. **Given** the B2 team with Metronome on one member, **When** 2,000 paired gauntlets are played with and without the model under Shift
   on fresh seeds, with a conditions control on a known team, **Then** the model is not worse (no supported loss at alpha 0.05; a second
   fresh set if the first leans against it at p below 0.2, decided on that set or pooled), and the difference and its exact McNemar p are
   reported; a supported loss stops the feature at a report to the owner.
2. **Given** the acceptance protocol, **When** both sides run, **Then** the table shows both winners, which member took Metronome, the
   item deviations screened, the equal-levels verdict, the identity rows and the attributed diff.

---

### Edge Cases

- **Ten or more repeats**: the game stops at 10 (double damage); a longer streak changes nothing.
- **A status move between two attacks**: it is a different move, so the count resets (the game remembers any move used).
- **A miss on the repeated move**: the count stays where it was (the game takes back that turn's rise).
- **A turn lost to sleep, freeze, flinch or full paralysis**: no move is used, so the count does not change.
- **Struggle or a Choice-locked holder**: Struggle is a move like any other; a Choice holder can only repeat, which keeps a Metronome
  streak (a team cannot hold both on one member).
- **Opponent side**: no League Pokemon holds a Metronome; the model is written for both sides but only the player's members use it.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The battle player MUST keep, per Pokemon, the Metronome count and the last move used, and MUST pass the count to its damage
  calculation for a Metronome holder, updated through the look-ahead (today it passes the live count, unchanged, and 0 after a
  switch).
- **FR-002**: In its look-ahead, after a holder uses a move, the count MUST rise by 1 (at most 10) when the move is the same as the last
  one, and reset to 0 otherwise; a miss or an immunity MUST leave the count as it was before that use; a switch MUST clear the last move
  and the count; a turn without a move MUST leave both unchanged.
- **FR-003**: The player's starting state MUST carry the count and the last move from the live battle.
- **FR-004**: The player's model MUST have a switch that turns the count model off (the reference arm); with it off, decisions MUST equal
  today's (the live count, unchanged through the look-ahead). The default MUST be on once the player check (FR-009) passes.
- **FR-005**: Each point where the battle engine's Metronome could differ from the game's (story 1, scenario 9) MUST be checked against
  the decomp. A difference that can occur in League play MUST be corrected through the engine patch layer (a ledger entry marked
  corrected, with a test showing the game's behaviour and that nothing else changes); a difference that cannot (for example a streak
  past 10) MUST be recorded as accepted with its impact (owner's decision 2026-12-01).
- **FR-006**: The battle player's decisions MUST be byte-identical to today's for the replay test's teams and the identity evaluation
  teams (none holds a Metronome).
- **FR-007**: The screening player (greedy) MUST be confirmed to need no change, with the check recorded.
- **FR-008**: The optimizer MUST append Metronome once, last, after each moveset's existing item candidates (after the Choice items), for
  every set with an attack, while a copy exists. It MUST NOT create item-conditioned extra sets; base sets, extra sets and existing item
  candidates MUST be unchanged.
- **FR-009**: A reference-first player check MUST run before the optimizer change: 2,000 paired gauntlets under Shift on fresh seeds, with
  and without the model, on the B2 team with Metronome on one member, plus a pairing control and a conditions control on a known team; a
  second fresh set if the first leans against the model at p below 0.2; a supported loss (alpha 0.05, on the decision set or pooled)
  stops the feature at a report to the owner, who decides.
- **FR-010**: Acceptance MUST follow feature 034's protocol on both codes (pre-feature side before any code change, B2 quick, the identity
  evaluations, the 36-member candidate snapshot, the equal-levels paired check on 2,000 gauntlets with feature 024's rule, which member
  took Metronome, the attributed diff with 0 defects), alone on the machine with Eastern times.
- **FR-011**: The merge rule is feature 024's. The merge gate is the Node suite plus the full pytest suite (the player changes, so the
  battle worker is affected).
- **FR-012**: The README MUST state the item offered, what the player now models and does not, and per constitution Principle VII what
  the player change does to the measurement; FUTURE-FEATURES section 0 MUST record the H4 series as done.

### Key Entities

- **Metronome (held item)**: raises its holder's damage by a tenth for each consecutive use of the same move, up to double; resets on a
  different move or a switch.
- **Metronome count**: per Pokemon on the field, the number of consecutive repeats (0 to 10) and the move it counts.
- **Player check**: paired gauntlets of one fixed team with and without the player's count model, under Shift.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The constructed cases match exactly (a repeat raises the damage by a tenth per use up to double; a different move or a switch
  resets; a miss keeps the count; a live count carried; no Metronome, no change; the switch off restores today's behaviour).
- **SC-002**: The replay test's teams and the identity evaluation teams get byte-identical decisions and results.
- **SC-003**: With the model, the player clears the Metronome-holding team at least as often as without (no supported loss over 2,000
  pairs on fresh seeds).
- **SC-004**: Over the 36 benchmark members, base sets, extra sets and existing item candidates are unchanged; every set with an attack is
  offered Metronome exactly once, last; no set without an attack is.
- **SC-005**: The branch's B2 quick winner is not worse at equal levels and its expected average final level is at most one level above
  today's.
- **SC-006**: The Node suite and the full pytest suite pass on the final code.

## Assumptions

- Metronome has unlimited pre-Champion copies, as the item ledger records (checked 2026-12-01).
- No League trainer holds a Metronome (checked 2026-12-01 from the stored parties).
- The game's rule is as read in the decomp; the engine's differences are confirmed in story 1's checks.
- The player's damage model already applies the game's Metronome formula given a count; it already reads the live count but
  never updates it in the look-ahead; the update is new.
- Which B2 member holds Metronome in the player check is chosen in the plan (one that repeats a move most often).
- Metronome may be offered and not chosen, as most H4 items were; either outcome is valid.
- Checkpoints from before this feature do not resume (the player's and the candidate code's hashes change).
- Evidence lives under `runs/035-evidence/` (local) with small copies under `specs/035-h4-metronome/evidence/`.
