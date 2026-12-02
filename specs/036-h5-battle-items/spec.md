# Feature Specification: H5, battle items (Quick Claw, Zoom Lens, Black Sludge)

**Feature Branch**: `036-h5-battle-items`

**Created**: 2026-12-01

**Status**: Draft

**Input**: User description: "H5, battle items, first batch (owner 2026-12-01: one feature for all three): Quick Claw, Zoom Lens, Black Sludge; all unlimited before the Champion (ledger); no League trainer holds any. Game (decomp): Quick Claw HOLD_EFFECT_SOMETIMES_PRIORITY param 20: in the turn-order comparison the holder moves first when speedRand % (100/20) == 0, a 20% chance (battle_lib.c:1278; both sides' claws then compare by speed, :1402); Zoom Lens HOLD_EFFECT_ACCURACY_UP_SLOWER param 20: hit rate x120/100 when the target has already moved this turn (battle_controller_player.c:2963); Black Sludge HOLD_EFFECT_HP_RESTORE_PSN_TYPE param 16: at the end of the turn a Poison type below full HP heals maxHP/16, any other type loses maxHP/8 unless it has Magic Guard (battle_lib.c:4939). Showdown's gen4 quickclaw (onBeforeTurn, 1 in 5), zoomlens (x1.2 when the target will not move) and blacksludge (inherited, residual) to be checked against the game. Today's player: the turn-order prediction calls the game's speed comparison with the random draw fixed at 0, which always triggers a Quick Claw (a latent bug; nobody holds one yet); Zoom Lens and Black Sludge are not modelled. Three stories: (1) the player models the three items (v4): Quick Claw as a 20% chance to move first in its turn-order probabilities (fixing the always-first reading), Zoom Lens's x1.2 when the holder moves after its target, Black Sludge's end-of-turn heal or damage; engine-vs-game checked, differences in League play corrected through the patch layer, others ledgered as accepted (035's rule); replay green; Node unit tests; greedy unchanged; one v4 knob per item (quickClaw=0, zoomLens=0, blackSludge=0) for the reference arms. (2) the optimizer appends, after Metronome: Zoom Lens for a set with an attack that can miss (Wide Lens's rule), Quick Claw for every set with an attack, Black Sludge for every set of a Poison-type member; nothing else changes; extras: none. (3) acceptance: one reference-first player check per item under Shift on fresh seeds (model on vs that item's knob off; the holder and team chosen in the plan: Black Sludge needs a Poison-type member, which B2 lacks), each with a conditions control, a second fresh set if it leans against at p < 0.2, a supported loss stops at a report to the owner; then the 035 protocol on both codes (B2 quick, identity, 36-member snapshot, equal levels 2,000 pairs with the 024 rule, attribution 0 defects) reporting which members took which item. Gates: Node suite plus the full pytest. Out of scope: Light Clay and the weather rocks, Light Ball, Big Root, Leppa Berry (later H5 batches), the damage formula, the AI port."

## Overview

The H4 series finished the item groups the plan named; a sweep after it found battle items that can be had before the Champion but
are never offered (FUTURE-FEATURES, H5). This feature takes the first three, all with unlimited copies:

