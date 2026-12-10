# Feature Specification: The player's model clears the move-hit record after every action, as the game does (046, v5 retune R1)

**Feature Branch**: `046-move-hit-clear`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "R1 of the v5 retune (docs/v4-retune-research.md §2 D, §5, §6): the battle player's model clears the
move-hit record on every turn the game does. Today expectimax2's model clears a battler's move-hit record (S.moveHit) when it
flinches (030, flinchStop, battle_controller_player.c:4389 ClearFlags; the live AI tracker sim/ai/opponent.mjs clears on |cant|),
but not on the other turns a Pokemon cannot move: sleep, full paralysis, freeze (and any other "cannot move" path the game routes
through the same end-of-turn clear, found from the decomp). The game and the live tracker clear it; the stale record makes the
trainer-AI prediction at the second ply see a hit the game already cleared (030 validation log lines 125-131). Fix it behind a
model knob so v4 stays byte-reproducible (v4 keeps today's behaviour; the fix becomes part of expectimax2-v5, which ships later
with R2 and kPly2: 2, owner 2026-12-09; R1 does not register v5 or change any default). Measure the knob on the R0 panel
(research/v5-retune, 8 teams, 2,000 paired gauntlets) against the decided reference expectimax2-v4?kPly2=2 under the decided
acceptance rule (no supported loss on any panel team; player-made set-kind gaps closed or narrowed). sim/ changes; replay fixtures
and v4 digests unchanged."

## Clarifications

### Session 2026-12-10

- Q: Clear after every action (the decomp's ClearFlags) or only on turns lost to sleep, freeze or full paralysis (the original
  input)? → A: after every action the battler takes, matching the decomp (FR-001).
- Q: What must the panel measurement show for the fix to be adopted into v5? → A: no supported loss on any panel team (p < 0.05
  against the fix); no gain required (SC-003, Assumptions).
- Q: If some panel team does show a supported loss, what happens to the fix? → A: it is still adopted into v5 (the game does
  this); the loss is recorded as a known limitation with a diagnosis (FR-009, SC-003, Assumptions).

## Overview

The **move-hit record** is the game's memory, per battler, of the last move that hit it (`battleCtx->moveHit`). The Platinum trainer
AI reads it when deciding whether to switch out. For example, a Pokemon that was just hit by a Water move switches to a teammate
with Water Absorb (`sim/ai/switch.mjs`, lines 314 to 378). The battle player foresees the trainer AI's choice on the second turn of
its look-ahead with the decomp's own AI code, so it needs the record to hold what the game would hold at that point.

**What the game does** (read 2026-12-10 from `pokeplatinum/src/battle/battle_controller_player.c`): every action a battler takes
ends in `BattleControllerPlayer_MoveEnd`, which calls `ClearFlags`, which sets `moveHit[attacker] = MOVE_NONE` (line 4389). So a
battler's record is cleared at the end of **every** action it takes:
- a damaging move that lands, misses, or is blocked by Protect;
- a status move;
- a move that fails;
- a turn lost to sleep, freeze, full paralysis or flinching;
- a recharge turn and a charge turn;
- a switch.

The live AI tracker does the same: it clears on any `|move|` line by the battler and on `|cant|` (`sim/ai/opponent.mjs`, lines 148
and 152).

**What the model does today** (`sim/policy/expectimax2.mjs`): it clears the mover's record only when the mover lands a damaging hit
(`applyHit`), switches in (`doSwitch`), flinches (`flinchStop`, from 030), or when the AI uses a Full Restore. On every other action
the record stays stale:
- sleep, freeze and full paralysis;
- recharge and charge turns;
- status moves;
- misses, protected-against moves and failed moves.

In those cases the AI prediction on the second turn sees a hit the game has already forgotten. The 030 validation log recorded the
sleep, paralysis and freeze part of this (lines 125 to 131). Reading the decomp shows the gap is wider: it covers every action
that is not a landed hit.

This is R1 of the decided retune plan: a correctness fix first, then R2 (the position scoring) shipping with `kPly2: 2` as
`expectimax2-v5`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The player foresees the trainer AI with the record the game holds (Priority: P1)

