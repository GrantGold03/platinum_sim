# Feature Specification: H5, the last battle items (Light Ball, Big Root)

**Feature Branch**: `037-h5-light-ball-big-root`

**Created**: 2026-12-02

**Status**: Draft

**Input**: User description: "H5, the last battle items: Light Ball and Big Root (Leppa Berry dropped by the owner 2026-12-02: PP very likely never runs out in the League). Light Ball: unlimited copies, HOLD_EFFECT_PIKA_SPATK_UP, Pikachu only, doubles Attack and Special Attack in Gen 4 (check the decomp: battle damage code); offered only to a Pikachu member. Big Root: 1 copy, drain moves (Absorb, Mega Drain, Giga Drain, Drain Punch, Leech Life, Dream Eater, Leech Seed) heal 30% more (check the decomp for which drains and the rounding); offered to a member with a draining move. Three stories, the 036 pattern: (1) the battle player models both items (each behind a v4 knob, lightBall=0 / bigRoot=0, for the reference arm; engine-vs-game differences checked, ledgered, League-relevant ones corrected in sim/item_patches.mjs; replay byte-identical; Node unit test; greedy unchanged; new signature or cache-key content only when an item is held; a knob off ignores live state); a player check per item under Shift with fresh seeds (on a team where the holder exists; Light Ball needs a Pikachu team built for the check); (2) the optimizer offers both items by their rules, trailing after 036's items, earlier whole-list pins updated; (3) acceptance on both codes (B2 identity, equal levels, attribution), with which members took which item. Out of scope: Leppa Berry, Light Clay and the weather rocks (status-move work), the v4 retune, the damage formula beyond these items."

## Overview

The last two H5 battle items not yet offered (FUTURE-FEATURES section 0). The owner dropped Leppa Berry on 2026-12-02. Light Clay and
the weather rocks still wait for the status-move work.

| Item | Copies before the Champion | Game rule (decomp) | Player today |
|---|---|---|---|
| Light Ball | unlimited (held by wild Pikachu in the Trophy Garden, 5%; ledger) | `HOLD_EFFECT_PIKA_SPATK_UP`: when the attacker is Pikachu, the move's **power** is doubled, for physical and special moves alike (`battle_lib.c:6748`, in the stat-and-power step of the damage calculation). Not a doubling of the Attack and Special Attack stats, as later games do. | already applied: the shared damage code doubles the power for a Pikachu holder (`sim/damage.mjs:376`), used by the battle player, the screening player and the trainer-AI port |
| Big Root | 1 (item ball, Route 214; ledger) | `HOLD_EFFECT_LEECH_BOOST`, parameter 30: the HP the holder gains is multiplied by (100 + 30) / 100, rounded down. This applies after the drain's own halving, to the draining attacks (`subscript_drain_half_damage_dealt.s`: Absorb, Mega Drain, Giga Drain, Leech Life, Drain Punch), Dream Eater (`subscript_dream_eater.s`), Leech Seed's sap (`subscript_leech_seed_effect.s`), Ingrain and Aqua Ring (their heal subscripts) | not modelled. The player heals half the damage for the five draining attacks (`expectimax2.mjs:920`). It treats Leech Seed, Ingrain and Aqua Ring as having no effect (status moves). It does not model Dream Eater's heal (status-move work, clarified 2026-12-02). |

No League trainer holds either item. The battles already apply both. The engine's versions are checked against the game here.

## Clarifications

### Session 2026-12-02

- Q: The battle player already applies Light Ball (the shared damage code doubles a Pikachu holder's move power, the game's rule). Should
  037 still add a `lightBall=0` switch and a 2,000-pair player check? → A: No switch, no player check. A unit test confirms the damage
  matches the game, and the engine check still runs.
- Q: Which sets should be offered Big Root, given that the player treats Leech Seed, Ingrain and Aqua Ring as having no effect? → A: Also
  the status heals: every set with a move Big Root boosts in the game (the draining attacks, Dream Eater, Leech Seed, Ingrain, Aqua Ring).
  The player values it only on the draining attacks until the status-move work.
- Q: The player does not model Dream Eater's heal, and probably not its sleep condition either (unverified). Fix it in 037, or leave it?
  → A: Neither is fixed here; Dream Eater goes into the status-move work. What the player does with Dream Eater today is checked and
  recorded there.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The battle player knows both items (Priority: P1)

When a member holds one of these items, the simulated player expects what a competent player would: double power for a Pikachu with a
Light Ball, and 30% more HP from its draining attacks with a Big Root.

**Why this priority**: an item the player misjudges cannot be measured fairly (constitution Principle VII).