| Item | Game rule (decomp) | Player today |
|---|---|---|
| Quick Claw | 20% chance to move first, whatever the speeds (`battle_lib.c:1278`; when both sides' claws trigger, speed decides, `:1402`) | its turn-order prediction reads the claw from a random draw the trainer-AI state makes each turn (`X.speedRand`), which the real battle does not use for the claw, and treats the outcome as certain (first with probability 1 or 0): a latent error, harmless only because nobody holds one (corrected 2026-12-01 at implementation; the spec first said "always triggers") |
| Zoom Lens | the holder's hit rate x120/100 when its target has already moved this turn (`battle_controller_player.c:2963`) | not modelled |
| Black Sludge | at the end of each turn: a Poison type below full HP heals 1/16 of its maximum HP; any other type loses 1/8, unless it has Magic Guard (`battle_lib.c:4939`) | not modelled |

The battles already apply all three (the engine's versions are checked against the game here). No League trainer holds any of them.
The owner chose one feature for the three items (2026-12-01).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The battle player knows the three items (Priority: P1)

When a member holds one of these items, the simulated player expects what a competent player would: a 20% chance that the holder
moves first; better accuracy when the holder moves second with a Zoom Lens; Black Sludge's healing for a Poison type (and its damage on
anything else).

**Why this priority**: an item the player misjudges cannot be measured fairly (constitution Principle VII); the Quick Claw error would
make the player trust a speed it does not have.

**Independent Test**: unit tests on constructed battle states; the replay test unchanged; the engine-versus-game comparison recorded.

**Acceptance Scenarios**:

1. **Given** a slower Quick Claw holder, **When** the player predicts the turn order, **Then** it moves first with probability 0.2 (and
   second with 0.8); a faster holder moves first with probability 1; with both sides holding one, the game's rule applies.
2. **Given** no Quick Claw on either side, **When** the turn order is predicted, **Then** it is exactly today's.
3. **Given** a Zoom Lens holder that moves after its target, **When** the player computes its hit chance, **Then** the accuracy is x1.2
   (capped as the game caps it); moving first, it is unchanged.
4. **Given** a Poison-type Black Sludge holder below full HP, **When** the turn ends, **Then** it heals 1/16 of its maximum HP; at full HP,
   nothing; a non-Poison holder loses 1/8 (none with Magic Guard).
5. **Given** each item's knob turned off, **When** set, **Then** the player behaves exactly as today for that item.
6. **Given** any replay team (none holds these items), **When** the replay test runs, **Then** every decision is byte-identical.
7. **Given** each point where the battle engine and the game could differ (Quick Claw's chance and the both-claws case; Zoom Lens's
   condition and its rounding; Black Sludge's amounts, its full-HP case and Magic Guard), **When** checked against the decomp, **Then** it
   is confirmed equal, corrected through the engine patch layer when it can occur in League play, or recorded as accepted with its impact.

---

### User Story 2 - The optimizer offers the three items (Priority: P2)

Each member can be recommended the items that can help it.

**Why this priority**: the point of the batch; it depends on story 1 for a fair measurement.

**Independent Test**: candidate item lists for the B2 species and the 36 benchmark members: the items appended after Metronome by their
rules; every other part of each list unchanged.

**Acceptance Scenarios**:

1. **Given** a set with an attack that can miss, **When** its item candidates are built, **Then** Zoom Lens is appended (after Metronome).
2. **Given** a set with an attack, **When** built, **Then** Quick Claw is appended.
3. **Given** a member with the Poison type, **When** any of its sets is built, **Then** Black Sludge is appended; a member without the
   Poison type never gets it.
4. **Given** any member, **When** its candidates are built, **Then** its base sets, extra sets and existing items equal today's.

---

### User Story 3 - Measured on both codes (Priority: P3)

The owner reads one player check per item and the acceptance table on both codes.

**Why this priority**: each player change alters the measurement, and an item may be chosen.

**Independent Test**: the three player checks and the acceptance table complete; the merge rule passes or the feature stops with the cause.

**Acceptance Scenarios**:

1. **Given** a team with the item on a suitable member (chosen in the plan; Black Sludge on a Poison type, which B2 lacks), **When** 2,000
   paired gauntlets are played with and without that item's model under Shift on fresh seeds, with a conditions control, **Then** the
   model is not worse (no supported loss at alpha 0.05; a second fresh set if the first leans against it at p below 0.2, decided on that
   set or pooled); a supported loss stops the feature at a report to the owner.
2. **Given** the acceptance protocol, **When** both sides run, **Then** the table shows both winners, which members took which item, the
   item deviations screened, the equal-levels verdict, the identity rows and the attributed diff.

---

### Edge Cases

- **Both sides' Quick Claws trigger** (League Pokemon hold none): the game falls back to speed; written for both sides.
- **Moves with priority** (Quick Attack, Extreme Speed, Protect): priority comes before Quick Claw, in the game and in the prediction.
- **Zoom Lens on a move that cannot miss** (accuracy 0 in the data): no effect.
- **Zoom Lens when the target switched in this turn**: the target did not use a move; the game's "moved this turn" test decides (checked).
- **Black Sludge on a Poison type at full HP**: no heal; it does not hurt either.
- **Black Sludge with Leftovers' timing**: both are end-of-turn item effects; one held item per member, so they never combine.
- **A non-Poison member** is never offered Black Sludge (it would only hurt).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The battle player's turn-order prediction MUST treat a Quick Claw as a 20% chance to move first (the game's rule, including
  both sides' claws and priority before the claw), replacing today's reading (a claw decided by an unrelated random draw and treated as
  certain); without any Quick Claw the
  prediction MUST equal today's.
- **FR-002**: The battle player's hit chance MUST include Zoom Lens's x120/100 (the game's integer step and cap) when the holder moves after
  its target in that branch of its look-ahead.
- **FR-003**: The battle player's end-of-turn step MUST apply Black Sludge as the game does (Poison type below full HP: +1/16; other types:
  -1/8 unless Magic Guard).
- **FR-004**: Each item MUST have its own knob that turns its model off (`quickClaw`, `zoomLens`, `blackSludge`); with a knob off, decisions
  MUST equal today's for that item (for Quick Claw: today's reading from the AI state's draw). The defaults MUST be on once that item's player check
  (FR-010) passes.
- **FR-005**: Each point where the battle engine's handling of these items could differ from the game's (story 1, scenario 7) MUST be
  checked against the decomp: equal; corrected through the engine patch layer (ledger entry corrected, with a test) when it can occur in
  League play; or recorded as accepted with its impact (035's rule, the owner's decision of 2026-12-01).
- **FR-006**: The battle player's decisions MUST be byte-identical to today's for the replay test's teams and the identity evaluation teams.
- **FR-007**: The screening player (greedy) MUST be confirmed to need no change, with the check recorded.
- **FR-008**: The optimizer MUST append, after Metronome and in this order: Zoom Lens for a set with an attack that can miss (feature 025's
  Wide Lens rule), Quick Claw for every set with an attack, Black Sludge for every set of a member with the Poison type; each only with a
  copy. No item-conditioned extra sets; base sets, extra sets and existing item candidates MUST be unchanged.
- **FR-009**: Acceptance MUST follow feature 035's protocol on both codes (pre-feature side before any code change, B2 quick, the identity
  evaluations, the 36-member candidate snapshot, the equal-levels paired check on 2,000 gauntlets with feature 024's rule, which members
  took which item, the attributed diff with 0 defects), alone on the machine with Eastern times.
- **FR-010**: One reference-first player check per item MUST run before the optimizer change: 2,000 paired gauntlets under Shift on fresh
  seeds, that item's model on vs off, on a team with the item on a suitable member (chosen in the plan), plus a pairing control and a
  conditions control; a second fresh set if the first leans against the model at p below 0.2; a supported loss (alpha 0.05, decision set
  or pooled) stops the feature at a report to the owner, who decides.
- **FR-011**: The merge rule is feature 024's. The merge gate is the Node suite plus the full pytest suite.
- **FR-012**: The README MUST state the items offered, what the player now models, and per constitution Principle VII what the player
  changes do to the measurement (including the Quick Claw correction); FUTURE-FEATURES section 0 MUST record this H5 batch as done.

### Key Entities

- **Quick Claw / Zoom Lens / Black Sludge**: held items with unlimited pre-Champion copies; rules as in the Overview.
- **Turn-order probability**: the player's chance that its active Pokemon moves first in a turn, from the game's comparison.
- **Player check**: paired gauntlets of one fixed team with and without one item's model, under Shift.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The constructed cases match exactly (a slower claw holder first with 0.2; no claw, today's order; Zoom Lens x1.2 only when
  moving second; Black Sludge +1/16, nothing at full HP, -1/8 for a non-Poison holder; each knob off restores today's behaviour).
- **SC-002**: The replay test's teams and the identity evaluation teams get byte-identical decisions and results.
- **SC-003**: For each item, with the model, the player clears its check team at least as often as without (no supported loss over 2,000
  pairs on fresh seeds).
- **SC-004**: Over the 36 benchmark members, base sets, extra sets and existing item candidates are unchanged; each item is offered exactly
  on the sets its rule names, appended after Metronome.
- **SC-005**: The branch's B2 quick winner is not worse at equal levels and its expected average final level is at most one level above
  today's.
- **SC-006**: The Node suite and the full pytest suite pass on the final code.

## Assumptions

- All three items have unlimited pre-Champion copies (ledger, checked 2026-12-01); no League trainer holds any of them.
- The player check teams are chosen in the plan; B4 includes a Poison type (Roserade) for Black Sludge.
- The Quick Claw correction changes the player only for teams that hold a Quick Claw (none today), so no measured result changes.
- The items may be offered and not chosen; either outcome is valid.
- Checkpoints from before this feature do not resume (the player's and the candidate code's hashes change).
- Evidence lives under `runs/036-evidence/` (local) with small copies under `specs/036-h5-battle-items/evidence/`.
