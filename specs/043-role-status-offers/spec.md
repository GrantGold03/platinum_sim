# Feature Specification: The optimizer offers status moves by each species' role

**Feature Branch**: `043-role-status-offers`

**Created**: 2026-12-07

**Status**: Draft

**Input**: User description: "start with the spec. you propose the split" (owner, 2026-12-07). The feature, as scoped by the owner on
2026-12-04 (FUTURE-FEATURES): "043, the optimizer offers status moves, by each species' role: every one of the six members is
examined for the most useful way to use that species, and the number of status moves offered follows from it. Examples from the
owner: Garchomp gets at most one setup move (Dragon Dance or Swords Dance) with three attacks; Blissey is best as Toxic, Softboiled,
Protect and Stealth Rock. Expected risk: the player looks two turns ahead, so long stall plans are undervalued; 043 measures that
gap." Conditions carried from 042: no Roar or Whirlwind offer without revisiting the ledger entry
`mech-toxic-spikes-synchronize-after-drag`; TM76 (Stealth Rock) has one copy, so one member at most; a move only a pre-evolution
learns may be offered, with the report's delayed-evolution note. 044 (weather moves with the rocks, the screens with Light Clay,
the drains and over-time heals with Big Root, Dream Eater) and the v4 retune come after.

## Overview

Today the optimizer offers each member attack sets, plus at most one **setup set** (three attacks and the best self-boosting move
the battle player models). The screen's player (greedy-v1) never uses a status move, so the setup set is not screened: after the
level bisection, the **setup check** plays the team with it against the team without it (paired runs, McNemar exact) and adopts it
only if it clears significantly more often. No other status move is ever offered, although the battle player (expectimax2-v4) now
models most of them: the statuses (sleep, paralysis, poison, bad poison, burn, Yawn), the half-HP heals and Rest, Protect and
Detect, the two-stage stat drops on the foe, and since 042 Stealth Rock and Toxic Spikes.

This feature gives each member a **role**, decided from the species' base stats, and offers **role sets** whose number of status
moves follows from the role. The role sets are tested the way the setup set is tested today.

### The proposed split (owner asked Claude to propose it, 2026-12-07)

Let *offence* be the higher of the species' base Attack and Special Attack, with Attack doubled for a species that can have Huge Power or
Pure Power (Azumarill and Marill, Thick Fat or Huge Power; Medicham and Meditite, Pure Power only; Azurill). Speed is not compared.

| Role | Rule (base stats) | Status moves in a role set | Examples (allowed species) |
|---|---|---|---|
| **Attacker** | offence at least the highest of base HP, Defence and Special Defence | at most **1**, with 3 attacks | Garchomp (Atk 130), Infernape, Staraptor, Weavile, Lucario, Gyarados, Roserade, Gardevoir, Togekiss, Rotom, Azumarill and Medicham (doubled Attack) |
| **Bulky attacker** | not an attacker, offence at least 80 | at most **2**, with at least 2 attacks | Snorlax (HP 160, Atk 110), Gliscor (Def 125, Atk 95), Milotic (SpD 125, SpA 100), Hippowdon, Bronzong, Steelix, Spiritomb, Vaporeon |
| **Support** | not an attacker, offence below 80 | up to **4**, with at least 0 attacks | Blissey (HP 255, SpA 75), Umbreon, Bastiodon, Probopass, Altaria, Uxie |

Over the 88 final-stage species legal before the Champion (computed 2026-12-07 from the game data and the availability ledger):
51 Attackers, 23 Bulky attackers, 14 Support. The rule applies to every stage (a pre-evolution is classed by its own stats).

The thresholds are search tuning, not game facts; they are stated in the README and in every report, and FR-012 measures them.

What a role set may hold, by role:

- **Attacker**: one of a setup move (today's setup set, kept as it is) or one **utility move**: a status-inflicting move, Stealth
  Rock or Toxic Spikes. Garchomp therefore gets at most one of Swords Dance, Stealth Rock or a status move, never two.
- **Bulky attacker**: up to two status moves from: one half-HP heal or Rest, one utility move, one setup move, Protect or Detect.
- **Support**: up to four status moves from the same groups, at most one of each kind (one heal, one status-inflicting move, one
  hazard of each kind, one Protect, one setup move), the rest attacks. Blissey's expected set: Toxic, Softboiled, Protect, Stealth
  Rock.

**Moves offered by 043** (each one modelled by the battle player today; none modelled as having no effect):

| Group | Moves (examples) |
|---|---|
| setup (today's) | Swords Dance (23), Agility (11), Rock Polish (8), Nasty Plot (7), Amnesia (7), Calm Mind (4, by level-up only), Dragon Dance (2), Belly Drum (1), ... (the player's SELF_BOOSTS table) |
| status-inflicting | Toxic (87), Yawn (7), Hypnosis (6), Thunder Wave (5, by level-up only), Sing (5), Stun Spore (3), Grass Whistle (3), Poison Powder (2), Sleep Powder (1) |
| heals | Rest (87), Roost (14), Synthesis (9), Recover (3), Moonlight (3), Morning Sun (2), Softboiled (1), Heal Order (1) |
| protection | Protect (87), Detect (5) |
| hazards | Stealth Rock (19; TM76, one copy), Toxic Spikes (3) |
| two-stage foe drops | Screech (15), Charm (9), Scary Face (6), Metal Sound (3), Feather Dance (1), Fake Tears (1) (owner rule: one-stage drops are not offered) |

The counts are final-stage species legal before the Champion that can learn the move (computed 2026-12-07, research R1). TM04 (Calm
Mind), TM08 (Bulk Up), TM61 (Will-O-Wisp) and TM73 (Thunder Wave) are Battle Frontier items (post-game), so those moves come only by
level-up; Spore, Glare, Milk Drink, Slack Off, Dark Void, Lovely Kiss and Cotton Spore have no final-stage learner among the allowed
species.

**Not offered by 043**: weather moves, Reflect and Light Screen, Leech Seed, Ingrain, Aqua Ring, Wish, Dream Eater (044); Roar and
Whirlwind (the 042 condition; the player does not model them either); every move the player models as having no effect (Spikes,
Taunt, Encore, Substitute, Baton Pass, Trick Room, confusion, attraction, ...); one-stage foe drops (owner).

## Clarifications

### Session 2026-12-07

- Q: Which rule gives each member its role? (Options shown: A, the base-stat rule; B, A plus a bulk test HP+Def+SpD >= 2x offence
  that moves bulky species to Support, shown to empty the Bulky role on the 88 final-stage legal species, 22 of 23 still at 2.5x; C,
  no roles.) → A: rule A, with Speed left out of the comparison (Claude's correction: with Speed in, Infernape and Weavile were not
  Attackers) and Attack doubled for Huge Power / Pure Power species (Azumarill, Medicham).
- Q: How many role sets does the role check test per member? → A: up to 2 per Attacker (today's setup set counts as one of the two)
  and up to 3 per Bulky attacker or Support member; the sets tested for one member differ in at least one status move. Estimated
  cost per extra set (042's throughput, 12 to 17 v4 gauntlets/s on 16 workers): quick 6 to 8 s, standard 12 to 17 s, thorough 24 to
  33 s, up to twice that for stall sets; none on the B2 team (all Attackers).
- Q: How many paired runs does the role check use per role set? → A: C′, a sequential test: batches of the preset's ability-screen
  count (quick 100, standard 200, thorough 400), up to 4 batches; after each batch adopt if McNemar exact p < 0.05 with the role set
  ahead, stop (keep the current set) if p >= 0.5 or the role set is not ahead, else run the next batch. Simulated (evidence/power043.py,
  4,000 trials per cell, discordance 8% and 15%): false adoption 2.7% to 3.2%; a 3-point gain adopted 25% to 36% of the time (B, a
  fixed 2x: 14% to 25%); 125 to 185 runs per set on average (quick), 400 at most. Today's setup set keeps today's fixed count.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Each member is offered the sets its role calls for (Priority: P1)

The player gives the optimizer six species. For each member the optimizer decides its role from the species' base stats, builds
the role sets that member can legally carry, and names the role and the sets in the result.

**Why this priority**: it is the offer itself; without it nothing downstream can choose a status move.

**Independent Test**: build the candidates for Garchomp and Blissey (and one bulky attacker) without running any battle, and read
their roles and role sets.

**Acceptance Scenarios**:

1. **Given** Garchomp, **When** its candidates are built, **Then** its role is Attacker and every offered set has at most one status
   move and at least three attacks.
2. **Given** Blissey, **When** its candidates are built, **Then** its role is Support and one of its role sets is Toxic, Softboiled,
   Protect and Stealth Rock (each legal for Blissey through a move source the legality code accepts).
3. **Given** a member whose species learns no offered status move, **When** its candidates are built, **Then** it is offered no role
   set and the result says why.
4. **Given** a role set that needs a move only a pre-evolution learns, **When** it is offered and later chosen, **Then** the report
   carries the delayed-evolution note for that member.
5. **Given** two members whose role sets both want Stealth Rock, **When** the team is built, **Then** at most one carries it (TM76 has
   one copy) and the other's set uses its next-best utility move.

---

### User Story 2 - The optimizer tests the role sets and keeps one only when it is better (Priority: P1)

After the level bisection, the optimizer plays the team with each member's role set against the current team and adopts it only when
it clears significantly more often, as today's setup check does. The result records each comparison.

**Why this priority**: an offered set the optimizer cannot evaluate is useless, and a set adopted without support would make the
advice worse (Constitution, FR-019 of 001: not "better" without support).

**Independent Test**: run a quick optimization on a team with a Support member and a team without one, and read the role-check
entries in result.json.

**Acceptance Scenarios**:

1. **Given** a winner after the bisection, **When** the role check runs, **Then** each member's role sets are tested in a fixed
   order on paired seeds, and each entry records the set, the clear rates, the discordant counts, the p-value and whether it was
   adopted.
2. **Given** a role set that is not significantly better, **When** the check ends, **Then** the member keeps its current set.
3. **Given** the same request twice (any worker count), **When** both run, **Then** the results are identical (determinism, SC-004 of
   001).
4. **Given** the option that turns the role offers off, **When** a request runs with it, **Then** the result is byte-identical to
   today's (`main` before 043) on the same request.

---

### User Story 3 - The stall gap is measured (Priority: P2)

The owner expects the two-turn player to undervalue long stall plans (Toxic and a heal over many turns). The feature measures how
large that gap is on a team that offers such a set, and records it for the retune.

**Why this priority**: it decides whether a Support role set can ever be adopted with today's player, and it is evidence the retune
needs; it does not block the offer.

**Independent Test**: a paired measurement on a constructed team with a Support member (Blissey), its role set against its best
attack set, plus the move-use counts.

**Acceptance Scenarios**:

1. **Given** the constructed team, **When** 2,000 paired gauntlets run under Shift on fresh seeds with the role set and with the
   attack set, **Then** the clear rates, the p-value, the per-trainer tally and the counts of each status move used are recorded in
   the validation log and in FUTURE-FEATURES' retune notes.

---

### User Story 4 - Accepted on both codes (Priority: P3)

The B2 quick optimization runs on `main` and on the branch with the same request, and the two results are compared under the merge
rule (FR-014).

**Why this priority**: it is the merge gate.

**Independent Test**: the two runs and their comparison.

**Acceptance Scenarios**:

1. **Given** the B2 quick request, **When** it runs on both codes, **Then** either the winners, levels and candidate snapshot (the
   attack sets) are identical and no role set was adopted, or a role set was adopted and the branch's final average level is not
   higher than `main`'s.

### Edge Cases

- A species whose offence equals its highest of HP, Defence and Special Defence counts as an Attacker (ties count; e.g. doubled-Attack
  Azumarill, 100 against HP 100).
- The Marill line has Thick Fat or Huge Power; the role is decided before the ability screen, so the doubling applies because the
  species can have Huge Power. The ability screen still picks the ability; a role set chosen with Thick Fat is still tested as usual.
- An alternate form or NPC-trade variant has the same base stats as its species, so it has the same role.
- A Support member that learns no attack still gets a role set, with up to four status moves; if it learns fewer than four legal
  moves in total, the set is shorter.
- A status-inflicting move that no League Pokemon can be affected by (type or ability immunities) is not offered (e.g. Toxic against
  a League made only of Poison and Steel types; it does not occur, but the rule is stated).
- Stealth Rock, Toxic Spikes and a single-copy TM: the team allocation (026) assigns the copy to the member it helps most; the others
  fall back.
- A role set with a pre-evolution move raises the member's floor level only through the legality code's minimum level, as today.
- A member that already carries a status move in its attack set (none does today: greedy-v1 scores status moves 0) is unchanged.
- The setup set is today's for an Attacker; it is not tested twice.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The optimizer MUST assign each member one role (Attacker, Bulky attacker, Support) from its species' base stats by
  the rule in the Overview, and record the role and the rule's inputs in result.json.
- **FR-002**: The optimizer MUST offer only status moves the battle player models (expectimax2-v4 with its default knobs) as having an
  effect, from the groups in the Overview; it MUST NOT offer the moves listed as "Not offered by 043".
- **FR-003**: The number of status moves in a role set MUST follow the role: Attacker at most 1, Bulky attacker at most 2, Support
  at most 4; at most one move of each group kind per set (one heal, one status-inflicting move, one setup move, one Protect or
  Detect, one of each hazard, one two-stage drop).
- **FR-004**: Every move in a role set MUST be legal for the member through the legality code at the member's level, and every role
  set the optimizer outputs MUST pass the independent validator (Constitution III).
- **FR-005**: Status moves in a role set MUST be chosen by a stated scoring rule over the League's parties (search tuning, named as
  such in the README), so that a status-inflicting move is never offered when no League Pokemon can be affected, and a hazard is
  valued by the League Pokemon it touches.
- **FR-006**: Copy limits MUST hold team-wide: at most one member carries TM76's Stealth Rock and at most one TM06's Toxic (one copy,
  Route 212 South; checked 2026-12-07), unless a member learns the move by another source (level-up, tutor, pre-evolution); every
  other single-copy TM (e.g. TM51 Roost) and tutor limit is enforced as today (the team allocation and `resources.repair`).
- **FR-007**: The role sets MUST be tested after the level bisection by a **role check** that extends today's setup check: paired
  runs with the request's player policy on seeds derived from the request seed, McNemar exact, in a fixed member order. Each role
  set is tested sequentially: batches of the preset's ability-screen count, at most 4; after each batch the set is adopted if
  p < 0.05 with the role set ahead, and the test stops without adoption if p >= 0.5 or the role set is not ahead. Each comparison
  (batches run, discordant counts, p-value at each look, verdict, adopted) is recorded in result.json. Today's setup set keeps
  today's single fixed batch.
- **FR-008**: The role check MUST test at most 2 role sets per Attacker (today's setup set counts as one) and at most 3 per Bulky
  attacker or Support member, in the shape order of research R4 (status moves chosen by the scoring rule, FR-005) among sets that
  differ pairwise in at least one status move; the
  extra run time MUST be measured on the B2 quick run and on a team with a Support member, and recorded.
- **FR-009**: The screen (greedy-v1) MUST be unchanged; role sets are not screened, as setup sets are not today.
- **FR-010**: An option MUST turn the role offers off; with it, a request MUST give a result identical to `main` before 043 once the volatile fields (code versions, timings) are removed.
- **FR-011**: The report (result.json and the CSV) MUST name each member's role (team.txt, the Showdown export, has no field for it
  and is unchanged), and for a chosen role set with a pre-evolution move the existing delayed-evolution note MUST appear.
- **FR-012**: The stall gap MUST be measured (User Story 3) and recorded in the validation log and in FUTURE-FEATURES' retune notes.
- **FR-013**: The README MUST describe the roles, the thresholds, the offered moves, what is not offered and why, and the role check.
- **FR-014** (merge rule): on the B2 quick request, either the result equals `main`'s (winners, levels, attack sets; no role set
  adopted), or a role set was adopted and the final average level is not higher than `main`'s. Otherwise the feature does not merge
  until the owner decides.
- **FR-015**: The battle player (expectimax2 v1, v2, v4), the trainer-AI port and the replay MUST be unchanged (byte-identical
  replays).

### Key Entities

- **Role**: one of Attacker, Bulky attacker, Support; derived from base stats; carried per member.
- **Role set**: a four-move set (fewer if the member knows fewer legal moves) with a role-bounded number of status moves; carries its
  role, its status moves by group, and its legality sources.
- **Role-check entry**: slot, set, levels, paired-run count, clear rates, discordant counts, p-value, verdict, adopted.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Garchomp's offered sets each carry at most one status move; Blissey is offered Toxic, Softboiled, Protect and Stealth
  Rock as a role set (unit tests on the candidates, no battle run).
- **SC-002**: Every role set the optimizer can output passes the independent validator (test over the standing teams' species and the
  owner's two examples).
- **SC-003**: With the option off, the B2 quick result is identical to `main`'s once the volatile fields are removed.
- **SC-004**: The stall-gap measurement exists: 2,000 paired gauntlets, the clear rates, p-value, per-trainer tally and move-use
  counts recorded.
- **SC-005**: The merge rule (FR-014) holds on the B2 quick request; the quick preset's extra run time is measured and stated.
- **SC-006**: Both gates pass: the Node suite and the full pytest suite.

## Assumptions

- The battle player is not changed: every offered move is already modelled (040 to 042). Moves it models as having no effect are not
  offered (Constitution VII: a move counts only if a competent player would use it as the simulated player does).
- The role thresholds (offence at least the highest of HP, Defence and Special Defence; 80; the Huge Power / Pure Power doubling) are search tuning chosen from the allowed species' base stats; FR-012's
  measurement and the B2 run are their check. They may be tuned in the retune.
- Evasion boosts (Double Team, Minimize) are in the player's setup table but score 0 in today's setup scoring, so they are never
  offered (unchanged by this feature).
- The standing teams' players do not change: no battle on a fixed team changes, because only the optimizer's offers change.
- PP is assumed never to run out in the League (owner, 037), so a stall set is not limited by PP in the model or the offer.
- Per the size rule this feature is near the limit (four stories, an estimated 25 to 30 tasks, one layer: the optimizer); if the plan
  exceeds 30 tasks, split the stall-gap measurement (User Story 3) into its own feature.
