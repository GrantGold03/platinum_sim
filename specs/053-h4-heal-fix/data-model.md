# Data model: 053

## Decision record (Phase A, one per player decision; JSON lines)

| field | meaning |
|---|---|
| `player` | `v5` or `h4` |
| `g` | gauntlet index 0..1999 (R0 seed `v5-r0|heal`, index g) |
| `battle` | battle index within the gauntlet; `trainer` its trainer name (lower case) |
| `turn` | battle turn |
| `me`, `foe` | species and HP% (and status) of both actives |
| `choice` | the choice string sent (`move N`, `switch N`) |
| `kind` | R3 kind: `attack`, `status:<id>`, `heal:<id>`, `switch` |
| `move` | move id if a move |
| `failed` | true if the log shows `-fail` / `-immune` right after the move (051's definition) |
| `missed` | true if the log shows `-miss` right after the move |

## Divergence (Phase A, derived)

| field | meaning |
|---|---|
| `g`, `battle`, `trainer`, `turn` | where the first differing decision falls |
| `me`, `foe` | the actives at that point |
| `v5`, `h4` | each player's choice and kind |
| `class` | `v5only` (v5 clears, H = 4 loses), `h4only`, or `both`/`neither` |

## Breakdown (Phase A)

Per position: each root option's score under H = 1 and H = 4, and per opponent reply the leaf value and its parts (HP terms, the
residuals the horizon credits per step, status and side terms) as `leafValue` exposes them.

## Candidate, panel, verdict (Phase B)

As 052's data model: candidate name, sides per team, levels change with 95% interval against v5 and the reference, stall gap,
check's change, no-progress and failed-move counts, gauntlets per second, verdict with failing teams.
