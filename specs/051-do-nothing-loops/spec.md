# Feature Specification: The player stops choosing stalling loops that make no progress (051, v5 retune R3, do-nothing moves)

**Feature Branch**: `051-do-nothing-loops`

**Created**: 2026-12-16

**Status**: Draft

**Input**: owner, 2026-12-16: "A" (target the stalling loops), after the read-only diagnosis below. The R3 part "do-nothing moves"
(retune doc §2 C; 042's finding) is the next R3 feature after 049 and 050. After 051: revisit 047's H = 4 and 049's matchW ≤ 0.5
on the full panel against v5 (owner, 2026-12-16).

## Overview

The player's search looks two turns ahead and scores the position it reaches (the **leaf**). In some positions it prefers an
action that changes nothing for the opponent (a move it knows will fail, a heal it does not need, a second hazard, or a switch
back and forth) over an action that trades damage. Within two turns, "stay as healthy as possible" can outscore "hit the foe and
take a hit back", and the search cannot see that the stall never ends in anything better: PP runs out, the foe is never worn
down, and in the game the stall usually ends with the player's Pokemon losing anyway.

**The measured picture (2026-12-16, read-only, no `sim/` change):**
- **How it was measured.** `expectimax2-v5` was replayed on 1,000 of R0's gauntlets each on stall and heal. At every chosen status
  move the search's score for every option was recorded, and the game log told whether the move failed.
  - **Control:** the replay's clears equal the cached 047 sides on 1,000 of 1,000 gauntlets per team.
- **How often a move fails:** 315 of 7,775 status moves on stall (4%), 199 of 8,365 on heal (2.4%); about 0.2 to 0.3 per gauntlet.
  The failing move always had the top (or tied-top) score: the model knows the move fails and still prefers it.
- **Three kinds:**
  1. **Indifferent ties.** Stall's Blissey (Soft-Boiled, Toxic, Protect, Stealth Rock; no attack) at full HP against a poisoned
     foe with rocks up: every option scores the same, and the first listed move is picked. Harmless; about half of stall's
     failures.
  2. **Stalling loops (the target).**
     - Heal's Gardevoir against Lucian's Alakazam alternates Wish and a failing Wish (129 of heal's 131 failed Wishes) while about
       42 HP per turn comes in; two Thunderbolts would KO Alakazam.
     - Stall's Blissey re-uses Stealth Rock instead of Toxic on Cynthia's Togekiss (72).
     - Stall's Roserade uses a third Toxic Spikes on Bertha's Hippowdon (58).
  3. **Heal-at-full gambles** (healing while expecting to be hit first): a few.
- **v5 made it more common** than the reference `expectimax2-v4?kPly2=2`: heal failed Wishes 9 to 221 per 2,000, stall's second
  Stealth Rock 27 to 116, third Toxic Spikes 15 to 118. 047's horizon (H = 1) is the likely cause (not yet shown).
- **The size, as an upper bound.** Stall gauntlets with a failed move cleared 0.726 (190 of 1,000), those without 0.785. If all of
  that gap were the failing moves, stall would gain about 1.1 points (about 0.3 of a level at stall's 4.0 points per level) and
  heal about 0.2. The real effect is likely smaller: long, hard battles produce both failed moves and losses.
- **What the failure count misses.** Loops whose moves succeed but achieve nothing (the working half of the Wish loop, Protect, 049's
  Rotom/Weavile switch loop against Lucian's Alakazam on b2thr) do not show as failures. This feature defines a measure for them.
- **Not yet explained:** in the Gardevoir position its three attacks score exactly the same as each other. The first research step
  is a score breakdown of that position.

**This feature:**
1. adds a standard **no-progress count** to every candidate's diagnostics, so loops are measured and not only failed moves;
2. adds two knobs (off by default) that make the search stop preferring no-progress actions over actions that make progress;
3. judges the chosen one on the full panel under the owner's rule (2026-12-14), against both `expectimax2-v5` and the reference:
   no R0 panel team loses more than 0.5 of a level in either comparison, and the stall gap narrows.

## Clarifications

### Session 2026-12-16

- Q: How should the fix stop the player choosing "do nothing" when attacking would make progress? → A: build both a stall
  budget (A) and a progress tie-break (B) as knobs; the grid picks by FR-009 (stall and heal pick, b2thr screens) (FR-004,
  FR-008).
- Q: Which player should a fix be measured against for the half-level rule? → A: both; against `expectimax2-v5` (the fix's own
  effect) and against the reference `expectimax2-v4?kPly2=2` (the total, as the owner wrote the rule); it passes only if both
  pass (FR-009, FR-010).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Every candidate's report counts the no-progress turns (Priority: P1)

The owner sees, for each team and candidate, how many turns the player spent making no progress and in which matchups, next to
the clear rate.

**Why this priority**: without a measure the fix cannot be shown to do anything. The failure count covers a fraction of the loops.
The retune doc (§4 item 4) asks for such counts as standard output.

**Independent Test**: run the count on the cached v5 and reference sides' logs (or a replay) and on hand-built logs with a known
answer.

**Acceptance Scenarios**:

1. **Given** a hand-built log with a 5-turn Wish loop (the trainer's active is the same Pokemon and loses no HP, gets no status,
   no stat drop and no new hazard on its side), **When** counted, **Then** it shows one no-progress stretch of 5 turns, attributed
   to the trainer and the two Pokemon.
2. **Given** a hand-built log where the foe takes poison damage every turn, **When** counted, **Then** no stretch is counted (the
   poison is progress).
3. **Given** a hand-built log of a switch loop (the player switches back and forth while the trainer's active stays in and
   loses no HP), **When** counted, **Then** it is a stretch.
4. **Given** v5's and the reference's sides on stall and heal, **When** counted, **Then** the report gives stretches per gauntlet,
   turns in them, and the top matchups, and the Gardevoir-Alakazam loop is among heal's top matchups (positive control).

---

### User Story 2 - The search stops preferring no-progress actions (Priority: P1)

With the knob on, in a position where an action that makes progress is available and the loop cannot go on for ever, the search
no longer picks the action that changes nothing.

**Why this priority**: this is the fix itself.

**Independent Test**: hand-built positions and the diagnosis positions, scored with the knob on and off. "The knob" here means
each of the two knobs (A and B), tested separately.

**Acceptance Scenarios**:

1. **Given** the Gardevoir position (Gardevoir at about 30% with a pending Wish against Lucian's Alakazam at 76/144, which
   outspeeds it), **When** scored with the knob on, **Then** the search picks an attack over the failing Wish, and the scores are
   logged with the breakdown that explains the knob-off tie among the attacks.
2. **Given** stall's Blissey against Cynthia's Togekiss with Stealth Rock already up and Toxic available, **When** scored with the
   knob on, **Then** the search does not pick Stealth Rock.
3. **Given** a position where every action changes nothing (the indifferent ties), **When** scored with the knob on, **Then** the
   choice is any of the tied actions, and the knob does not create a preference that is not there.
4. **Given** a stalling line that does make progress (the foe takes Toxic or Leech Seed damage, or a hazard will hurt its
   switch-ins), **When** scored with the knob on, **Then** it is not penalised as no-progress.
5. **Given** the knob off, **When** any position is scored, **Then** the score is byte-identical to today's.

---

### User Story 3 - The knob is tuned, then judged on the full panel against v5 (Priority: P1)

The owner sees the chosen setting on all eight R0 teams in levels, with the no-progress counts, and the verdict under the rule.

**Why this priority**: the owner judges player changes by the levels rule, not by the count alone.

**Independent Test**: paired gauntlets against `expectimax2-v5` on the same seeds, converted with 050's step table.

**Acceptance Scenarios**:

1. **Given** the grid (both knobs, A and B, at their stated strengths), **When** played at 2,000 paired gauntlets per team on the grid teams,
   **Then** the report gives each setting's change in levels with its interval, the no-progress counts and the speed, and the
   setting is chosen by the pre-stated rule (FR-009).
2. **Given** the chosen setting, **When** played on all eight teams, **Then** the report gives each team's change in levels with its
   interval against `expectimax2-v5` and against the reference, the stall gap, the no-progress counts before and after, and the speed cost.
3. **Given** the result, **Then** the validation log states whether the setting meets the rule, and if not, which teams fail.

---

### Edge Cases

- **Indifferent ties** (no action does anything): the knob must not invent a preference; any tied action is acceptable.
- **Stalling that makes progress** (Toxic, Leech Seed, weather or hazard damage, the foe burning PP on a move that cannot hurt):
  not a no-progress action. Only the opposing side's state counts as progress (its HP, status, stat stages, hazards on its side,
  members left), plus the player's own state where the move itself changes it for the better (a needed heal, a boost).
- **A heal that is needed** (Soft-Boiled at 40%) is progress for the player even though the foe is unchanged; a heal at full HP,
  or one undone by the hit it waits for every turn, is the loop case.
- **Waiting out a foe's turn-limited effect** (Reflect, a screen, weather, a sleeping foe) can be the right play; the count
  reports it, and the fix judges it only through the clear rate, not by rule.
- **The player has no move that makes progress** (all attacks ineffective, Struggle): then no-progress is the best there is, and
  the knob must leave the choice unchanged.
- **The trainer AI's own stalling** (its heals, Protect) is not the player's no-progress; the count is about the player's
  choices.
- **Switch loops** (049's Rotom/Weavile pivot against Alakazam): 049 found that loop wins on b2thr; the knob must not break
  winning pivots. b2thr is a loss screen for exactly this.
- **Determinism:** the knob must not advance any random stream; the search stays deterministic.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The diagnostics MUST count, per gauntlet side, **no-progress stretches**: runs of consecutive turns, with the
  trainer's active the same Pokemon, in which the opposing side makes no loss of HP, gets no new status, no lowered stat stage,
  no new hazard on its side and no member lost. A stretch MUST be at least the minimum length (default 3 turns; research may
  change it with a reason) and MUST record the trainer, the two actives and the player's actions in it.
- **FR-002**: The diagnostics MUST also keep today's failed-move count, and MUST count "-immune" results with the failures.
- **FR-003**: The counts MUST be standard output for every candidate in the panel report (stretches per gauntlet, turns in them,
  top matchups), computed from the game logs the panel run already produces, with no extra replay. Cached sides from before this
  feature keep counts only (no logs), so their no-progress counts come from one replay on the same seeds.
- **FR-004**: The model MUST offer two knobs (each off by default, each a candidate key) that make the search stop preferring an
  action whose modelled effect makes no progress over an available action that does (clarify Q1):
  - **Stall budget (A):** a no-progress line loses value according to how long the player could keep it up (the PP or HP it
    costs), so a loop that must end soon is not scored as if it could last.
  - **Progress tie-break (B):** at the decision, when the top-scored action makes no progress and an action that makes progress
    scores within a margin of it, the progress action is chosen.
  The exact form of each is fixed in research from the score breakdown of the diagnosis positions.
- **FR-005**: With both knobs off, every score MUST be byte-identical to today's. v1, v2, v4 and v5 MUST be unchanged, and every
  replay fixture, digest and determinism test MUST pass unchanged.
- **FR-006**: The knob MUST NOT change the state the search continues from, and MUST NOT advance the battle's or the real AI's
  random streams.
- **FR-007**: The knob MUST NOT change the choice in a position where no action makes progress (the indifferent ties and the
  no-attacking-option case).
- **FR-008**: The grid MUST hold both knobs (A and B), each at the strengths stated before the run, played against
  `expectimax2-v5` at 2,000 paired gauntlets on stall and heal (where the loops are) and on b2thr (the switch-loop screen).
- **FR-009**: The setting MUST be chosen by this rule: among settings where no grid team's interval lower end is below -0.5 of a
  level, against `expectimax2-v5` and against the reference alike (clarify Q2), the highest stall change in levels against v5 wins; ties within 0.05 of a level go to the weaker setting. If none qualifies, the
  knob stays off and the finding is logged.
- **FR-010**: The chosen setting MUST be measured on all eight R0 teams at 2,000 paired gauntlets on R0 seeds, paired against
  `expectimax2-v5` and against the reference `expectimax2-v4?kPly2=2` (whose sides are cached from 047), converted to levels with
  `runs/050-evidence/steps.json` (050's `levels.py` conversion). The validation log MUST state the verdict: it passes only if
  no team loses more than 0.5 of a level in either comparison and the stall gap narrows (clarify Q2).
- **FR-011**: The README and the retune doc MUST describe the knobs, the count, the result and its cost.
- **FR-012**: This feature MUST NOT register a new named player or change any default policy; how a passing setting lands is the
  owner's decision.

### Key Entities

- **No-progress stretch**: a run of consecutive turns with the trainer's active unchanged and nothing lost on the opposing side;
  attributes: gauntlet, trainer, the two actives, length, the player's actions.
- **Progress**: a change on the opposing side (HP lost, status, lowered stat, hazard on its side, member lost), or a change the
  player's own move makes for the better on its side.
- **The knobs**: the stall budget (A) and the progress tie-break (B), each off or a strength; off in v1, v2, v4 and v5.
- **Comparison base**: `expectimax2-v5`; R0 panel and seeds as in 047 and 050; step table `runs/050-evidence/steps.json`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The count gives the stated result on each hand-built log of US1, and on v5's heal side the Gardevoir-Alakazam loop
  is among the top matchups.
- **SC-002**: Each US2 scenario shows the stated result on its position; with both knobs off the scores equal today's exactly.
- **SC-003**: With both knobs off, the Node suite passes with all digests unchanged; v5 on 200 R0 seeds of b2 and stall gives 0
  discordant pairs against `main`.
- **SC-004**: On stall and heal, the chosen setting reduces no-progress turns per gauntlet against v5 (both reported with their
  counts).
- **SC-005**: The panel verdict is stated: every team's change in levels with its interval in both comparisons, the stall gap before and after, and
  pass or fail under the rule.
- **SC-006**: The speed cost on the panel is measured and stated.
- **SC-007**: Both gates pass: Node inside `sim/`, and the full pytest.

## Assumptions

- **Expected size.** The failing moves alone bound stall's gain at about 0.3 of a level; the broader loops may add some. A small
  or null result is a valid outcome and is recorded as such (as 048 and 049 were).
- **Methods** (clarify Q1): the stall budget (A) and the progress tie-break (B) are both built; the grid chooses. A leaf term that
  values the opposing side's losses more (C) was not chosen: it is the broadest and, by 049's lesson, the likeliest to break
  winning pivots.
- **Two comparisons** (clarify Q2): against `expectimax2-v5` (the fix's own effect; v5 is the base it is built on) and against
  the reference (the owner's rule as written, so losses cannot add up across features). The reference's 2,000-gauntlet sides are
  cached from 047 and are reused if an identity check shows the reference plays the same under this feature's code; otherwise
  they are rerun (about 3 minutes per team).
- **The count reads logs.** It is computed from the game's logs, so it is the same for every player and needs no model.
- **Cost.** All local, no paid compute. Grid: about 3 teams × (2 knobs × about 3 strengths) × 2,000 gauntlets, about 2 h. Panel: 8 teams × 2,000,
  about 40 min. Gates: about 2 h.
- **Out of scope:** own flinch odds and second-ply switches (later R3 parts); the 047 / 049 revisit (after this feature); changing
  the default player (R5).
