# Feature Specification: The optimizer offers the drain and over-time heal moves, and Dream Eater beside a sleep move (045)

**Feature Branch**: `045-drain-heal-offers`

**Created**: 2026-12-09

**Status**: Draft

**Input**: User description: "044b (numbered 045, owner 2026-12-09): the optimizer offers the drain and over-time heal moves with
Big Root (Leech Seed, Ingrain, Aqua Ring, Wish) and Dream Eater beside a sleep move, in the 043 role framework after 044a's field
phase. The battle player (expectimax2-v4) already models all five moves and Big Root on them (feature 041), so sim/ is unchanged.
Keep an off switch that reproduces main (044a), and a merge rule on the B2 quick request like 044a's FR-013. The runner-up question
waits for the retune (owner)."

## Overview

Feature 043 offered **role sets** (status moves the battle player models, the rest of the set the member's best attacks) and played
each one against the current team after the level bisection (the **role check**: paired runs, McNemar exact, sequential batches),
adopting a set only when it clears significantly more often. 044a added a second phase to the role check for the field effects
(weather moves with the rocks, screens with Light Clay). The owner split 044 in two on 2026-12-08; this feature (044b, numbered 045)
offers the second group: the moves that heal over several turns or drain the foe, and Dream Eater.

| Move | What it does (041 models each, checked against the decomp) | Big Root | Learners among the 88 final-stage allowed species | Source |
|---|---|---|---|---|
| Leech Seed | seeds the foe (fails on Grass, accuracy 90); each turn's end moves 1/8 of its max HP to the seeder's side | raises the heal | 3: Torterra, Roserade, Cherrim (all Attackers) | level-up |
| Ingrain | heals its user 1/16 each turn's end; the user can no longer switch out | raises the heal | 4: Roserade, Carnivine, Abomasnow (Attackers), Tangrowth (Bulky) | level-up |
| Aqua Ring | heals its user 1/16 each turn's end | raises the heal | 6: Seaking, Azumarill (Attackers), Vaporeon, Mantine, Milotic (Bulky), Lumineon (Support) | level-up |
| Wish | at the end of the next turn, heals the Pokemon then in the user's position by half the user's max HP | **not raised** (the game does not raise Wish, 041) | 2: Gardevoir, Togekiss (Attackers) | level-up / relearner |
| Dream Eater | a 100-power special attack that hits only a sleeping target and heals half the damage dealt | raises the heal | 30 by TM85 (**one copy**); 12 of them also learn a sleep move | TM85 |

Counted 2026-12-09 from the game data and the availability ledger (`specs/045-drain-heal-offers/evidence/offer045.py`). Big Root has
**one copy** before the Champion (Route 214), so at most one member of a team can hold it. The sleep moves the allowed species learn
are Sing (5 learners, accuracy 55), Hypnosis (6, 60), Yawn (7, sleep next turn), Grass Whistle (3, 55) and Sleep Powder (1, 75); 043
already offers them as status moves (its "inflict" group). The twelve that learn both Dream Eater and a sleep move are Altaria,
Blissey, Bronzong, Chimecho, Clefable, Gallade, Gardevoir, Noctowl, Spiritomb, Togekiss, Uxie and Yanmega. No League Pokemon has
Insomnia, Vital Spirit, Liquid Ooze or Magic Guard; one League Pokemon is Grass type (Leech Seed fails on it).

The owner named "Wish with Big Root": in the game Big Root does not raise Wish's heal (041's FR-004, from the decomp), so a Wish set is
held with the item 043's rule gives it, not with Big Root.

Today none of the five is offered. The four status moves have no 043 status group, and Dream Eater is excluded from the attack pool
(a "turn cost" attack: it fails on an awake target). 037 already lists Big Root as an item candidate for a set holding one of these
moves, so only the offers and the role check change. The battle player is not changed.

## Clarifications

### Session 2026-12-09

- Q: In the heal phase, which members get a heal or sleep set tested, and how many each? → A: each member, one set (its best-scoring
  heal or sleep set) (order: by score, see the Big Root answer), **including members adopted in the 043 phase or the field phase** (option D): for those, the set
  is built on top of the adopted set (the heal or sleep move added to it), not on today's attacks.
