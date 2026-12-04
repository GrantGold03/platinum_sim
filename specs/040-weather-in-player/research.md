# Research: Weather in the battle player (040)

All read 2026-12-04. The decomp references are relative to `pokeplatinum/`:
- **SCR** = `res/battle/scripts`
- **BL** = `src/battle/battle_lib.c`
- **BS** = `src/battle/battle_script.c`
- **BCP** = `src/battle/battle_controller_player.c`

The engine references are relative to `pokemon-showdown/`. The gen4 mod inherits from gen5 and up to the base. Gen6 and gen7 contain
nothing weather-related, and gen8 changes only Snow Warning and Blizzard.

## R1. The game's weather rules, and the engine against them

| # | Rule | Game (decomp) | Engine (gen4) | Outcome |
|---|---|---|---|---|
| W1 | Rain Dance, Sunny Day and Sandstorm set 5 turns. They fail if the same weather is up (temporary or permanent). Otherwise they clear all weather and set it. | `SCR/effects/effect_script_0136.s:5-20`, `0137.s`, `0115.s` | `sim/field.ts:45-87`, `data/conditions.ts` | equal |
| W2 | Hail checks only *temporary* hail, so Hail succeeds against Snow Warning's permanent hail and makes it 5-turn hail. | `effect_script_0164.s:5` | fails (same weather up) | **differs**. It needs Hail against Snow Warning: no League trainer has either; only a user's Abomasnow team that also knows Hail. Not League-relevant: ledger, accepted. |
| W3 | Rocks: + the item's param (3) = 8 turns. | `effect_script_0136.s:12-14`; `res/items/data/*_rock.json` | `data/conditions.ts:476-482` and the others | equal |
| W4 | Countdown at the field step of the end of turn. The setting turn counts. At 0 the weather ends, with no sand or hail damage and no weather-ability effects that turn. Permanent weather never counts down. | `BCP:1113-1211`; `subscript_sandstorm_end.s` | `data/mods/gen4/conditions.ts:148-163` (order 8; the duration drops first, and the end means no damage) | equal |
| W5 | End-of-turn order: screens and Wish first, then weather (with its residuals), then per-Pokemon effects (Leftovers, Leech Seed, poison, burn). | `BCP:897-914, 1252-1285` | field orders 1-7 and weather 8, then per-Pokemon effects at 10 | equal |
| W6 | Drizzle, Drought, Sand Stream and Snow Warning on entry: clear all weather and set it permanent. They skip only when their own permanent bit is already set. | `BL:3739-3780` | `data/conditions.ts:497` (gen ≤ 5 duration 0); `sim/field.ts:46-48` | equal |
| W7 | Cloud Nine and Air Lock (any active): suppress every weather effect (damage, stats, speed, accuracy, residuals, heals, the Solar Beam skip, Leaf Guard). The weather still counts down. | `include/battle/common.h:63-67`; `BS:5573` | `suppressWeather`, `effectiveWeather()` (`sim/field.ts:101-116`) | equal |
| W8 | Fire and Water ×1.5 / ×0.5 on damage. | `BL:7046-7069` | `data/conditions.ts:483-494` | equal (the shared damage code ports the game: `sim/damage.mjs:509`) |
| W9 | Solar Beam: damage halved in rain, sand or hail (fog too); no charge in sun. | `BL:7058`; `effect_script_0151.s:5-6` | halves the *base power* | **differs in rounding**. Possible in the League only when the user's team sets rain, sand or hail against Flint's Solar Beam users. A rounding step of at most a few HP; ledger, accepted (impact measured in T-engine). |
| W10 | Weather Ball: power ×2, type by weather. | `BS:6843-6867` | `data/moves.ts:20701` | equal |
| W11 | Rock types ×1.5 Special Defense in sand: **yes in Gen 4**. | `BL:6926-6929` | `data/conditions.ts:635-640` | equal |
| W12 | Thunder: 50 accuracy in sun, always hits in rain. Blizzard always hits in hail: **yes in Gen 4**. | `BCP:2915, 3024-3031` | `data/moves.ts:19447`, `1500` | equal |
| W13 | Sand Veil and Snow Cloak ×80/100. | `BCP:2926-2937` | ×0.8 (`data/mods/gen4/abilities.ts:363-409`) | equal (integer form already in the player) |
| W14 | Synthesis, Moonlight and Morning Sun heal 1/2; 2/3 in sun (`maxHP*20/30`); 1/4 in other weather. Cloud Nine gives 1/2. Minimum 1. | `BS:5966-5978`; `BL:3599` | `data/mods/gen4/moves.ts:940-962` | equal |
| W15 | Sand and hail deal 1/16. Immune to sand: Rock, Steel, Ground, Sand Veil. Immune to hail: Ice, Snow Cloak, Ice Body. Also Magic Guard, and Dig/Dive in their invulnerable turn. | `BS:5574-5610` | the same set | equal |
| W16 | Swift Swim and Chlorophyll double Speed. | `BL:1228-1238` | `data/abilities.ts:4810, 512` | equal |
| W17 | Ice Body heals 1/16 in hail. Rain Dish heals 1/16 in rain. Dry Skin heals 1/8 in rain, loses 1/8 in sun, and takes Fire ×1.25. Solar Power gives SpA ×1.5 and loses 1/8 in sun. Hydration cures status in rain. Leaf Guard blocks new major status and Yawn in sun. | `BS:5588-5642`; `subscript_*` | `data/abilities.ts`, `data/mods/gen4/abilities.ts` | equal. One small difference: the engine lets Rest through Leaf Guard; the game's `subscript_fall_asleep.s:25-27` is to be confirmed in T-engine. Not League-relevant (no League Leaf Guard). |
| W18 | Light Clay: Reflect and Light Screen last 8 turns. | item param 3, `HOLD_EFFECT_EXTEND_SCREENS` | `data/moves.ts:14852, 10325` | equal |

