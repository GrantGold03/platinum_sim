# Research: 045, the drain, heal and sleep-set offers

Facts from `evidence/offer045.py` (2026-12-09) and the code on `main` (044a, d1a7f5d). Decisions R1 to R10.

## R1. Which moves, by decomp effect

- **Decision**: heal moves by effect: `STATUS_LEECH_SEED` (Leech Seed), `GROUND_TRAP_USER_CONTINUOUS_HEAL` (Ingrain),
  `RESTORE_HP_EVERY_TURN` (Aqua Ring), `HEAL_IN_3_TURNS` (Wish). Dream Eater by `RECOVER_DAMAGE_SLEEP`. Sleep moves are the 043
  "inflict" moves whose status is `slp` or `yawn` (Sing, Hypnosis, Grass Whistle, Sleep Powder, Yawn among the allowed species;
  Spore, Lovely Kiss and Dark Void have no allowed learner). A new `heal_kind(move)` returns `heal` or None; 043's `status_group`
  is not changed (these moves stay out of 043's shapes, so phase 1 is byte-identical).
- **Rationale**: the decomp effect names are what 041 modelled; keeping `status_group` unchanged keeps 043's sets and order.
- **Alternatives**: adding them to 043's `heal` group (rejected: they would compete with Recover in phase 1 and change `main`'s
  results with the offers on, breaking FR-012's identity path).

## R2. Dream Eater stays out of the attack pool

- **Decision**: `EXCLUDED_ATTACK_EFFECTS` and the TURN cost tier are unchanged; Dream Eater enters only a sleep set, built in the
  heal phase. A member's sleep set needs both Dream Eater and one of its legal sleep moves at its level (clarify Q4: own sleep move
  only).
- **Rationale**: FR-001; today's pools, screens and fixtures are untouched.

## R3. The set rule, on the member's current set

- **Decision**: one rule for every member (clarify Q1, Q2). Take the member's set in the current team (after phases 1 and 2). Its
  status moves are kept; the new move(s) are added (a heal move; or, for a sleep set, the best sleep move unless the set already holds
  a sleep move, plus Dream Eater); the remaining slots hold the member's best attacks by the coverage rule (`_best_attacks` over its
  pool; under the adopted weather's `weather_attacks[w][n]` when the team adopted a weather in phase 2). Dream Eater counts as an
  attack. The set MUST keep at least two attacks; else the member is skipped and recorded. For a member whose current set holds no
  status move this is exactly 043's role-set rule (the move plus the best three, or two plus Dream Eater, attacks), within every
  role bound; for a member that holds status moves (adopted in phase 1, a phase-2 setter, or a setup set chosen by the screen), the
  added move is exempt from the bound (owner).
- **Rationale**: the spec's "in place of its weakest attack" is met and bettered: re-choosing the remaining attacks by coverage is
  never worse in coverage than dropping one attack, and it is the rule every other role set uses. The spec's FR-002 and FR-006 are
  worded to this rule (see the spec amendment in plan.md).
- **Alternatives**: drop the single least-coverage attack (kept as the loss measure in R4, not as the builder).

## R4. The scoring rule (search tuning, FR-005)

Values are in full-HP-bar units averaged over the League's mons (Elite Four weight 1, Cynthia 2), over `STATUS_STAY` = 4 turns of
the foe's stay (043's horizon), with Big Root's factor `br` = 1.3 (its param 30) where the game applies it:

| Set | Value per League mon o |
|---|---|
| Aqua Ring, Ingrain | 4 x 1/16 x br |
| Wish | 1/2 (one wish per foe faced; Big Root does not raise it) |
| Leech Seed | 0.9 x (4 x 1/8 + 4 x 1/8 x br) when o is not Grass, else 0 |
| Sleep set | p(o) x (0.25 + 0.5 + 0.5 x 0.5 x br), p(o) = the sleep move's accuracy when it can land on o (043's `_can_inflict`), else 0; halved for Yawn as 043 does |

The sleep set's terms are the sleep (043's leaf penalty 0.25), Dream Eater's damage for an assumed half bar, and its heal of half that
damage. **Score** = value minus `loss`, where loss = 1 -
coverage(new attacks) / coverage(current attacks) (044a's screen rule). A set with value 0 is not offered. A member's best set is its
highest score (ties by kind `heal` < `sleep`, then move key). Members are ordered by that score, ties to the lower slot (clarify Q3).

- **Rationale**: it only orders sets and decides who gets Big Root first; the battles decide adoption (Principle IV). Named as
  search tuning in the README and the report (Complexity Tracking).
- **Alternatives**: the player's own leaf value (rejected: the player cannot rank sets; same reason as 043 R3 and 044a R4).

## R5. Big Root, TM85 and the items

- **Decision**: a Leech Seed, Ingrain, Aqua Ring or sleep set gets Big Root when no other member of the current team holds it. Else,
  and for Wish, `role_set_item` (043) with Big Root removed from the candidates when it is taken (`held_item_candidates`' first
  candidate that is not Big Root). TM85's copy is checked by the team build (`wteam`): a refused team is skipped and recorded.
- **Rationale**: clarify Q3; FR-003, FR-004. The scoring of a fallback set still uses `br` = 1 (recomputed), so its record shows the
  value it is tested with.

## R6. The heal phase of the role check

- **Decision**: `_heal_phase(play, ...)` after `_field_phase` (or after phase 1 when the field offers are off), with 044a's `play`
  closure (same seeds `<seed>|setup`, the current team's outcome cache, the sequential test). Order: R4's member order; each member
  at most one test; skipped members recorded with the reason. Adoption replaces the current team, so later members see the adopted
  set's items (Big Root taken) and moves.
- **Rationale**: FR-006; the contract.
- Runs when `status_offers` and `heal_offers` are on; independent of `field_offers` (spec edge case).

## R7. The switch

- **Decision**: `OptimizeRequest.heal_offers: bool = True`, `--no-heal-offers`, passed like `field_offers` (api, cli, allocation's
  rebuild, `_build_cands`, the fingerprint and provenance only when False). Off: `member_candidates` sets no heal field and the phase
  does not run, so results equal `main` (044a).
- **Positive control**: a summaries fixture captured on `main` before any code change (as 044a's `field_offers_off_summaries.json`)
  equals the branch's with `heal_offers=False`.

## R8. Records

- **Decision**: entries `kind` = `heal` or `sleep`, with `slot`, `moves`, `moves_before`, `item`, `big_root` (bool), `value`, `loss`,
  `score`, the levels and 043's test fields; skips with `result`. No wall time in an entry (044a's trap): the time goes to state.json
  `setup_check_entries_s`. An adopted set is reported like any set; the CSV and spreadsheet need no new column.

## R9. Acceptance and measurement

- **Decision**: copy 044a's `scripts/acceptance.py` to this spec with the flag `--no-heal-offers` and the sides `main`, `branch`,
  `branch-off` for B2 and the check team (Roserade, Blissey, Gliscor, Milotic, Gardevoir, Lucario). `main` sides are run on `main`
  before any code change (six quick runs, about 11 to 14 minutes each, alone). `--compare` checks SC-003 on both teams and FR-012 on
  B2 and prints the heal entries and their time (FR-013).

## R10. Positive controls (Principle V)

- The learner counts are reproduced by the script that found them (`evidence/offer045.py`; Milotic must list Aqua Ring, Blissey must
  pair Sing with Dream Eater).
- A constructed adoption and refusal through a fake `play` (the phase's order, the Big Root fallback, the two-attack rule).
- The scoring's zero case: Leech Seed's value is 0 on a Grass-only League (a constructed list), and a member with no learnable move
  gets no heal fields.