The owner turns on the fix, and the battle player's model of the trainer AI sees the same move-hit record the game would hold:
cleared after every action of that battler, not only after a landed hit.

**Why this priority**: the player's foresight of the AI's switches is part of how it plays a competent human's game (Principle
VII). A record the game no longer holds makes it expect switches the game never makes. The retune's later measurements rest on a
correct model.

**Independent Test**: battle states set up by hand, one per kind of action, show the record cleared after the action with the
fix on and left stale with it off (today's behaviour).

**Acceptance Scenarios**:

1. **Given** the AI's Pokemon was hit by a Water move and then sleeps through its turn, **When** the model plays that turn with the
   fix on, **Then** its record is empty afterwards. With the fix off it still holds the Water move.
2. **Given** a battler whose record holds a move, **When** it uses a status move, misses, is protected against, fails, recharges,
   charges, is fully paralysed, frozen or flinches, **Then** with the fix on its record is empty after that action.
3. **Given** a battler that lands a damaging hit, **When** the hit resolves, **Then** the target's record holds the move and the
   mover's record is empty, with the fix on or off (today's behaviour).

---

### User Story 2 - v4 and every recorded result stay reproducible (Priority: P1)

With the fix off, which is v4's setting, every decision is unchanged.

**Why this priority**: v4 is the default until v5 ships (owner, 2026-12-09). Its recorded results, the replay fixtures and the
digests must not move.

**Independent Test**: the replay fixtures and digests pass unchanged. A paired run of v4 before and after the change shows 0
discordant pairs.

**Acceptance Scenarios**:

1. **Given** `expectimax2-v4` with no candidate keys, **When** the replay and determinism suites run, **Then** every digest matches
   today's.
2. **Given** the R0 panel's seeds, **When** v4 plays a sample of gauntlets on this branch and on `main`, **Then** the results are
   identical.

---

### User Story 3 - The fix is measured on the R0 panel under the decided rule (Priority: P2)

The owner sees the fix's effect on all eight R0 panel teams against the decided reference, judged by the decided acceptance rule.

**Why this priority**: the fix changes play only through the AI prediction. Its size is unknown, so it needs measuring, but it is
adopted on correctness grounds (Principle I) unless it causes a supported loss.

**Independent Test**: the reference with the fix on is played against the reference alone, 2,000 paired gauntlets per team, McNemar
exact. The report gives the clear rates, the discordant pairs and p per team.

**Acceptance Scenarios**:

1. **Given** the eight panel teams, **When** the candidate (reference with the fix) and the reference play the same seeds, **Then**
   the report shows each team's result. Any team with a supported loss (p < 0.05 against the candidate) is named, diagnosed and
   recorded as a known limitation; the fix is adopted either way (clarify Q3).
2. **Given** the result, **When** the owner reads it, **Then** the stall gap (stall team vs check team) is reported before and
   after the fix.

---

### Edge Cases

- **A battler that faints before it acts** takes no action. Its record is not cleared by an action, but it leaves the field and
  the switch-in clears it, as today.
- **A thaw:** a frozen battler that thaws and then moves has its record cleared when that move ends, once.
- **Sleep that ends this turn:** a battler that wakes and then moves has one action, ending in one clear.
- **A move that hits:** the clear of the mover's own record must not erase the record the hit just set on the target.
- **The AI's Full Restore** is an action and already clears the AI's record, as today.
- **A fainted target:** a move that hits nothing (target already fainted) still ends the mover's action, so its record is cleared.
- **Double clears** (for example flinch plus the general clear) must not change anything else in the state, such as
  `lastMoveOk`, Steadfast, Choice lock, or the Metronome count.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The player's model MUST, when the fix is on, clear a battler's move-hit record at the end of every action that
  battler takes, as `ClearFlags` does in the game (`battle_controller_player.c:4389`). That covers: damaging moves that land, miss,
  are protected against or hit nothing; status moves; failed moves; turns lost to sleep, freeze, full paralysis or flinch;
  recharge and charge turns; switches; and the AI's item use.
