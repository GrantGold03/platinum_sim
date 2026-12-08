# Research: 044a, the field-effect offers

Every fact below was read on 2026-12-08 from `main` d135027 (code identical to 043's merge) and the decomp-derived data. The counts come
from `evidence/offer044a.py`.

## R1. The moves, their items and copies

- **Decision**: offer six moves by decomp effect: `WEATHER_RAIN` (Rain Dance), `WEATHER_SUN` (Sunny Day), `WEATHER_HAIL` (Hail),
  `WEATHER_SANDSTORM` (Sandstorm), `SET_REFLECT` (Reflect), `SET_LIGHT_SCREEN` (Light Screen). Items by hold effect:
  `HOLD_EFFECT_EXTEND_RAIN` / `_SUN` / `_HAIL` / `_SANDSTORM` (Damp, Heat, Icy, Smooth Rock) and `HOLD_EFFECT_EXTEND_SCREENS` (Light
  Clay), each param 3 (5 turns become 8).
- **Copies** (ledger, default rules): all five items unlimited. TM07 Hail, TM11 Sunny Day, TM18 Rain Dance: 1 copy each. TM37
  Sandstorm: 0 (Battle Frontier; post-game). TM16 Light Screen and TM33 Reflect: unlimited.
- **Learners** among the 88 final-stage allowed species: Rain Dance 72, Sunny Day 66, Light Screen 26, Hail 23, Reflect 19, Sandstorm 3
  (level-up only). B2: Rain Dance Staraptor, Floatzel, Garchomp, Weavile, Rotom; Sunny Day Infernape, Staraptor, Garchomp, Weavile,
  Rotom; Hail Floatzel, Weavile; Sandstorm Garchomp; both screens Rotom only. 043's check team: Rain Dance six of six (Blissey, Gardevoir,
  Milotic, Roserade, Lucario, Gliscor); Sunny Day five; Hail Blissey, Milotic; Light Screen Blissey,
  Gardevoir; Reflect Gardevoir.
- **Positive control**: the same script finds Morning Sun, Synthesis and Moonlight learners (the weather heals, 043's heal group), so
  a zero count elsewhere is not an empty instrument.
- **Rationale**: the decomp effect and hold-effect names are what the player keys on (`sim/policy/expectimax2.mjs` `WEATHER_MOVES`,
  `WEATHER_ROCK`, `SET_REFLECT`, `SET_LIGHT_SCREEN`), so the offer and the player cannot disagree about which moves count.

## R2. What the player models, and so what the valuation must model

The player (040, `specs/040-weather-in-player/research.md` W1 to W17) and the shared damage code apply, under a predicted weather:
W8 Fire and Water x1.5 / x0.5; W9 Solar Beam no charge turn in sun, damage halved in rain, sand and hail; W11 Rock types' Special
Defense x1.5 in sand; W12 Thunder always hits in rain and has 50 accuracy in sun, Blizzard always hits in hail; W15 sand and hail chip
1/16 a turn to the non-immune; W16 Swift Swim and Chlorophyll double Speed; screens halve the category's damage for 5 turns (8 with
Light Clay).

- **Decision**: `move_value(..., weather=None)` gains an optional weather. With a weather it multiplies, after today's product:
  Fire / Water x1.5 or x0.5 (rain, sun); Solar Beam x0.5 in rain, sand, hail, and its charge-turn weight 0.5 lifted to 1 in sun;
  Thunder's hit chance 1.0 in rain and 0.5 in sun; Blizzard's 1.0 in hail; a special move against a Rock-type League mon x2/3 in sand.
- **Rationale**: the same effects, on the same moves, as the player computes; nothing the player does not model is valued.
- **Switch-off**: with `weather=None` the code path and multiplication order are today's, so every value is bit-identical (tested).
- **Not valued** (recorded as limitations): Swift Swim and Chlorophyll speed (the coverage values carry no speed term today); Weather
  Ball (not offered, 024).

## R3. Sets under a weather

- **Decision**: in `member_candidates` (pass B, offers on), for each weather a member's team could set, the member's attacks are
  re-valued under it and run through today's pipeline (`pool_by_marginal`, `rank_sets`, `choose_sets` with k = 1, dead moves repaired):
  the best **four**-attack set under the weather (used when the member is a teammate of a setter) and, if it learns the weather move,
  the best **three**-attack set under it plus the move (its weather set). This is 025's item-conditioned pattern with a weather in place
  of an item.
- **Cost**: four weathers x one extra pool per member; 025's item-conditioned sets cost about the same per member (measured in the task).
- **Alternatives**: re-ranking only the setter (rejected by the owner, clarify Q1); a weather "utility slot" on today's attacks
  (rejected by the owner, 2026-12-08).

## R4. The scoring rule (search tuning)

All terms are unitless fractions, so they can be summed; they only order weathers, setters and screen options. Adoption is decided by
battles.

- **Member gain** under weather w: `g_w(m) = cov_w(best set under w) / cov(m's current set) - 1`, both coverage over the League (026).
- **Setter gain**: `s_w(m) = cov_w(m's weather set's three attacks) / cov(m's current set) - 1` (negative: a slot spent).
- **League term** (rain, sun): the relative change in the League's damage from its Fire and Water moves, weighted as everywhere
  (Cynthia 2): `-(sum_o w_o * mean_moves mult_w / sum_o w_o - 1)`; Flint's Fire moves under rain make it positive.