- Q: When a heal or sleep move is added on top of an adopted set, does 043's role bound still apply? → A: no (option B): the added
  move is exempt from the role bound, as screens are in 044a, but the set MUST keep at least two attacks; a member whose set cannot is
  skipped and recorded. (Dream Eater counts as an attack.)
- Q: Once Big Root (one copy) is held, are later Big Root sets tested with another item or skipped? → A: option B: the heal phase
  tests members in order of their set's scoring value (not slot order), so Big Root goes to the best-scoring user first; a later set
  whose Big Root is taken falls back to the item 043's role-set item rule gives it, and is still tested.
- Q: Is Dream Eater offered only beside the member's own sleep move, or also beside a teammate's? → A: own sleep move only (option A;
  12 species): the two-turn player cannot plan a teammate's sleep across a switch.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Each member is offered the drain, heal and Dream Eater sets it can use (Priority: P1)

The user asks for a team. Each member that can legally learn Leech Seed, Ingrain, Aqua Ring or Wish at its level is offered a
**heal set**: the move beside the member's best attacks, held with Big Root when the game raises the move's heal. Each member that
can learn Dream Eater and a sleep move is offered a **sleep set**: its best sleep move and Dream Eater beside its best attacks, held
with Big Root. A set respects the member's role bound from 043, except as FR-002 allows for a member that already holds status
moves; the item is settled when the set is played (Big Root while it is free, FR-003).

**Why this priority**: it is the feature's content. Without the offers nothing can be tested or reported.

**Independent Test**: candidate generation only, no battle: for named species at a stated level, the offered sets, their items and
their attacks are checked against hand-derived expectations.

**Acceptance Scenarios**:

1. **Given** Milotic (Bulky, learns Aqua Ring), **When** its candidates are built, **Then** it is offered a heal set holding Aqua Ring
   beside its best attacks, held with Big Root.
2. **Given** Gardevoir (Attacker, learns Wish), **When** its candidates are built, **Then** it is offered a Wish set whose item is
   the one 043's item rule gives (not Big Root).
3. **Given** Blissey (learns Sing and Dream Eater by TM85), **When** its candidates are built, **Then** it is offered a sleep set
   holding its best sleep move and Dream Eater beside its best attacks, held with Big Root.
4. **Given** a member that learns Dream Eater but no sleep move, **When** its candidates are built, **Then** Dream Eater is not
   offered and stays out of its attack pool, as today.
5. **Given** a member that cannot learn any of the five, **When** its candidates are built, **Then** its candidates are unchanged.

---

### User Story 2 - The role check plays the heal and sleep sets (Priority: P1)

After 043's role sets and 044a's field phase, the role check plays each member's heal and sleep sets against the current team on
paired runs, and adopts one only when it clears significantly more often. An adopted set changes the team that the descent and the
confirmation use; the report names its moves and item.

**Why this priority**: an offer that is never played cannot change the advice; the role check is the only judge of whether a set
helps (FR-019 of 001).

**Independent Test**: with a fake pool, the role check's order, bounds, items and records are checked; with real battles, one
member's heal set is played on a quick run and its record checked.

**Acceptance Scenarios**:

1. **Given** a member with a 043 role set, a field set and a heal set, **When** the role check runs, **Then** the 043 phase and the
   field phase run unchanged first, and the heal set after them.
2. **Given** a member adopted in the 043 phase with one status move (for example Recover), **When** the heal phase reaches it,
   **Then** its heal set is built on top of the adopted set (Recover kept, Aqua Ring added, its best two attacks by the coverage
   rule), exempt from the role bound; **given** one adopted with two (Milotic's Recover + Toxic on 043's check team), adding a heal
   move would leave one attack, so it is skipped and recorded (at least two attacks).
3. **Given** a set that needs Big Root while another member already holds it, **When** the role check reaches it, **Then** it is
   tested with the item 043's rule gives it instead, and the record names that item.
4. **Given** a sleep set that needs TM85 while another member already uses it, **When** the role check reaches it, **Then** it is
   skipped as not buildable and recorded (as 043 does for single-copy TMs).
5. **Given** a set adopted, **When** the result is reported, **Then** result.json holds its role-check record, the CSV's member rows
   name its moves and item, and the independent validator passes the team.

---

### User Story 3 - Accepted on both codes (Priority: P2)

