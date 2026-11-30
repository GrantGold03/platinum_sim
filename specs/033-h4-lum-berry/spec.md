# Feature Specification: H4, Lum Berry

**Feature Branch**: `033-h4-lum-berry`

**Created**: 2026-11-30

**Status**: Draft

**Input**: User description: "H4, Lum Berry (the dominance assessment's rule: Lum only among the status-cure berries). Game (pokeplatinum battle_lib.c:4662, :5052, HOLD_EFFECT_STATUS_RESTORE): the holder's first major status (sleep, poison, bad poison, burn, freeze, paralysis) or confusion is cured once and the berry is consumed; Showdown's lumberry eats on status set and on update and cures status and confusion. Unlimited before the Champion (berry patch ROUTE_212_NORTH, ledger). No League trainer holds one; the trainer AI already knows the hold effect (Thief table). Three stories: (1) the player models Lum (v4): when a modelled status lands on the holder (status moves, Yawn falling asleep, Rest), the status is cured at once and the berry consumed, both sides; Rest + Lum wakes immediately with full HP; confusion and secondary-effect statuses stay unmodelled (noted, as today); engine-vs-game timing checked and any difference ledgered; replay green; Node unit tests; greedy unchanged; a v4 knob lum=0 for the reference arm. (2) the optimizer appends Lum Berry once per member after King's Rock, skipped for a member immune to every status the League's modelled status moves inflict (type or ability), and nothing else changes; extras: none. (3) acceptance: a reference-first player check under Shift with the paired script on fresh seeds and a conditions control, then the 028 protocol on both codes (B2 quick, identity, 36-member snapshot, equal levels 2,000 pairs with the 024 rule, attribution 0 defects) reporting which members took Lum. Gates: Node suite plus the full pytest (the player's code changes sim_code_hash). Out of scope: the single-status berries (dominated by Lum), Metronome, Choice items, confusion and secondary-effect status in the player, the damage formula, the AI port."

## Overview

Lum Berry cures its holder's first status problem (or confusion) once, then is gone. It is the only status-cure berry worth
offering: it does what each single-status berry does and more (the dominance assessment, 2026-11-13). Copies are unlimited before the
Champion. The optimizer does not offer it today, and the battle player does not know it exists. This feature teaches the player the
cure, offers the berry, and measures it.

| Source | Rule |
|---|---|
| Game (decomp, `battle_lib.c:4662`, `:5052`) | `HOLD_EFFECT_STATUS_RESTORE`: if the holder has any major status (sleep, poison, bad poison, burn, freeze, paralysis) or confusion, cure it and consume the berry |
| Battle engine | Lum is eaten when a status is set and on any update with a status or confusion; cures both |
| Copies | unlimited before the Champion (berry patch on Route 212 North; ledger) |
| League | no trainer holds Lum; the trainer AI's Thief logic already lists its hold effect |
| League status moves the player models | three, one each: Bertha's Hippowdon **Yawn** (sleep next turn), Flint's Flareon **Will-O-Wisp** (burn), Cynthia's Roserade **Toxic** (bad poison); counted 2026-11-30 from the stored parties. Status from damaging moves' side effects (for example a 10% burn) happens in the battles but the player does not model it |

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The battle player knows Lum cures a status once (Priority: P1)

When a member holds Lum Berry, the simulated player expects the first status that lands on it to be cured at once and the berry then
gone, as a competent player would, so its choices account for it (for example, it need not fear Will-O-Wisp on a Lum holder the first
time).

**Why this priority**: an item the player misjudges cannot be measured fairly (constitution Principle VII).

**Independent Test**: unit tests on constructed battle states; the replay test unchanged; the engine-versus-game comparison recorded.

**Acceptance Scenarios**:

1. **Given** a Lum holder hit by a modelled status move (Will-O-Wisp, Toxic, a sleep or paralysis move), **When** the player computes
   the outcome, **Then** the holder ends the action with no status and no berry.
2. **Given** a Lum holder whose Yawn drowsiness turns into sleep at the end of a turn, **When** the outcome is computed, **Then** the
   sleep is cured at once and the berry consumed.
