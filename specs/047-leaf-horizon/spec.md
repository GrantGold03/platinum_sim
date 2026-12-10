# Feature Specification: The player's position score sees the residual effects past its two-turn look-ahead (047, v5 retune R2)

**Feature Branch**: `047-leaf-horizon`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "continue with R2" (owner, 2026-12-10). R2 of the v5 retune (docs/v4-retune-research.md §2 B, §5, §6):
leaf terms for what lies past the horizon, by method A (each effect's value hand-derived from the game rules in the leaf's HP unit,
with only the number of future turns counted tuned by paired battles on the stall and heal teams; method C open as a fallback). The
owner's decided order: R1 (046, merged), then R2 shipped with `kPly2: 2` as `expectimax2-v5`. Under the decided acceptance rule,
R2 or R3 must win back 046's rain-team loss before v5 ships.

## Clarifications

### Session 2026-12-10

- Q: Register `expectimax2-v5` as the default in this feature, or separately? → A: a separate small feature after the panel
  verdict allows it (FR-011, Assumptions).
- Q: Which teams screen the horizon grid for losses? → A: stall and heal pick H; the rain team is also run for each grid value and
  excludes any value with a supported loss there against the base (FR-005, FR-006).

## Overview

The battle player (`expectimax2`) looks two turns ahead and then scores each position it reaches (the **leaf**). The leaf counts,
per living Pokemon, 0.25 plus its HP fraction minus a fixed status penalty, together with the opponent's Full Restores, stat stages,
screens and hazards. It has **no term for anything that happens after those two turns** (research §2 B):
- Toxic's damage growing each turn, and poison or burn damage over the coming turns;
- Leech Seed's drain, Ingrain and Aqua Ring's heals, Leftovers and Black Sludge;
- a Wish that lands on the next turn;
- sandstorm and hail damage, a weather or screen running out.

The R0 measurement showed what this costs:
- **A worse set looks better.** The stall team (Blissey with Softboiled, Toxic, Protect and Stealth Rock) clears 0.73 against 0.93
  for the attacking check team. More search does not close that gap.
- **Wasted turns.** The player heals at full HP (309 failed Soft-Boileds per 2,000 gauntlets) and uses Wish while one is pending
  (137).

To the player, a Toxic or a Leech Seed is worth only the two turns it sees.

**The idea (method A).** The model already simulates every one of these end-of-turn effects turn by turn, each checked against the
decomp (features 040 to 042). The new leaf rolls a position forward through **H more end-of-turn steps with no moves made**, then
scores it with today's leaf.
- **What H counts:** H more turns of Toxic, poison, burn, seeds, roots, rings, Leftovers, weather damage, a pending Wish, and screens
  and weather counting down. A Pokemon the residuals knock out counts as knocked out.
- **What the values are:** each one is the game's own rule, in the leaf's unit (a fraction of max HP), with no new fitted weight.
- **What is tuned:** the single number H (method A), by paired battles on the stall and heal teams.
- **What is held fixed:** H = 0 is today's leaf.

This feature delivers the knob, its tuning and its measurement. Registering `expectimax2-v5` as the default is a separate, later
step (see Assumptions).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The position score counts the residual effects of the coming turns (Priority: P1)

The owner sets the horizon H, and the player's score for a position includes what the end-of-turn effects will do over the next H
turns, by the game's rules, with no moves made.

**Why this priority**: the stall and heal sets are mis-ranked today because the player cannot see their payoff (R0). Ranking sets
correctly is the tool's goal (constitution 1.5.1).

**Independent Test**: hand-built positions. A badly poisoned foe at a given counter is worth less to the foe with H > 0 by exactly
the game's Toxic damage over H turns. The same holds for a seeded foe, a rooted player, a pending Wish, Leftovers, and sandstorm on a
non-immune Pokemon. With H = 0 the score equals today's.

**Acceptance Scenarios**:

1. **Given** a foe badly poisoned at counter n with HP h, **When** the leaf is scored with horizon H, **Then** the foe's HP term is
   h minus the sum of the game's Toxic damage for counters n+1 to n+H, capped at h (a Pokemon the residual knocks out counts as
   knocked out).
2. **Given** a seeded foe and a player Pokemon in the seeder's position, **When** scored with horizon H, **Then** the HP moved each
   turn follows the model's Leech Seed rule (max(1, maxHP/8), capped; Big Root on the heal; Liquid Ooze and Magic Guard as
   modelled).