The feature is accepted as 043 and 044a were: the B2 quick request on `main` and on the branch, the off switch shown to reproduce
`main`, and 043's check team (Roserade, Blissey, Gliscor, Milotic, Gardevoir, Lucario: learners of Leech Seed, Ingrain, Aqua Ring,
Wish, and Dream Eater with Sing or Hypnosis) run on both codes, with the extra run time measured.

**Why this priority**: the merge rule and the off switch protect today's results; the measurement says what the feature costs.

**Independent Test**: the acceptance script's comparison mode, which exits non-zero when a rule fails.

**Acceptance Scenarios**:

1. **Given** the B2 quick request, **When** it runs on the branch with the new offers off, **Then** the result equals `main`'s once
   the volatile fields are removed; the same on the check team.
2. **Given** the B2 quick request, **When** it runs on the branch with the offers on, **Then** either the result equals `main`'s
   (winner, levels, sets; nothing new adopted), or a heal or sleep set was adopted and the expected average final level is not higher
   than `main`'s.

### Edge Cases

- Ingrain stops its user from switching out: the player already knows this (041); the role check's battles decide whether the trap
  costs more than the heal.
- Leech Seed fails on a Grass target and on one already seeded; the one Grass League Pokemon lowers its scoring value.
- A member adopted in an earlier phase is still tested, with the heal or sleep move added on top of its adopted set (FR-006), unless
  that leaves fewer than two attacks (Milotic's Recover + Toxic on 043's check team: skipped); one whose adopted set already carries a
  sleep move needs only Dream Eater added.
- Dream Eater after a teammate's sleep move: not offered (owner, clarify): Dream Eater is paired only with the member's own sleep
  move; a member whose only sleep comes from a teammate keeps Dream Eater out of its pool, as today.
- A member whose set would keep fewer than two attacks (counting Dream Eater): skipped and recorded (FR-006).
- With `--no-status-offers` (043's switch) every role offer is off, these included: the optimizer before 043. With `--no-field-offers`
  (044a's switch) only the field phase is off; the heal and sleep sets still run.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The optimizer MUST offer heal sets for Leech Seed, Ingrain, Aqua Ring and Wish, and sleep sets pairing Dream Eater with
  the member's own sleep move (Sing, Hypnosis, Grass Whistle, Sleep Powder or Yawn), each legal for the member at its level through
  the legality code. It MUST NOT add Dream Eater to any attack pool outside a sleep set.
- **FR-002**: A heal set MUST hold exactly one of the four moves beside the member's best-coverage attacks (the role-set rule of
  043). A sleep set MUST hold the member's best sleep move (043's ordering; none added when its current set already holds a sleep move),
  Dream Eater and the member's best-coverage attacks.
  Every set keeps the member's current status moves and fills the remaining slots with its best attacks by the coverage rule
  (under the team's weather, if one was adopted). For a member with no status moves both follow the member's role bound from 043 (Attacker 1 status move, Bulky attacker 2, Support 4);
  Dream Eater is an attack and does not count toward the bound. For a member that already holds status moves (FR-006), the added
  move is exempt from the bound and the set keeps at least two attacks.
- **FR-003**: A set holding Leech Seed, Ingrain, Aqua Ring or Dream Eater MUST be tested with Big Root while Big Root is free; once
  another member holds it, the set MUST fall back to the item 043's role-set item rule gives it (owner), and is still tested. A Wish
  set MUST be tested with the item 043's role-set item rule gives it.
- **FR-004**: Big Root's one copy and TM85's one copy MUST hold team-wide. Big Root taken is handled by FR-003's fallback; a set the
  copies left cannot build otherwise (TM85 taken) MUST be skipped and recorded, not counted.
- **FR-005**: The heal and sleep sets MUST be ordered by a stated scoring rule over the League's parties (search tuning, named as such
  in the README and every report), with Cynthia weighted 2 as everywhere: for a heal move, the healing it gives over the League's
  battles (Leech Seed only on targets it can seed); for a sleep set, the sleep move's chance to land times the value of the sleep and of Dream
  Eater's damage and heal. A set that scores nothing is not offered.