**Conclusion**: no League-relevant difference needs correcting in the engine. W2, W9 and W17's Rest point are recorded in the ledger
as accepted, each with its impact (FR-006).

## R2. What the player does today (the code map)

Line numbers are in `sim/policy/expectimax2.mjs` (EX).
- **The predicted state**: `rootState` (EX:1458-1481) copies the live weather (`:1475`); there is no turn count. `cloneState` copies
  `weather` (`:324`). The live turns left are readable from `battle.field.weatherState.duration`; 0 or missing means permanent
  (`sim/ai/adapter.mjs:287`).
- **Damage**: `damageTable` (EX:592-655) takes `di.field` from the root adapter, which is the live battle (`:620-621`), and never
  overrides `weather`. The shared damage code (`sim/damage.mjs`) already has every weather damage rule:
  - the Fire/Water modifier, the Solar Beam halving, Cloud Nine and Air Lock, Weather Ball;
  - Rock SpD in sand, Solar Power, Flower Gift, Dry Skin's Fire.

  So the fix is to pass the predicted weather into the field.
- **The trainer AI and speed on predicted states**: views (EX:472-484) wrap `shadowBattle` (EX:416-460), which never overrides
  `b.field`. Swift Swim and Chlorophyll (through `sim/ai/cmds/battler.mjs:107-112`), the AI's weather reads (`misc.mjs:112`), and
  shadow damage inputs all read the live weather. The fix is to override `field` in the shadow with the predicted weather and duration.
  The AI's `LoadCurrentWeather` ignores Cloud Nine, as the game's AI does (TAI:1414-1437). That is kept.
- **Accuracy**: `hitChance` (EX:747-780) has Sand Veil and Snow Cloak but not Thunder or Blizzard (W12). Those are added.
- **Charge**: Solar Beam's sun skip is at EX:896. Cloud Nine is to be added.
- **Heals**: `HEAL_HALF` (EX:275, EX:1009) heals 1/2 whatever the weather. W14 is to be added.
- **End of turn** (EX:1044-1090): sand and hail chip, with no expiry. The countdown, the expiry and the weather-ability residuals
  (W4, W17) are to be added, ordered before Leftovers, Black Sludge and burn (W5).