3. **Given** a pending Wish that lands within H turns, **When** scored, **Then** the Pokemon in the position gains the Wish heal,
   capped at its missing HP.
4. **Given** horizon 0 (and every existing policy), **When** any position is scored, **Then** the score is byte-identical to today's.

---

### User Story 2 - The horizon is tuned by battles on the stall and heal teams (Priority: P1)

The owner gets a measured choice of H: a small grid of horizons played on the stall and heal teams against the current base, with
the clear rates and the failed-move counts.

**Why this priority**: H is the only tuned number in method A (owner, 2026-12-09). Too short sees nothing; too long may over-value
residuals the opponent would switch away from.

**Independent Test**: each grid value against the base on the same seeds, McNemar exact, with failed moves counted from the logs.

**Acceptance Scenarios**:

1. **Given** the grid of horizons, **When** each is played on the stall and heal teams at 2,000 paired gauntlets, **Then** the report
   gives each one's clear rate against the base, p, failed Soft-Boileds and Wishes, and speed.
2. **Given** the grid result, **When** H is chosen, **Then** the rule (FR-006) picks it, and the choice and its reason are logged.

---

### User Story 3 - The chosen horizon is measured on the whole R0 panel (Priority: P1)

The owner sees the chosen horizon on all eight R0 teams under the decided acceptance rule, including whether 046's rain loss is won
back.

**Why this priority**: the decided rule judges v5 as a whole (no supported loss on any panel team; the player-made gaps between kinds
of set closed or narrowed). This measurement is the evidence for whether v5 can ship after R2, or needs R3 first.

**Independent Test**: the base with the chosen H against the base, and against the reference `expectimax2-v4?kPly2=2` (v5's
comparison), 2,000 paired gauntlets per team.

**Acceptance Scenarios**:

1. **Given** the chosen H, **When** played on the eight teams, **Then** the report gives every team's clear rate, discordant pairs
   and p against the base and against the reference, the stall gap, the rain team's result, voluntary switches on the B2 teams, and
   speed.
2. **Given** the result, **When** judged by the decided rule, **Then** the validation log states whether v5 (the reference + 046 +
   047) meets it. If not, it states which team fails and what R3 must address.

---

### Edge Cases

- **Residual knockouts:** a Pokemon the roll-forward knocks out counts as knocked out (alive weight lost), and no replacement is
  modelled during the roll-forward.
- **Terminal positions** (one side has nothing left) are scored as today; no roll-forward.
- **The AI's Full Restore:** the leaf's existing rule (a Full Restore on a low active, counted against the foe) applies after the
  roll-forward, on the rolled HP.
- **Weather that ends inside the horizon** stops dealing damage when it ends, as the model's weather step does. Screens count down
  and the screen term shrinks.
- **Benched Pokemon** take no residual damage (only actives are affected by the end-of-turn steps, as in the game), and their Toxic
  counters do not advance.
- **The status penalty** (a fixed amount per status) stays. Residual damage is counted in addition, through HP. Whether that counts
  poison twice is the tuning's question (H decides how much residual is seen).
- **Speed:** each leaf costs H extra end-of-turn steps. The cost is measured and stated.
- **Determinism:** the roll-forward draws no random numbers; end-of-turn effects with chances do not occur in the modelled set.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The player's model MUST offer a horizon knob H (an integer, 0 to 8). With H > 0, the leaf of a non-terminal position
  is today's leaf applied to the position rolled forward through H end-of-turn steps, with no moves, no switches and no AI actions.
  Each step is the model's existing end-of-turn rule (the decomp-checked weather, Wish, Ingrain, Aqua Ring, Leftovers / Black Sludge,
  Leech Seed, status residuals, the weather abilities, screen and weather countdowns).
- **FR-002**: H = 0 MUST be today's leaf, byte-identical. H is 0 in v1, v2 and v4. Every existing decision, replay fixture, digest and
  determinism test MUST be unchanged.