- **FR-006**: The role check MUST run a third phase, the **heal phase**, after 043's phase and 044a's field phase, on the team they
  leave, by the same sequential test (batches of the preset's ability-screen count, at most 4; adopt at McNemar exact p < 0.05 with the
  set ahead; stop at p >= 0.5 or when not ahead). Every member is tested with at most one set, its best-scoring heal or sleep set;
  members are taken in order of that set's scoring value (FR-005), ties to the lower slot, so Big Root goes to the best-scoring user
  first (owner). A member adopted in the 043 phase or the field phase is tested too: its set is built on top of the adopted set (the
  heal or sleep move added to it, the adopted status moves kept, the remaining slots re-chosen by the coverage rule). The added move is exempt from the
  role bound (owner), but the set MUST keep at least two attacks (Dream Eater counts as one); a member whose set cannot is skipped and
  recorded.
- **FR-007**: An option MUST turn the heal and sleep offers off; with it, a request MUST give a result identical to `main` (044a) once
  the volatile fields (code versions, timings) are removed. `--no-status-offers` MUST keep reproducing the optimizer before 043, and
  `--no-field-offers` MUST keep turning off only the field phase.
- **FR-008**: The screen (greedy-v1) MUST be unchanged; heal and sleep sets are not screened, as role sets are not.
- **FR-009**: result.json MUST record each tested heal or sleep set (and each skip) with its moves, item, scoring value and
  role-check record, as 043's and 044a's role-check entries are recorded, and with no wall time (044a's determinism trap); an adopted
  one is reported like any set in result.json, the CSV and the spreadsheet, with its item's source.
- **FR-010**: The README MUST describe the heal and sleep offers, the scoring rule, Big Root's single copy, what is not offered and
  why.
- **FR-011**: The battle player (expectimax2 v1, v2, v4), the trainer-AI port and the replay MUST be unchanged (`sim/` not edited).
- **FR-012** (merge rule): on the B2 quick request, either the result equals `main`'s (winner, levels, sets; nothing new adopted), or
  a heal or sleep set was adopted and the expected average final level is not higher than `main`'s. Otherwise the feature does not
  merge until the owner decides.
- **FR-013**: The extra run time of the role check MUST be measured on the B2 quick request and on the check team, and recorded.

### Key Entities

- **Heal move**: Leech Seed, Ingrain, Aqua Ring or Wish; whether Big Root raises it; its scoring value for a member.
- **Heal set**: a role set holding one heal move beside the member's best attacks, with its item; carries its legality sources.
- **Sleep set**: a role set holding the member's best sleep move and Dream Eater beside its best attacks, held with Big Root.
- **Role-check entry**: as in 043 and 044a (slot, set, item, levels, batches, discordant counts, p-values, verdict, adopted), with the
  set's kind (`heal` or `sleep`) and its scoring value.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For the named examples (Milotic's Aqua Ring, Gardevoir's Wish, Blissey's sleep set, a Dream Eater learner with no sleep
  move, a member with none of the moves), the offered sets match the hand-derived expectation (tests on the candidates, no battle).
- **SC-002**: Every heal or sleep set the optimizer can output for the standing teams' species passes the independent validator.
- **SC-003**: With the new offers off, the B2 quick result and the check team's result are identical to `main`'s once the volatile
  fields are removed.
- **SC-004**: The merge rule (FR-012) holds on the B2 quick request.
- **SC-005**: The extra run time is stated for the B2 quick request and the check team.
- **SC-006**: Both gates pass: the Node suite and the full pytest suite.

## Assumptions

- The battle player already models every offered move and Big Root on them (041), so no player change is needed; if the work finds a
  gap in that model, the feature stops for the owner rather than changing `sim/` (FR-011).
- The two-turn player sees a heal only within its look-ahead (041's clarify: the heal turns past it are a retune question), so these
  sets may rarely be adopted. The role check decides, and a low adoption rate is a finding for the v4 retune, not a defect.
- Dream Eater is paired only with the member's own sleep move (owner, clarify): the player cannot plan a teammate's sleep across a
  switch.
- The runner-up comparison is unchanged; whether role sets should be tried on the runner-up waits for the retune (owner, 2026-12-08).
- Per the size rule this feature is one layer (the optimizer) with three stories, reusing 043's role-set and role-check machinery and
  044a's phase structure; it is expected to stay under about 30 tasks.
