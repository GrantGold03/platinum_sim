# Data Model: Weather in the battle player (040)

## Predicted state (`S`), new and changed fields

| Field | Type | Meaning | Set by |
|---|---|---|---|
| `weather` | `'' \| 'rain' \| 'sun' \| 'sand' \| 'hail'` | the weather in this predicted state (existing field; today it never changes) | `rootState` from the live battle; with the knob on, weather moves, entry abilities and expiry |
| `weatherTurns` | integer ≥ 0 | turns left; **0 = permanent** (ability weather) or none | `rootState` from `battle.field.weatherState.duration`; a move sets 5, or 8 with the matching rock; the end of turn counts down a nonzero value, and at 0 after the count the weather ends |
| `sides[i].sc.reflect`, `.lightscreen` | integer | turns left (existing) | a move sets 5, or **8 with Light Clay** (knob on) |

Fog never occurs in a League battle and is not modelled.

## Rules

- **Validation**: `weatherTurns > 0` only when `weather !== ''`.
- **Transitions**:
  - **No weather to W by a move**: W, with 5 turns (8 with the rock).
  - **W to W by a move**: fails, nothing changes. The exception is Hail against permanent hail, which becomes 5-turn hail.
  - **W to W' by a move**: W', with 5 turns (8 with the rock).
  - **Anything to W by an entry ability**: W, permanent (turns 0). It is skipped when W is already permanent.
  - **W with turns at the end of turn**: turns − 1. At 0, the weather becomes none. That turn has no weather residuals.
- **Cloud Nine and Air Lock** (either active Pokemon): every effect reads "no weather", and the count still runs.

## Knob

`weather`: boolean, v4 only. The default is on after the check (FR-004). Off means every new path above is skipped (research R6).

## Ledger entries (accepted, not League-relevant)

| Id (proposed) | Rule | Impact |
|---|---|---|
| `mech-hail-vs-snow-warning` | Hail succeeds against permanent hail in the game, and fails in the engine | needs a user's Snow Warning and Hail on the same side; never in a League party |
| `mech-solar-beam-weather-rounding` | the game halves damage; the engine halves base power | at most a few HP; only when the user's team sets rain, sand or hail against Flint's Solar Beam |
| `mech-leaf-guard-rest` | the engine lets Rest through Leaf Guard in sun (game: to confirm) | a user's Leafeon or Tangrowth using Rest in sun; no League Leaf Guard |