- **Status**: `statusMove` (EX:991-1022). Weather moves fall to "unmodelled" (`:1017`), and screens are set to 5 (`:1014-1015`).
  Leaf Guard goes into `statusImmune`.
- **Entry**: `doSwitch` (EX:794-816) models Intimidate on entry (`:812-815`). The weather abilities go beside it.
- **Keys**: neither `signature` (EX:345-358) nor `dmgKey` / `dmgKeyRest` / `dmgKeyReference` (EX:567-580) includes weather. With the
  model on, the weather and its turns must enter both, and the reference string as well, for the 038 control mode.
- **Knob**: the V4_OPTS defaults (EX:223), `CANDIDATE_KEYS` and `parseCandidate` (`sim/gauntlet.mjs:59-91`). The knob tests to copy
  are `sim/test/metronome.test.mjs:180-192`.
- **Replay**: `sim/test/replay.test.mjs` (40 gauntlets per policy). v4 is re-recorded with
  `node sim/bench.mjs --policy expectimax2-v4 --record sim/test/replay_prof_a.json`.

## R3. Which abilities matter (FR-002's list)

These are the League parties, and the 98 allowed final forms in `allowed_pokemon.md`, by species ability data:

| Ability | Allowed species (League) |
|---|---|
| Sand Stream | Hippowdon (Bertha's Hippowdon) |
| Snow Warning | Abomasnow |
| Cloud Nine | Golduck |
| Swift Swim | Floatzel, Lumineon, Mantine, Seaking |
| Chlorophyll | Tangrowth, Tropius |
| Solar Power | Tropius |
| Ice Body | Glalie |
| Dry Skin | Toxicroak |
| Leaf Guard | Leafeon, Tangrowth |
| Sand Veil | Garchomp, Gliscor (Cynthia's Garchomp, Bertha's Gliscor) |
| Snow Cloak | Froslass, Glaceon, Mamoswine |
| Flower Gift | Cherrim |

No allowed species or League member has Drizzle, Drought, Air Lock, Rain Dish, Hydration or Forecast.
- **Decision**: model every ability in the table, with the residual ones in the player's end of turn.
- Drizzle and Drought are modelled anyway on entry: it is one line beside Sand Stream, and it keeps the rule complete.
- Rain Dish and Hydration are left out, recorded as not reachable.
- Flower Gift and the stat abilities are in the shared damage code already.

## R4. Item sources

Read from the ledger (`data/generated/availability.json`):
- **Light Clay**: an item ball on Mt. Coronet B1F, pre-Champion.
- **Damp, Heat, Smooth and Icy Rock**: Underground mining, pre-Champion. Some weights depend on the Trainer ID's parity.

No League trainer holds any of them. Their copy counts and offers are 043's business.

## R5. The check teams and the measurement

- 030's protocol (a player change in play for every team): `bench` (the benchmark team), `ref` (the reference team) and `b2main` (the
  B2 winner on `main`). Each gets 2,000 pairs under Shift on fresh seeds (a new master suffix).
- The pairing control is `--self` and the conditions control is 030's.
- Script: 037's `paired_policies.py`, copied to `specs/040-weather-in-player/scripts/`. A per-trainer tally of where each side lost is
  added, so the Flint and Bertha results can be read.
- Speed: knob on against off on the benchmark tool, recorded. Weather adds a few comparisons per turn and no branching, so the
  expected cost is small; it is recorded, not gated.

## R6. Keeping knob-off decisions identical

- **The knob off**: no code path reads the new state. The predicted weather stays the live weather and is never counted down. The
  signature and the damage key get no new content. The shadow's field is not overridden. Thunder, Blizzard, the weather heals and the
  new residuals are not applied.
- **Why this is needed**: some of these rules (Thunder in sun, Synthesis in sun) also apply to the live weather. Turning them on
  changes play even before weather can change in the search. They belong to the model, so they sit behind the same knob. The check
  measures the whole model.
