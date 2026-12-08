# Data model: 044a

## MemberCandidates (additions, present only when `field_offers` is on)

| Field | Type | Meaning |
|---|---|---|
| `field_offers` | bool | True when built with the field offers |
| `weather_sets` | {weather: tuple[str, ...]} | the member's weather set (the move first, then three attacks re-ranked under that weather), for each weather it can learn and is not given by its own ability |
| `weather_attacks` | {weather: tuple[str, ...]} | its best four attacks under each of the four weathers (used when a teammate sets that weather) |
| `screen_options` | list[(moves, value, loss)] | the screen sets it can carry (Reflect, Light Screen, both), each with its R4 value and loss, best first |
| `weather_gain` | {weather: float} | `g_w`, its own gain under each weather (R4) |
| `setter_gain` | {weather: float} | `s_w`, its gain as the setter of each weather it can set |

With `field_offers` off none of these is set and `summary()` is today's (043's switch-off fixture holds).

## FieldPlan (built in the field phase from the six members' candidates)

| Field | Meaning |
|---|---|
| `weathers` | [(weather, value, [setter slot 1, setter slot 2])], ordered by value, weathers with no positive value left out |
| `screen` | (slot, moves, value) or None |
| `league_terms` | {weather: (league_w, chip_w)} |

## Role-check entry (additions to 043's)

| Key | Meaning |
|---|---|
| `kind` | `weather` or `screen` (043's `setup` and `role` unchanged) |
| `weather` | `rain`, `sun`, `hail`, `sand` (weather entries) |
| `setters` | the setter slots in the tested team (one, or two for the second setter after an adoption) |
| `value` | R4's value of this weather for this setter, or the screen option's value minus loss |
| `item` | the rock or Light Clay |
| `team_changes` | [{slot, moves_before, moves_after, item_before, item_after, kept (bool, true when the re-ranked set could not be built)}] |
| `result` | for a skip: `not buildable ...`, `skipped: weather <w> adopted`, `skipped: member adopted in phase 1` |

The rest (batches, looks, n_paired, clear rates, discordant counts, p_value, verdict, adopted) as in 043.

## Request

`OptimizeRequest.field_offers: bool = True`; in the job fingerprint and `provenance.optimizer.request` only when False.
