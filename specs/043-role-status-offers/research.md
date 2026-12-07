# Research: The optimizer offers status moves by each species' role (043)

Computed 2026-12-07 on `043-role-status-offers` (from `main` 9ab976b). Scripts used: `evidence/offer043.py` (the offered moves and their
learners), `evidence/power043.py` (the role check's test, clarify Q3).

## R1. The offered moves and their groups

**Decision**: a status move is offered only when its decomp effect is one the battle player (expectimax2-v4, default knobs) models with
an effect, in one of seven groups. The group of a move comes from its effect, read from the player's own tables (`SELF_BOOSTS`,
`FOE_DROPS` in `sim/policy/expectimax2.mjs`, parsed by name as `expectimax_self_boosts()` already does, so the two cannot drift):

| Group | Effects | Moves with a final-stage legal learner (count) |
|---|---|---|
| setup | `SELF_BOOSTS` keys, `MAX_ATK_LOSE_HALF_MAX_HP` | Swords Dance 23, Agility 11, Rock Polish 8, Nasty Plot 7, Amnesia 7, Defense Curl 7, Harden 6, Growth 6, Calm Mind 4, Barrier 4, Iron Defense 3, Meditate 2, Dragon Dance 2, Charge 2, Withdraw 1, Howl 1, Defend Order 1, Cosmic Power 1, Belly Drum 1, Acid Armor 1 (Double Team 87, Minimize 3: evasion, score 0, never chosen) |
| inflict | `STATUS_SLEEP`, `STATUS_PARALYZE`, `STATUS_POISON`, `STATUS_BADLY_POISON`, `STATUS_BURN`, `STATUS_SLEEP_NEXT_TURN` | Toxic 87, Yawn 7, Hypnosis 6, Thunder Wave 5, Sing 5, Stun Spore 3, Grass Whistle 3, Poison Powder 2, Sleep Powder 1 |
| heal | `RESTORE_HALF_HP`, `HEAL_HALF_MORE_IN_SUN`, `HEAL_HALF_REMOVE_FLYING_TYPE`, `REST` | Rest 87, Roost 14, Synthesis 9, Recover 3, Moonlight 3, Morning Sun 2, Softboiled 1, Heal Order 1 |
| protect | `PROTECT` | Protect 87, Detect 5 |
| rocks | `STEALTH_ROCK` | Stealth Rock 19 |
| tspikes | `TOXIC_SPIKES` | Toxic Spikes 3 |
| drop2 | `FOE_DROPS` keys ending `_2` | Screech 15, Charm 9, Scary Face 6, Metal Sound 3, Feather Dance 1, Fake Tears 1 |

Not offered: the one-stage drops (`ACC_DOWN`, `ATK_DEF_DOWN`, `ATK_DOWN`, `DEF_DOWN`, `EVA_DOWN`, `SPEED_DOWN`; owner rule); weather,
screens, Leech Seed, Ingrain, Aqua Ring, Wish, Dream Eater (044); Roar and Whirlwind (042 condition; unmodelled); every effect the
player treats as no effect.

**Positive control**: TM04, TM08, TM61 and TM73 have 0 pre-Champion copies in the ledger (Battle Frontier exchange,
`res/field/scripts/scripts_battle_frontier.s:174`), so Calm Mind, Bulk Up, Will-O-Wisp and Thunder Wave count only level-up learners;
the lookup does find Raichu's Thunder Wave (through Pichu, Lv 10) and Gardevoir's Calm Mind (through Kirlia, Lv 25), so the zero
counts are not a broken lookup. Copies of the TMs that matter: TM06 Toxic 1, TM76 Stealth Rock 1, TM51 Roost 1, TM17 Protect, TM44
Rest and TM75 Swords Dance unlimited.