- **FR-002**: The fix MUST NOT change the record a landed hit sets on its target (`moveHit[defender]` and its battler), and MUST NOT
  change any other part of the battle state.
- **FR-003**: The fix MUST be a model knob that is off in `expectimax2-v4` (and v1, v2). With it off, every decision MUST be
  byte-identical to `main`, and the replay fixtures, digests and determinism tests MUST pass unchanged.
- **FR-004**: The knob MUST be settable as a candidate key on `expectimax2-v4?...`, so it can be measured without a new policy name.
- **FR-005**: This feature MUST NOT register `expectimax2-v5` or change any default policy. v5 is assembled later, with R2 and
  `kPly2: 2` (owner, 2026-12-09).
- **FR-006**: The fix MUST be measured on the eight R0 panel teams: the reference `expectimax2-v4?kPly2=2` with the fix on, against
  the reference alone; 2,000 paired gauntlets per team; McNemar exact. The results, with the stall gap before and after, MUST be
  written to the validation log.
- **FR-007**: Each line of the change MUST cite the decomp location it follows (Principle I).
- **FR-009**: If the measurement shows a supported loss on any panel team, the fix MUST still be marked for v5. The validation log
  and the README's Known limitations MUST record the team, the size of the loss, and a diagnosis from the decision counts and logs
  (which AI switches the model now foresees and how the player answers them), as Principle VII bullet 3 requires.
- **FR-008**: The README's description of the player MUST state, once v5 exists, that v5 includes the fix. Until then the README
  names the knob as measured and off in v4.

### Key Entities

- **Move-hit record**: per battler, the last move that hit it and which battler used it. The game clears it at the end of the
  battler's own action. The trainer AI reads it for its switch decisions.
- **The fix knob**: a model option, off in v4, carried as a candidate key, and part of v5 later.
- **The R0 panel**: the eight teams and their seeds in `research/v5-retune/`, with the reference sides.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For every kind of action listed in FR-001, a test shows the record cleared after the action with the fix on, and left
  as today with it off.
- **SC-002**: With the fix off, the replay and determinism suites pass with every digest unchanged, and v4 on 200 R0 seeds per team
  (on b2 and stall) gives 0 discordant pairs between this branch and `main`.
- **SC-003**: All eight panel teams are measured, the reference with the fix against the reference alone, at 2,000 paired
  gauntlets per team. The expected result is no supported loss (p < 0.05 against the fix). Any supported loss is recorded under
  FR-009 rather than blocking the fix.
- **SC-004**: The stall gap (the stall team's clear rate against the check team's) is reported for the reference and for the
  reference with the fix.
- **SC-005**: Speed with the fix stays within 5% of the reference: total gauntlets over total wall time on the eight panel teams,
  from the same SC-003 runs.
- **SC-006**: Both gates pass: the Node suite inside `sim/`, and the full pytest.

## Assumptions

- **Measured on top of the reference.** The fix is measured on top of the reference (`kPly2=2`), not on v4, because v5 will be the
  reference plus R1 and R2 (owner, 2026-12-09).
- **Adoption rule (clarify Q2, Q3).** The fix is a correctness change and is adopted into v5 whatever the panel shows. No gain is
  required. A supported loss is recorded as a known limitation with a diagnosis, not a reason to hold the fix. The decided
  acceptance rule (no supported loss on any team, gaps narrowed) applies to v5 as a whole, so a loss from R1 must be recovered by
  R2 or R3 before v5 ships.
- **Rerunning the reference.** Changing `sim/` changes the code hash, so the reference sides of R0 are played again on this branch
  for a valid pairing.
- **Cost.** All runs are local on this machine, with no paid compute: about 16 sides of about 3 minutes each.
- **No new state.** The fix needs no new battle state: the record already exists in the model.
- **AI item use.** The trainer AI's item use is already modelled as an action that clears the record (`S0.moveHit[1] = 0`).

## Out of Scope

- Registering v5, changing a default, or the leaf terms (R2).
- The search-shape items (R3).
- Other model gaps: side-effect statuses, secondary chances.