- **FR-003**: H MUST be settable as a candidate key on `expectimax2-v4?...`.
- **FR-004**: The roll-forward MUST NOT change the state the search continues from. It scores a copy.
- **FR-005**: The horizon MUST be tuned on the stall and heal teams, with the rain team run as a loss screen (clarify Q2). The base
  is `expectimax2-v4?kPly2=2&hitClear=1` (the reference with 046). The grid is H in {1, 2, 4, 8}, at 2,000 paired gauntlets per team
  and value, McNemar exact, with failed Soft-Boileds, Wishes and the other failed moves counted from the logs.
- **FR-006**: The chosen H is the grid value with the highest summed clear rate over the stall and heal teams among those with no
  supported loss (p < 0.05 against it) on stall, heal or rain. On a tie (within 0.5 points), the smaller H wins (faster, nearer today). If every value loses, H = 0 is
  kept and method C is raised (owner's fallback).
- **FR-007**: The chosen H MUST be measured on all eight R0 panel teams against the base and against the reference
  `expectimax2-v4?kPly2=2`, at 2,000 paired gauntlets per team. The report gives the stall gap, the rain result, voluntary switches on
  the B2 teams, and speed.
- **FR-008**: The validation log MUST state whether the reference + 046 + 047 (with the chosen H) meets the decided v5 acceptance
  rule, and if not, which teams fail.
- **FR-009**: Every step the roll-forward uses MUST be the model's existing, decomp-cited end-of-turn code. No new effect values are
  invented (Principle I; method A).
- **FR-010**: The README MUST describe the horizon (what the player now sees past two turns, the chosen H, its measured effect and
  cost) and update the "does not model" list.
- **FR-011**: This feature MUST NOT register `expectimax2-v5` or change any default policy.

### Key Entities

- **Horizon H**: the number of end-of-turn steps rolled forward before a leaf is scored; 0 = today.
- **Base**: `expectimax2-v4?kPly2=2&hitClear=1`, the reference with 046's fix.
- **Reference**: `expectimax2-v4?kPly2=2` (decided 2026-12-09).
- **R0 panel**: the eight teams and seeds of `research/v5-retune/`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For each effect in FR-001, a hand-built position shows the leaf with H > 0 equal to today's leaf on the position after
  H end-of-turn steps. With H = 0, the leaf equals today's exactly.
- **SC-002**: With H = 0, the Node suite passes with every replay and determinism digest unchanged, and v4 on 200 R0 seeds of b2 and
  stall gives 0 discordant pairs against `main`.
- **SC-003**: The grid (FR-005) is run and H chosen by FR-006, with the choice logged.
- **SC-004**: On the stall team, the chosen H clears at least as well as the base, with no supported loss. The target is a supported
  gain (narrowing the stall gap); a non-gain is reported plainly, not hidden.
- **SC-005**: The panel run (FR-007) is complete, and the v5 acceptance verdict (FR-008) is stated, including whether the rain team
  is back to the reference's level.
- **SC-006**: The speed cost of the chosen H over the panel is measured and stated (gauntlets per second against the base).
- **SC-007**: Both gates pass: the Node suite inside `sim/`, and the full pytest.

## Assumptions

- **v5 registration is separate (clarify Q1).** Registering `expectimax2-v5` (the reference's `kPly2: 2`, 046's `hitClear`, this feature's H) as
  the default is a later, small feature. It changes every reported level, replay fixtures and the README's player section, and it
  waits until the panel verdict (FR-008) says v5 meets the acceptance rule. That may need R3 first, for the rain loss.
- **The base includes 046.** The owner adopted `hitClear` for v5, so the horizon is tuned on top of it.
- **No residual randomness.** The roll-forward uses no random numbers: the modelled end-of-turn effects are deterministic (sleep
  and freeze counters change at move time, not at turn end).
- **Cost.** All runs are local, on this machine, with no paid compute. The grid is about 12 sides (four values on three teams) plus the base on each; the panel about 16 more. At
  roughly 3 minutes a side (plus the horizon's cost), that is about 2 hours of runs, plus the gates (about 2 h).
- **The fixed status penalties stay** (method A adds no new weights). If double-counting shows up as over-valued poison, that is
  evidence for method C.

## Out of Scope

- Registering v5 or changing any default (FR-011).
- The search-shape items (R3): do-nothing moves, own flinch odds, second-ply switches.
- New effect values or fitted weights (method C), unless method A fails (FR-006).
- Healing at full HP and a second Wish as move choices. They are measured as diagnostics; they are not fixed directly here.