**Alternatives**: offering every status move the species learns (rejected: Constitution VII, a move the player treats as having no
effect is never used as a competent player would); a hand-written move list (rejected: it drifts from the player's tables).

## R2. The role rule

**Decision**: `role(species)` from `MS.by_constant()[species].base_stats` and `.abilities`: offence = max(Atk', SpA) with Atk' = 2 x Atk
when any of the species' abilities is `ABILITY_HUGE_POWER` or `ABILITY_PURE_POWER` (Marill line, Meditite line); Attacker if offence
>= max(HP, Def, SpD); else Bulky attacker if offence >= 80; else Support. Every variant of a species (own, NPC trade) shares it. On the
88 final-stage legal species: 51 / 23 / 14. Constants `ROLE_BULKY_MIN = 80`, the doubling abilities, named as search tuning.

## R3. Scoring the status moves (FR-005)

**Decision**: each move gets a value in the battle player's leaf units (one full HP bar = 1.0; `expectimax2.mjs` LEAF EVALUATION),
summed over the League's mons with the existing opponent weights (Elite Four 1, Cynthia 2; `league_opponents()`). Ability rules use
each League mon's own ability as `trainers.json` records it (`ability`), not the species' possible abilities:

- **inflict**: sum of weight x accuracy (0 = never misses -> 1) x (the leaf's status penalty + the residual damage over a stay of
  STATUS_STAY = 4 turns) over the opponents it can land on. Penalties: slp 0.25, par 0.15, brn 0.15 or 0.30 if the opponent's base
  Atk > SpA, psn 0.08, tox 0.12; Yawn = slp x 0.5 for its delay. Residuals: psn and brn 4 x 1/8, tox (1+2+3+4)/16, none for slp and
  par. Type and ability rules: `_can_inflict` (Poison / Steel vs poison, Fire vs burn, Electric moves vs Ground, the mon's own
  ability). **Amended in implementation (2026-12-07)**: with the leaf penalty alone Sing (55% x 0.25) outscored Toxic (90% x 0.12)
  for Blissey, because the leaf sees two turns and not the poison that builds over a foe's stay; the residual term is search tuning,
  stated in the README.
- **rocks**: sum of weight x min(1/2, effectiveness of Rock against the opponent / 8) (the damage each League mon takes on its one
  entry; Magic Guard: none in the League, asserted by a test).
- **tspikes**: per trainer, the sum of weight x (0.08 + 0.5, poison's penalty and residual) over its mons that are grounded (not Flying, not Levitate), not Poison or Steel
  and not Immunity, halved for a trainer whose party has a grounded Poison type (it clears the layers on entry: Aaron's Drapion and Cynthia's Roserade,
  read from trainers.json and asserted by a test). Search tuning; recorded.
- **drop2**: sum of weight x 2 x the leaf's stage weight (Atk / SpA 0.10, Spe 0.05, Def / SpD 0.04) for a drop that matters:
  Screech / Def and Metal Sound / Fake Tears / SpD only when the member's best attack has that category; Charm / Feather Dance / Atk
  only against opponents with base Atk > SpA; Scary Face / Spe against opponents faster than the member at the reference level.
- **heal**: a fixed order, not scored: a plain half heal (`RESTORE_HALF_HP`, `HEAL_HALF_REMOVE_FLYING_TYPE`), then a weather heal
  (`HEAL_HALF_MORE_IN_SUN`: half in clear weather, 2/3 in Flint's sun, 1/4 in Bertha's sand), then Rest (sleeps two turns).
- **protect**: Protect (10 PP) before Detect (5 PP); the same effect.
- **setup**: today's `boost_score` (evasion scores 0 and is never chosen).

Within a group the best-valued move is "the best X"; ties by move key. The values only order moves inside a group and choose the
Attacker's utility move (inflict, rocks or tspikes); they never decide adoption, which is the role check's.

**Alternatives**: a battle-run screen of every status move (rejected: the screen's greedy-v1 never uses status moves); scoring by the
expectimax player per move (rejected: cost; the role check already plays the sets).

## R4. Building the role sets (templates)

**Decision**: each role has an ordered list of set shapes; a shape whose group the member cannot fill is skipped (never padded with a
weaker group); the attacks are the best-coverage subset of the member's pool of the needed size (as today's setup set's best three,
with `_repaired` for dead moves), so a shape fixes only the status moves. Duplicate sets and sets equal in status moves to an earlier
one are dropped (clarify Q2: sets of one member differ in at least one status move).

| Role | Shapes, in order | Bound tested (clarify Q2) |
|---|---|---|
| Attacker | today's setup set; best utility + 3 attacks; second utility + 3 attacks | 2 (the setup set counts) |
| Bulky attacker | heal + best utility + 2; heal + setup + 2; best utility + protect + 2; heal + protect + 2; second utility + heal + 2; best utility + 3 | 3 |
| Support | heal + inflict + protect + best hazard; heal + inflict + protect + 1; heal + inflict + best hazard + 1; heal + inflict + drop2 + 1; heal + inflict + 2; heal + protect + 2 | 3 |

"Utility" = the inflict, rocks and tspikes moves together, ranked by R3's value; "best hazard" = Stealth Rock or Toxic Spikes, the
higher-valued; Support's "inflict" is the best inflict move. Blissey's first Support shape is Softboiled, Toxic, Protect, Stealth
Rock: the owner's example (SC-001; Blissey learns no other plain half heal, and Toxic's value beats Sing, its only other inflict move,
on the League; tested).

The list keeps up to six shapes per member (the bound plus fallbacks for sets the copies make unbuildable, R5).

## R5. Copies and the team

**Decision**: the role sets are built at pass B (the same reference level and `unavailable` set as the member's attack sets, so the
026 allocation's decisions hold). At the role check a set the current team cannot build (`wteam` returns None: e.g. TM76 already on
another member) is recorded as "not buildable ... skipped" (today's wording) and does not count toward the bound; the next shape is
tried. Members are checked in slot order, so the first member to adopt a set with a single-copy TM keeps it. The validator re-checks
the final team (Constitution III).

## R6. The role check (FR-007, clarify Q3)

**Decision**: today's setup check loop in `run.py` becomes the role check:

- per member in slot order, its role sets in shape order, at most the role's bound tested;
- today's setup set: one fixed batch of `preset.ability_screen` runs (unchanged);
- every other role set: sequential batches of `preset.ability_screen` runs, at most 4; batch b uses seeds
  `derive_seed(f"{seed}|setup", i, 0)` for i in [b·N, (b+1)·N), so batch 0 is today's seeds; the current team's outcomes are extended
  batch by batch on the same seeds and cached while the current team is unchanged; after each batch McNemar exact on all pairs so far:
  adopt if p < 0.05 and the role set is ahead; stop if p >= 0.5 or it is not ahead; else the next batch;
- a member stops at its first adopted set; the next member is checked against the updated team;
- each entry records slot, role, shape, moves, item, levels, batches, n_paired, clear rates, discordant counts, the p-value at each
  look, verdict, adopted; the entries go in `level_search.setup_check` as today (the key is kept so the web ETA code and stored results
  stay readable), each with `kind` ("setup" or "role").

The simulation (`evidence/power043.py`): false adoption about 3%, a 3-point gain adopted 25% to 36% of the time, 125 to 185 runs per
set on average in the quick preset.

## R7. The held item of a role set

**Decision**: a role set keeps the member's current item when the item still acts on the set (any item that is not one of: a type
booster, Expert Belt, Muscle Band / Wise Glasses, Choice Band / Specs, Metronome, Wide Lens, Zoom Lens, Razor Claw, King's Rock whose
condition no move of the set meets); otherwise the set's first held-item candidate (`held_item_candidates`: the HP berry first). Items
tied to status moves (Leftovers outside the team gate, Light Clay, rocks, Big Root) are 044's.

## R8. The switch-off (FR-010)

**Decision**: `OptimizeRequest.status_offers: bool = True`; CLI `--no-status-offers`; in the job fingerprint and the provenance's
request only when False (so other options' fingerprints are unchanged). Off: no role is computed, no role set is built, the setup check
runs as today, and `MemberCandidates.summary()` and the result carry no new key, so the result equals `main`'s once the volatile fields
(code versions, timings) are removed (042's `strip_volatile`).

## R9. The report (FR-011)

**Decision**: result.json: per member `role` and `role_inputs` (offence, the compared stat, the doubling ability if any) in the prune
summary and in the member rows; the role check's entries as R6. CSV: the member's role in its row (a `Role` column after the species),
and the role check's entries in the level-search section as the setup check's are today (checked in the task that touches the CSV).
team.txt (the Showdown export) is unchanged. The delayed-evolution note for a pre-evolution move already renders from the move source
(042); a test covers a role set with one (e.g. Roserade's Toxic Spikes through Roselia).

## R10. Measurements (User Stories 3 and 4)

**Decision**:
- **Stall gap** (US3, FR-012): 042's check team (`runs/042-evidence/teams/check.json`) with Blissey's set replaced by its Support set
  (Softboiled, Toxic, Protect, Stealth Rock; validated), against the team as it is (Blissey: Ice Beam, Fire Blast, Thunderbolt,
  Stealth Rock), 2,000 paired gauntlets under Shift on fresh seeds (`043-stall`), expectimax2-v4, 041/042's `paired_policies.py`
  pattern with the team as the varied arm; clear rates, p, per-trainer tally, the counts of Softboiled, Toxic, Protect and Stealth
  Rock uses. About 5 minutes.
- **Time**: the B2 quick run (both codes) and a quick run on the check team's six species (branch, and `main` for reference), each
  role-check entry's runs and wall time recorded.
- **Acceptance** (US4, FR-014): B2 quick on both codes; the branch with `--no-status-offers` against `main` (identical without the
  volatile fields, SC-003).
- **Positive controls**: the Blissey set built (SC-001); a role set adopted in a constructed unit case of the sequential test; a
  "not buildable" skip with two Stealth Rock users.