3. **Given** a Lum holder using Rest, **When** the outcome is computed, **Then** it is at full HP, awake, and the berry is consumed.
4. **Given** a second status after the berry was consumed, **When** the outcome is computed, **Then** it sticks as today.
5. **Given** a holder that is immune to the status, or already has a status, **When** a status move targets it, **Then** the berry
   stays (it is consumed only when a status would actually land).
6. **Given** the knob that turns the model off, **When** set, **Then** the player behaves exactly as today on a Lum-holding team.
7. **Given** any replay team (none holds Lum), **When** the replay test runs, **Then** every decision is byte-identical.
8. **Given** each point where the battle engine and the game could differ (when the cure happens: at once versus at a later check;
   Rest then Lum; Yawn's sleep; a status from a damaging move's side effect; confusion together with a status), **When** checked against
   the decomp, **Then** it is confirmed equal or recorded as a divergence ledger entry with its impact.

---

### User Story 2 - The optimizer offers Lum Berry (Priority: P2)

Each member that the League's modelled status moves can affect is offered Lum Berry as an item candidate.

**Why this priority**: the point of the item group; it depends on story 1 for a fair measurement.

**Independent Test**: candidate item lists for the B2 species and the 36 benchmark members: Lum appended last for every member that can
be statused; every other part of each list unchanged.

**Acceptance Scenarios**:

1. **Given** a member that at least one of Yawn, Will-O-Wisp or Toxic can affect, **When** its item candidates are built, **Then** Lum
   Berry appears once, last, after the existing candidates (after King's Rock when that is offered).
2. **Given** a member immune to all three (by type or ability), **When** its candidates are built, **Then** Lum is not offered, with the
   reason recorded.
3. **Given** any member, **When** its candidates are built, **Then** its base sets, extra sets and existing items equal today's; no
   single-status berry (Cheri, Chesto, Pecha, Rawst, Aspear, Persim) is offered.

---

### User Story 3 - Measured on both codes (Priority: P3)

The owner reads a player check (with and without the Lum model on a team holding Lum) and the acceptance table on both codes.

**Why this priority**: the player change alters the measurement, and Lum may be chosen.

**Independent Test**: the player check and the acceptance table complete; the merge rule passes or the merge is blocked with the cause.

**Acceptance Scenarios**:

1. **Given** the B2 team with Lum on the member most exposed to the League's status moves, **When** 2,000 paired gauntlets are played
   with and without the model under Shift on fresh seeds, with a conditions control on a known team, **Then** the model is not worse
   (no supported loss at alpha 0.05) and the difference and its exact McNemar p are reported.
2. **Given** the acceptance protocol, **When** both sides run, **Then** the table shows both winners, which members took Lum, the item
   deviations screened, the equal-levels verdict, the identity rows and the attributed diff.

---

### Edge Cases

- **Status from a damaging move's side effect** (Flamethrower's burn, Thunderbolt's paralysis): the battles cure it with Lum (the berry
  is then gone); the player does not foresee either within its search; it rebuilds its view from the battle at every decision, so the
  next decision sees the berry gone. Stated as a limitation.
- **Confusion**: cured by Lum in the game and the engine; the player models no confusion, so it never expects this use of the berry.
- **Rest with Lum**: the holder heals fully and wakes at once; the berry is used up, so a second Rest sleeps normally.
- **Yawn on a Lum holder**: the drowsiness itself is not a status; the berry is used when the sleep lands.
- **Toxic on a Poison or Steel type, Will-O-Wisp on a Fire type, sleep on Insomnia or Vital Spirit**: no status, berry kept.
- **Opponent side**: no League Pokemon holds Lum; the model is written for both sides but only the player's members use it.
- **A member immune to all three League status moves**: no Lum offered (story 2).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The battle player MUST, wherever its model sets a major status on a Pokemon holding Lum Berry (a status move, Yawn's sleep
  landing, Rest), cure that status at once and consume the berry; on both sides. Rest with Lum MUST leave the holder at full HP and
  awake.
- **FR-002**: A consumed Lum MUST stay consumed in the player's model for the rest of that battle; a status that does not land (immunity,
  an existing status) MUST NOT consume it.