**Independent Test**: unit tests on constructed battle states; the replay test unchanged; the engine-versus-game comparison recorded.

**Acceptance Scenarios**:

1. **Given** a Pikachu holding a Light Ball, **When** the player computes its damage, **Then** the power is doubled for physical and
   special moves (the game's rule). A non-Pikachu holder gets no change.
2. **Given** a Big Root holder whose draining attack hits, **When** the player resolves the hit, **Then** the heal is
   floor(floor(damage / 2) × 130 / 100). This is capped at the holder's maximum HP and keeps today's minimum of 1 for a nonzero hit.
3. **Given** no Big Root, **When** a draining attack hits, **Then** the heal is exactly today's.
4. **Given** the Big Root knob turned off, **When** set, **Then** the player behaves exactly as today, whatever the live battle state.
5. **Given** any replay team (none holds these items), **When** the replay test runs, **Then** every decision is byte-identical.
6. **Given** each point where the battle engine and the game could differ, **When** checked against the decomp, **Then** it is either
   confirmed equal, corrected through the engine patch layer when it can occur in League play, or recorded as accepted with its impact.
   The points are:
   - Light Ball: the power doubling against a stat doubling and its rounding, and both damage classes.
   - Big Root: the 130/100 step and its rounding after the halving, Dream Eater, Leech Seed, Ingrain and Aqua Ring, and Liquid Ooze.

---

### User Story 2 - The optimizer offers both items (Priority: P2)

Each member can be recommended the items that can help it.

**Why this priority**: the point of the feature. It depends on story 1 for a fair measurement.

**Independent Test**: candidate item lists for the B2 species and the 36 benchmark members. Each item is appended after Black Sludge by
its rule, and every other part of each list is unchanged.

**Acceptance Scenarios**:

1. **Given** a Pikachu member, **When** any of its sets is built, **Then** Light Ball is appended after Black Sludge. A non-Pikachu member
   never gets it.
2. **Given** a set with a move Big Root boosts in the game (a draining attack, Dream Eater, Leech Seed, Ingrain or Aqua Ring), **When**
   built, **Then** Big Root is appended after Light Ball's position. It has one copy, so the team-wide copy rule applies. A set with none
   of these moves never gets it.
3. **Given** any member, **When** its candidates are built, **Then** its base sets, extra sets and existing items equal today's.

---

### User Story 3 - Measured on both codes (Priority: P3)

The owner reads the player check and the acceptance table on both codes.

**Why this priority**: each player change alters the measurement, and an item may be chosen.

**Independent Test**: the player check and the acceptance table complete, and the merge rule passes or the feature stops with the cause.

**Acceptance Scenarios**:

1. **Given** a team with Big Root on a member with a draining attack (chosen in the plan), **When** 2,000 paired gauntlets are played
   with and without the Big Root model under Shift on fresh seeds, with a conditions control, **Then** the model is not worse:
   - No supported loss at alpha 0.05.
   - If the first set leans against the model at p below 0.2, a second fresh set is run and the result is decided on that set or pooled.
   - A supported loss stops the feature at a report to the owner.
2. **Given** the acceptance protocol, **When** both sides run, **Then** the table shows:
   - both winners;
   - which members took which item;
   - the item deviations screened;
   - the equal-levels verdict;
   - the identity rows;
   - the attributed diff.

---

### Edge Cases

- **Light Ball on a non-Pikachu** (Pichu and Raichu included): no effect in the game. It is never offered.
- **Light Ball and Transform / Imposter**: no League Pikachu, and the player's Pikachu cannot transform. Not relevant.
- **Big Root on a drain against Liquid Ooze**: the game multiplies first, then turns the heal into damage. No League Pokemon in the
  checked parties is expected to have Liquid Ooze; checked and recorded.
- **Big Root with Heal Block**: no heal either way. No League move sets it; recorded.
- **Big Root at full HP**: no heal; harmless.
- **Big Root's single copy**: at most one member may hold it (the existing copy rule).
- **A draining attack that deals 0 damage** (immune target): no heal, as today.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The battle player's damage for a Pikachu holding a Light Ball MUST equal the game's (power doubled, both classes). It does
  today, through the shared damage code. This feature MUST confirm that with a unit test and change nothing in the damage code unless
  the engine check (FR-004) finds a difference the player must mirror.
- **FR-002**: The battle player MUST apply Big Root's ×130/100 (rounded down, after the halving) to the heal of each draining attack it
  models, both sides.
- **FR-003**: Big Root MUST have a knob that turns its model off (`bigRoot`). With the knob off, decisions MUST equal today's whatever
  the live battle state. The default MUST be on once the player check (FR-009) passes. New signature or cache-key content MUST appear
  only when a Big Root is held.
- **FR-004**: Each point where the battle engine's handling of these items could differ from the game's (story 1, scenario 6) MUST be
  checked against the decomp, with one of three outcomes (035's rule):
  - equal;
  - corrected through the engine patch layer when it can occur in League play, with the ledger entry corrected and a test;
  - recorded as accepted, with its impact.
- **FR-005**: The battle player's decisions MUST be byte-identical to today's for the replay test's teams and the identity evaluation
  teams.
- **FR-006**: The screening player (greedy) MUST be confirmed to need no change, with the check recorded.
- **FR-007**: The optimizer MUST append, after Black Sludge and in this order:
  - Light Ball, for every set of a Pikachu member;
  - Big Root, for a set with a move Big Root boosts in the game: Absorb, Mega Drain, Giga Drain, Leech Life, Drain Punch, Dream Eater,
    Leech Seed, Ingrain or Aqua Ring (clarified 2026-12-02). The player values it only on the five draining attacks (FR-002) until the
    status-move work, with Dream Eater added to that work.

  No item-conditioned extra sets. Base sets, extra sets and existing item candidates MUST be unchanged. The earlier features' whole-list
  pins MUST ignore the new trailing items.
- **FR-008**: Acceptance MUST follow feature 036's protocol on both codes:
  - the pre-feature side before any code change;
  - B2 quick;
  - the identity evaluations;
  - the 36-member candidate snapshot;
  - the equal-levels paired check on 2,000 gauntlets with feature 024's rule;
  - which members took which item;
  - the attributed diff with 0 defects.

  It runs alone on the machine, with times in Eastern.
- **FR-009**: One reference-first player check for Big Root MUST run before the optimizer change:
  - 2,000 paired gauntlets under Shift on fresh seeds, the model on against off;
  - on a team with Big Root on a member with a draining attack (chosen in the plan);
  - with a pairing control and a conditions control.

  A second fresh set runs if the first leans against the model at p below 0.2. A supported loss (alpha 0.05, on the decision set or
  pooled) stops the feature at a report to the owner, who decides.
- **FR-010**: The merge rule is feature 024's. The merge gate is the Node suite plus the full pytest suite.
- **FR-011**: The README MUST state the items offered, what the player now models, and, per constitution Principle VII, what the player
  change does to the measurement. FUTURE-FEATURES section 0 MUST record H5 as done apart from the items waiting for the status-move work, and MUST add Dream Eater (its heal and its sleep condition in the player) to that work.

### Key Entities

- **Light Ball / Big Root**: held items, with copies and rules as in the Overview.
- **Draining attack**: a damaging move whose user heals half the damage dealt. The player models Absorb, Mega Drain, Giga Drain, Leech
  Life and Drain Punch. Dream Eater's heal is not modelled and belongs to the status-move work (clarified 2026-12-02).
- **Player check**: paired gauntlets of one fixed team with and without the Big Root model, under Shift.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The constructed cases match the game exactly:
  - a Light Ball Pikachu's power is doubled, and another holder's is not;
  - Big Root heals floor(floor(d/2) × 1.3), with no change without it;
  - the knob off restores today's behaviour.
- **SC-002**: The replay test's teams and the identity evaluation teams get byte-identical decisions and results.
- **SC-003**: With the Big Root model, the player clears its check team at least as often as without it (no supported loss over 2,000
  pairs on fresh seeds).
- **SC-004**: Over the 36 benchmark members, base sets, extra sets and existing item candidates are unchanged. Each item is offered
  exactly on the sets its rule names, appended after Black Sludge.
- **SC-005**: The branch's B2 quick winner is not worse at equal levels. Its expected average final level is at most one level above
  today's.
- **SC-006**: The Node suite and the full pytest suite pass on the final code.

## Assumptions

- Light Ball has unlimited pre-Champion copies (wild Pikachu, Trophy Garden) and Big Root has one (Route 214). Both are from the ledger,
  checked 2026-12-02. No League trainer holds either.
- No benchmark team has a Pikachu, so Light Ball is expected to be offered nowhere in the acceptance runs. The rule is tested on fixed
  sets.
- Leech Seed, Ingrain and Aqua Ring are status moves the player treats as having no effect, and the player does not model Dream Eater's
  heal. Big Root is still offered on those sets (owner, 2026-12-02) but valued at zero there until the status-move work, which also takes
  Dream Eater; FUTURE-FEATURES records both.
- Big Root may be offered and not chosen; either outcome is valid.
- Checkpoints from before this feature do not resume, because the player's and the candidate code's hashes change.
- Evidence lives under `runs/037-evidence/` (local), with small copies under `specs/037-h5-light-ball-big-root/evidence/`.