- **Chip term** (sand, hail): 8 turns x 1/16 = 0.5 HP for each non-immune League mon, weighted and averaged, minus the same for the
  team's non-immune members.
- **Team value**: `V_w(setter) = s_w(setter) + sum over the other members of g_w + league_w + chip_w`. The weathers are tried in
  order of their best `V_w`; the two best setters of a weather are its two highest `V_w(m)` (ties to the lower slot). A weather with
  `V_w <= 0` for every setter is not offered (spec story 1 scenario 2).
- **Screens**: `R = sum_o w_o * phys_o * 0.5 / sum_o w_o`, `LS` the same with the special share (phys_o: the share of mon o's damaging
  moves that are physical). The loss of a set with k screens: `1 - cov(best 4-k attacks) / cov(best 4)`. Options {Reflect, Light Screen,
  both}, each learnable one scored as value minus loss; the best option is the member's screen set, the best member the screen setter.
  Today's numbers: the League 50 physical / 40 special, Cynthia 5 / 18, so Light Screen leads unless the member's attacks lose much.
- **Ability weather**: a member whose ability sets weather w on entry is never a setter of w (it has it already). A team with such a
  member is still offered the other weathers; the role check plays the conflict.
- **Not scored** (a limitation, in the README): the League's own weather abilities (Bertha's Hippowdon, Sand Stream) replace the team's
  weather when they enter; the role check's battles play it.
- **Alternatives**: a value in the player's leaf units (043's R3): rejected for weather, because the owner's re-ranking makes coverage
  the natural unit; a reference version would need the player to value multi-turn plans, which it does not (043's stall gap).

## R5. The field phase of the role check

- **Decision**: `_role_check` runs today's loop unchanged (phase 1), then, when field offers are on, `_field_check` (phase 2) on the team
  phase 1 leaves, with the current team's outcome cache carried over:
  1. Weathers in order of their best `V_w`. For each: setter 1's weather team against the current team; then setter 2's, against the
     current team (if setter 1 was adopted, on top of it: a two-setter team, both setters holding the rock and the move). Once any weather
     is adopted the remaining weathers are recorded as skipped.
  2. Screens: the screen setter's screen set against the current team.
  Members adopted in phase 1 are not setters; a member adopted as a weather setter is not the screen setter; an unbuildable set is
  skipped (recorded) and the next-placed member takes its place.
- **Seeds and test**: the same master `<seed>|setup` and batch scheme as 043 (batch b on run indices [b*N, (b+1)*N)), the same sequential
  rule (`sequential_verdict`), so every field comparison is paired with the current team's existing outcomes.
- **Rationale**: phase 1 is byte-identical to 043, so the field phase adds entries after it and changes nothing before it (FR-006,
  FR-008).

## R6. Building a weather team

- **Decision**: setter: its weather set (move plus the three re-ranked attacks), held with the rock. Every other member: if it holds
  status moves (a phase-1 adoption, or a set it carries), they stay and its attack slots are refilled with its best attacks under the
  weather; otherwise its set becomes its best four-attack set under the weather. Items: 043's `role_set_item` rule (kept while it acts on
  the new attacks, else the first candidate). The team is realized; if a teammate's re-ranked set is refused (a single-copy TM taken
  earlier), that teammate keeps its current set and the record says so; if the setter's set is refused, the setter is skipped.
- **Record**: per teammate, the moves and item before and after (`team_changes`).

## R7. The switch

- **Decision**: `OptimizeRequest.field_offers: bool = True`, `--no-field-offers`; in the fingerprint and the result's request only when
  False (the 006/018/022/023/043 rule). With `status_offers` False the field phase is off too (`--no-status-offers` = the optimizer
  before 043). `member_candidates(field_offers=False)` adds nothing to the candidates, so 043's switch-off fixture still holds.

## R8. The report

- Role-check entries (result.json, under `setup_check`, as 043's) gain `kind` `weather` or `screen`, plus `field_move` (or the screen moves), `item`, `value` (R4), `setters` for a
  two-setter test, `team_changes`, and skipped entries with their reason. The CSV and spreadsheet need no new column (the adopted moves
  and item are in the member rows). The heuristics sentence names R4's rule as search tuning. README: a 044a section.

## R9. Acceptance

- B2 quick (`014-b2`) and 043's check team (`043-check`), each run alone: `main` (unchanged code, rerun today, because 043's stored
  evidence was its branch), `branch` (offers on), `branch-off` (`--no-field-offers`). SC-003 compares `branch-off` with `main`
  without the volatile fields; FR-013 compares `branch` with `main`. Copied from 043's `scripts/acceptance.py`.
- Expected cost: B2 has a rain team (setter Floatzel or another), a sun team, possibly hail, and Rotom's screens: about 4 to 6 field
  tests, 1 to 4 batches each.

## R10. Positive controls (Principle V)

- The weather valuation: Floatzel's Waterfall worth 1.5x under rain; Thunder's hit chance 1.0 under rain for a Thunder learner; with
  `weather=None` every value bit-identical to today's for the standing teams' species.
- A TM-only Sandstorm learner offered nothing; a constructed learner of it by level-up offered Sandstorm.
- A constructed adoption through a fake pool (the field phase adopts, then skips the other weathers), and a constructed refusal (a
  teammate's re-ranked set needing a used TM keeps its set).