- **FR-003**: The player's model MUST have a switch that turns the Lum model off (the reference arm); with it off, decisions MUST equal
  today's. The default MUST be on once the player check (FR-008) passes.
- **FR-004**: The battle player's decisions MUST be byte-identical to today's for the replay test's teams and the identity evaluation
  teams (none holds Lum).
- **FR-005**: Each point where the battle engine's Lum could differ from the game's (listed in story 1, scenario 8) MUST be checked
  against the decomp and either confirmed equal or recorded as a divergence ledger entry with its impact.
- **FR-006**: The screening player (greedy) MUST be confirmed to need no change, with the check recorded.
- **FR-007**: The optimizer MUST append Lum Berry once, last, after each moveset's existing item candidates (after King's Rock when
  offered), for every member that at least one League status move modelled by the player (today Yawn, Will-O-Wisp, Toxic) can affect;
  a member immune to all of them by type or ability MUST NOT be offered Lum. Lum MUST NOT create item-conditioned extra sets; base sets,
  extra sets and existing item candidates MUST be unchanged. The single-status berries MUST NOT be offered (dominated by Lum).
- **FR-008**: A reference-first player check MUST run before the optimizer change: 2,000 paired gauntlets under Shift on fresh seeds,
  with and without the model, on the B2 team with Lum on the member most exposed to the League's status moves, plus a conditions control
  on a known team; a supported loss (alpha 0.05) blocks the feature; a gain is reported, not required.
- **FR-009**: Acceptance MUST follow feature 028's protocol on both codes (pre-feature side before any code change, B2 quick, the
  identity evaluations, the 36-member candidate snapshot, the equal-levels paired check on 2,000 gauntlets with feature 024's rule,
  which members took Lum, the attributed diff with 0 defects), alone on the machine with Eastern times.
- **FR-010**: The merge rule is feature 024's: a supported loss at equal levels or an expected average final level more than one level
  above today's blocks the merge. The merge gate is the Node suite plus the full pytest suite (the player's code changes, so the
  battle worker is affected; owner's rule of 2026-11-30).
- **FR-011**: The README MUST state the item offered and modelled, which uses of the berry the player foresees and which it does not
  (side-effect statuses, confusion), and per constitution Principle VII what the player change does to the measurement;
  FUTURE-FEATURES section 0 MUST record the group as done.

### Key Entities

- **Lum Berry**: a held berry that cures the holder's first status or confusion, then is consumed.
- **Modelled League status move**: a League move the player models as setting a status (today Yawn, Will-O-Wisp, Toxic).
- **Player check**: paired gauntlets of one fixed team with and without the player's Lum model, under Shift.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The constructed cases match exactly (status cured and berry gone; Yawn's sleep cured; Rest wakes at full HP; a second
  status sticks; no landing keeps the berry; the switch off restores today's behaviour).
- **SC-002**: The replay test's teams and the identity evaluation teams get byte-identical decisions and results.
- **SC-003**: With the model, the player clears the Lum-holding team at least as often as without (no supported loss over 2,000 pairs).
- **SC-004**: Over the 36 benchmark members, base sets, extra sets and existing item candidates are unchanged; every member a League
  status move can affect is offered Lum exactly once, last.
- **SC-005**: The branch's B2 quick winner is not worse at equal levels and its expected average final level is at most one level above
  today's.
- **SC-006**: The Node suite and the full pytest suite pass on the final code.

## Assumptions

- Lum has unlimited pre-Champion copies, as the item ledger records (berry patch, Route 212 North).
- The League's movesets are the stored parties; the three modelled status moves were counted from them on 2026-11-30. A League move
  that sets status only as a side effect does not count for the offer rule (the player does not model it), though Lum can still help
  against it in the battles.
- Because only three League Pokemon carry a modelled status move, Lum may well be offered and seldom chosen, as resist berries (029)
  and King's Rock (031) were; either outcome is valid.
- Checkpoints from before this feature do not resume (the player's and the candidate code's hashes change).
- Evidence lives under `runs/033-evidence/` (local) with small copies under `specs/033-h4-lum-berry/evidence/`.
